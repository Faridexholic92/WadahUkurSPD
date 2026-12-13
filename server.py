"""
Pelayan Portal Interaktif Akademi Dalaman (Python 3.12 stdlib).
Menyediakan fail statik portal serta API REST untuk:
  - Log masuk Admin & Kakitangan (sesi kuki HttpOnly)
  - Pengurusan kursus (CRUD oleh Admin) & Penjana Kursus Automatik daripada Nota
  - Bilik Bacaan dengan penjejakan kemajuan (progress track) per kakitangan
  - Kuiz Penilaian dengan susunan soalan & pilihan jawapan rawak berbeza bagi setiap orang/cubaan
  - Pengeluaran Sijil Penyertaan automatik apabila lulus (ulang jawab jika gagal)
  - Muat naik & muat turun nota/bahan (fail sebenar & pautan luar)
  - Storan Google Drive (atau storan tempatan data/ jika belum dikonfigurasi)
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import mimetypes
import os
import random
import re
import secrets
import threading
import time
import urllib.parse
import uuid
from datetime import datetime, timezone
from email.parser import BytesParser
from email.policy import default as email_default_policy
from http import cookies as http_cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Optional

from course_generator import (
    ai_gateway_status,
    build_course_from_notes,
    build_course_with_ai,
    extract_text_from_file,
)
from storage import create_storage_backend, load_dotenv_file

BASE_DIR = Path(__file__).resolve().parent
load_dotenv_file(BASE_DIR / ".env")

HOST = os.environ.get("HOST", "127.0.0.1").strip()
PORT = int(os.environ.get("PORT", "8765"))
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin").strip()
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
USING_DEFAULT_ADMIN_PASS = ADMIN_PASSWORD == "admin123"

MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".ppt",
    ".pptx",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".txt",
    ".md",
    ".png",
    ".jpg",
    ".jpeg",
    ".zip",
}
NOTE_IMPORT_EXTENSIONS = {".txt", ".md", ".docx", ".pdf"}

STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
    "/logo-wadahukur.jpg": ("logo-wadahukur.jpg", "image/jpeg"),
}

SESSION_COOKIE_NAME = "akademi_session"
SESSION_TTL_SECONDS = 8 * 60 * 60  # 8 jam
QUIZ_ATTEMPT_TTL_SECONDS = 2 * 60 * 60  # 2 jam
MODULE_MIN_READ_SECONDS = max(0, int(os.environ.get("MODULE_MIN_READ_SECONDS", "60")))
LOGIN_WINDOW_SECONDS = 10 * 60  # 10 minit
LOGIN_MAX_FAILURES = 5

SESSIONS: dict[str, dict[str, Any]] = {}
SESSIONS_LOCK = threading.Lock()

ADMIN_LOGIN_FAILURES: dict[str, list[float]] = {}
ADMIN_LOGIN_LOCK = threading.Lock()

STAFF_LOGIN_FAILURES: dict[str, list[float]] = {}
STAFF_LOGIN_LOCK = threading.Lock()

QUIZ_ATTEMPTS: dict[str, dict[str, Any]] = {}
QUIZ_ATTEMPTS_LOCK = threading.Lock()

MODULE_READ_STARTS: dict[str, float] = {}
MODULE_READ_LOCK = threading.Lock()

SECURE_RNG = random.SystemRandom()
STORAGE = create_storage_backend(BASE_DIR)


def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email or ""))


def is_valid_http_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url or "")
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def csv_safe_cell(value: Any) -> str:
    """Neutralkan awalan formula Excel/CSV (=, +, -, @, tab, CR) bagi mengelakkan CSV injection."""
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def hash_pin(pin: str) -> str:
    """Hash PIN/kata laluan kakitangan menggunakan PBKDF2-HMAC-SHA256 dengan garam rawak."""
    salt = secrets.token_hex(16)
    iterations = 120_000
    dk = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), bytes.fromhex(salt), iterations).hex()
    return f"pbkdf2_sha256${iterations}${salt}${dk}"


def verify_pin(pin: str, stored_hash: str) -> bool:
    """Sahkan PIN/kata laluan kakitangan secara masa tetap (constant-time)."""
    if not pin or not stored_hash:
        return False
    parts = stored_hash.split("$")
    if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
        return False
    try:
        iterations = int(parts[1])
        salt_bytes = bytes.fromhex(parts[2])
        expected_hex = parts[3]
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt_bytes, iterations).hex()
    return secrets.compare_digest(dk, expected_hex)


def sanitize_staff_record(rec: dict[str, Any]) -> dict[str, Any]:
    """Pulangkan rekod kakitangan tanpa mendedahkan pinHash."""
    return {
        "id": rec.get("id", ""),
        "staffId": rec.get("staffId", ""),
        "name": rec.get("name", ""),
        "email": rec.get("email", ""),
        "dept": rec.get("dept", "Seksyen Penawanan Data"),
        "active": bool(rec.get("active", True)),
        "hasPin": bool(rec.get("pinHash")),
        "mustChangePassword": bool(rec.get("mustChangePassword", False)),
        "createdAt": rec.get("createdAt", ""),
        "updatedAt": rec.get("updatedAt", ""),
    }


def generate_staff_id(name: str, existing_ids: set[str]) -> str:
    """Jana ID kakitangan unik secara automatik berasaskan nama penuh (cth: SPD-AFT01)."""
    stop_words = {"BIN", "BINTI", "BT", "B", "AL", "AP", "AK", "ANAK", "HJ", "HJH", "HAJI", "HAJAH", "DR", "EN", "PN", "CIK"}
    raw_tokens = re.findall(r"[A-Za-z]+", (name or "").upper())
    tokens = [tok for tok in raw_tokens if tok not in stop_words] or raw_tokens

    if len(tokens) >= 3:
        code = (tokens[0][0] + tokens[1][0] + tokens[2][0])[:3]
    elif len(tokens) == 2:
        code = (tokens[0][:2] + tokens[1][0])[:3]
    elif len(tokens) == 1:
        code = tokens[0][:3]
    else:
        code = "STF"

    code = code.ljust(3, "X")
    seq = 1
    while True:
        candidate = f"SPD-{code}{seq:02d}"
        if candidate not in existing_ids:
            return candidate
        seq += 1


def generate_temp_password() -> str:
    """Jana kata laluan sementara rawak yang mudah dibaca (cth: WU-7K4M)."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    suffix = "".join(secrets.choice(alphabet) for _ in range(4))
    return f"WU-{suffix}"


def update_session_user(token: Optional[str], updates: dict[str, Any]) -> Optional[dict[str, Any]]:
    if not token:
        return None
    with SESSIONS_LOCK:
        entry = SESSIONS.get(token)
        if not entry:
            return None
        entry["user"].update(updates)
        return dict(entry["user"])


def create_session(user_info: dict[str, Any]) -> str:
    token = secrets.token_urlsafe(32)
    with SESSIONS_LOCK:
        SESSIONS[token] = {
            "user": user_info,
            "expiresAt": time.time() + SESSION_TTL_SECONDS,
        }
    return token


def get_session(token: Optional[str]) -> Optional[dict[str, Any]]:
    if not token:
        return None
    with SESSIONS_LOCK:
        entry = SESSIONS.get(token)
        if not entry:
            return None
        if entry["expiresAt"] < time.time():
            SESSIONS.pop(token, None)
            return None
        return entry["user"]


def delete_session(token: Optional[str]) -> None:
    if not token:
        return
    with SESSIONS_LOCK:
        SESSIONS.pop(token, None)


def get_learner_key(user: Optional[dict[str, Any]]) -> Optional[str]:
    if not user:
        return None
    if user.get("role") == "staff":
        return f"staff:{user.get('staffId', '').upper()}"
    if user.get("role") == "admin":
        return f"admin:{user.get('username', 'admin').lower()}"
    return None


def parse_multipart_form(content_type: str, body: bytes) -> tuple[dict[str, str], dict[str, dict[str, Any]]]:
    """Huraikan multipart/form-data menggunakan pustaka stdlib email.parser."""
    header_block = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
    msg = BytesParser(policy=email_default_policy).parsebytes(header_block + body)
    fields: dict[str, str] = {}
    files: dict[str, dict[str, Any]] = {}

    if not msg.is_multipart():
        return fields, files

    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename is not None:
            files[name] = {
                "filename": filename,
                "contentType": part.get_content_type() or "application/octet-stream",
                "bytes": payload,
            }
        else:
            fields[name] = payload.decode("utf-8", errors="replace").strip()

    return fields, files


def build_user_progress_summary(
    data: dict[str, Any], course: dict[str, Any], learner_key: Optional[str]
) -> dict[str, Any]:
    modules = course.get("modules", [])
    total_modules = len(modules)
    quiz = course.get("quiz", [])
    pass_score = int(course.get("passScore", 70))

    if not learner_key or total_modules == 0:
        return {
            "totalModules": total_modules,
            "completedModuleIds": [],
            "percent": 0,
            "canTakeQuiz": False,
            "attempts": 0,
            "bestScore": None,
            "passed": False,
            "certificate": None,
            "passScore": pass_score,
            "quizCount": len(quiz),
        }

    prog_map = data.get("learningProgress", {})
    record = prog_map.get(f"{course['id']}::{learner_key}", {})
    valid_mod_ids = {m["id"] for m in modules}
    completed = [mid for mid in record.get("completedModuleIds", []) if mid in valid_mod_ids]
    percent = int(round((len(completed) / total_modules) * 100)) if total_modules > 0 else 0

    cert_id = record.get("certificateId")
    cert_obj = None
    if cert_id:
        cert_obj = next((c for c in data.get("certificates", []) if c.get("id") == cert_id), None)

    return {
        "totalModules": total_modules,
        "completedModuleIds": completed,
        "percent": percent,
        "canTakeQuiz": len(completed) >= total_modules and len(quiz) > 0,
        "attempts": int(record.get("attempts", 0)),
        "bestScore": record.get("bestScore"),
        "passed": bool(record.get("passed", False)),
        "certificate": cert_obj,
        "passScore": pass_score,
        "quizCount": len(quiz),
    }


def compute_course_views(data: dict[str, Any], user: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    """Pulangkan senarai kursus (tanpa jawapan kuiz) beserta status tempat & kemajuan pengguna."""
    regs_by_course: dict[str, int] = {}
    for reg in data.get("registrations", []):
        cid = reg.get("courseId")
        regs_by_course[cid] = regs_by_course.get(cid, 0) + 1

    learner_key = get_learner_key(user)
    courses_out = []
    for course in data.get("courses", []):
        copy_c = {k: v for k, v in course.items() if k not in ("quiz", "modules")}
        base_taken = int(course.get("seatsTaken", 0))
        live_taken = regs_by_course.get(course["id"], 0)
        copy_c["liveRegistrations"] = live_taken
        copy_c["effectiveSeatsTaken"] = base_taken + live_taken
        copy_c["seatsRemaining"] = max(0, int(course.get("seatsTotal", 0)) - (base_taken + live_taken))
        copy_c["materials"] = list(course.get("materials", []))
        copy_c["moduleCount"] = len(course.get("modules", []))
        quiz_bank = course.get("quiz", [])
        pick_count = int(course.get("quizPickCount") or len(quiz_bank))
        copy_c["quizBankCount"] = len(quiz_bank)
        copy_c["quizCount"] = min(pick_count, len(quiz_bank)) if quiz_bank else 0
        copy_c["passScore"] = int(course.get("passScore", 70))
        copy_c["hasSelfLearning"] = copy_c["moduleCount"] > 0
        copy_c["userProgress"] = build_user_progress_summary(data, course, learner_key)

        if not user:
            raw_trainer = str(copy_c.get("trainer", ""))
            if "(" in raw_trainer and ")" in raw_trainer:
                unit = raw_trainer.split("(", 1)[1].rsplit(")", 1)[0].strip()
                copy_c["trainer"] = f"Jurulatih ({unit})"
            else:
                copy_c["trainer"] = "Jurulatih Dalaman"
            fmt = copy_c.get("format", "")
            copy_c["location"] = (
                "Dalam Talian (Pautan selepas pengesahan)"
                if fmt == "Dalam Talian"
                else "Dimaklumkan selepas log masuk / pendaftaran"
            )

        courses_out.append(copy_c)
    return courses_out


def validate_course_payload(
    payload: dict[str, Any], existing_courses: list[dict[str, Any]], editing_id: Optional[str] = None
) -> tuple[Optional[dict[str, Any]], Optional[str]]:
    code = str(payload.get("code", "")).strip().upper()
    title = str(payload.get("title", "")).strip()
    category = str(payload.get("category", "")).strip()
    fmt = str(payload.get("format", "")).strip()
    date_str = str(payload.get("date", "")).strip()
    time_str = str(payload.get("time", "")).strip()
    location = str(payload.get("location", "")).strip()
    trainer = str(payload.get("trainer", "")).strip()
    prerequisite = str(payload.get("prerequisite", "")).strip() or "Tiada prasyarat khusus"
    summary = str(payload.get("summary", "")).strip()

    try:
        duration_hours = int(payload.get("durationHours", 0))
        seats_total = int(payload.get("seatsTotal", 0))
    except (TypeError, ValueError):
        return None, "Tempoh jam dan kapasiti tempat mesti berupa nombor bulat."

    if len(code) < 3:
        return None, "Kod kursus diperlukan (cth: KDP-401)."
    if len(title) < 4:
        return None, "Tajuk kursus terlalu pendek."
    if category not in {
        "Generik",
        "Latihan",
        "Fungsian",
        "Teknikal & Digital",
        "Kepimpinan",
        "Pematuhan & Keselamatan",
        "Komunikasi & Operasi",
    }:
        return None, "Sila pilih kategori kursus yang sah."
    if fmt not in {"Bersemuka", "Dalam Talian", "Hibrid"}:
        return None, "Sila pilih format latihan yang sah."
    if not date_str or not time_str or not location or not trainer or not summary:
        return None, "Sila lengkapkan tarikh, masa, lokasi, jurulatih, dan ringkasan kursus."
    if duration_hours < 1 or duration_hours > 80:
        return None, "Tempoh jam latihan mestilah antara 1 hingga 80 jam."
    if seats_total < 1 or seats_total > 500:
        return None, "Kapasiti tempat mestilah antara 1 hingga 500 orang."

    for c in existing_courses:
        if c["code"].upper() == code and c["id"] != editing_id:
            return None, f"Kod kursus {code} sudah wujud."

    raw_objectives = payload.get("objectives", [])
    if isinstance(raw_objectives, str):
        objectives = [line.strip() for line in raw_objectives.splitlines() if line.strip()]
    elif isinstance(raw_objectives, list):
        objectives = [str(item).strip() for item in raw_objectives if str(item).strip()]
    else:
        objectives = []
    if not objectives:
        objectives = ["Memahami konsep teras dan mengaplikasikannya dalam tugasan harian jabatan."]

    return {
        "code": code,
        "title": title,
        "category": category,
        "format": fmt,
        "date": date_str,
        "time": time_str,
        "durationHours": duration_hours,
        "location": location,
        "trainer": trainer,
        "prerequisite": prerequisite,
        "seatsTotal": seats_total,
        "summary": summary,
        "objectives": objectives,
    }, None


class PortalRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "WadahUkur"
    sys_version = ""

    def version_string(self) -> str:
        return "WadahUkur"

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"[Portal] {self.address_string()} - {fmt % args}")

    def _get_cookie_token(self) -> Optional[str]:
        raw_cookie = self.headers.get("Cookie")
        if not raw_cookie:
            return None
        jar = http_cookies.SimpleCookie()
        try:
            jar.load(raw_cookie)
        except http_cookies.CookieError:
            return None
        morsel = jar.get(SESSION_COOKIE_NAME)
        return morsel.value if morsel else None

    def _current_user(self) -> Optional[dict[str, Any]]:
        return get_session(self._get_cookie_token())

    def _client_ip(self) -> str:
        cf_ip = (self.headers.get("CF-Connecting-IP") or "").strip()
        if cf_ip:
            return cf_ip
        xff = (self.headers.get("X-Forwarded-For") or "").strip()
        if xff:
            return xff.split(",")[0].strip()
        return self.client_address[0] if self.client_address else "unknown"

    def _is_https_request(self) -> bool:
        proto = (self.headers.get("X-Forwarded-Proto") or "").strip().lower()
        if proto == "https":
            return True
        cf_visitor = self.headers.get("CF-Visitor") or ""
        return '"https"' in cf_visitor.lower()

    def _build_session_cookie(self, token: str, max_age: int) -> str:
        secure_attr = "; Secure" if self._is_https_request() else ""
        return (
            f"{SESSION_COOKIE_NAME}={token}; HttpOnly; SameSite=Lax; Path=/; "
            f"Max-Age={max_age}{secure_attr}"
        )

    def _send_security_headers(self, include_csp: bool = False) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), usb=(), payment=()",
        )
        if self._is_https_request():
            self.send_header("Strict-Transport-Security", "max-age=63072000; includeSubDomains")
        if include_csp:
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; "
                "script-src 'self' https://cdnjs.cloudflare.com; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                "font-src 'self' https://fonts.gstatic.com; "
                "img-src 'self' data: https://api.qrserver.com https://upload.wikimedia.org; "
                "connect-src 'self'; "
                "frame-ancestors 'none'; "
                "base-uri 'self'; "
                "form-action 'self'",
            )

    def _send_json(self, status: int, payload: Any, extra_headers: Optional[dict[str, str]] = None) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self._send_security_headers(include_csp=False)
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if not getattr(self, "_head_only", False):
            self.wfile.write(raw)

    def _send_bytes(
        self,
        status: int,
        data: bytes,
        content_type: str,
        extra_headers: Optional[dict[str, str]] = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self._send_security_headers(include_csp=content_type.startswith("text/html"))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if not getattr(self, "_head_only", False):
            self.wfile.write(data)

    def _read_body(self, max_bytes: int = MAX_UPLOAD_BYTES + 1024 * 1024) -> Optional[bytes]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "Panjang permintaan tidak sah."})
            return None
        if length < 0 or length > max_bytes:
            self._send_json(413, {"error": "Saiz permintaan melebihi had maksimum 15 MB."})
            return None
        return self.rfile.read(length) if length > 0 else b""

    def _read_json(self) -> Optional[dict[str, Any]]:
        raw = self._read_body(max_bytes=2 * 1024 * 1024)
        if raw is None:
            return None
        try:
            data = json.loads(raw.decode("utf-8") or "{}")
            if not isinstance(data, dict):
                raise ValueError("JSON mesti berbentuk objek.")
            return data
        except Exception:
            self._send_json(400, {"error": "Format data JSON tidak sah."})
            return None

    def _require_admin(self) -> Optional[dict[str, Any]]:
        user = self._current_user()
        if not user or user.get("role") != "admin":
            self._send_json(403, {"error": "Akses ditolak. Sila log masuk sebagai Admin terlebih dahulu."})
            return None
        return user

    def _require_user(self) -> Optional[dict[str, Any]]:
        user = self._current_user()
        if not user:
            self._send_json(401, {"error": "Sila log masuk terlebih dahulu untuk menjejak kemajuan dan menjawab kuiz."})
            return None
        return user

    # ------------------------------------------------------------------
    # HEAD & GET Routes
    # ------------------------------------------------------------------
    def do_HEAD(self) -> None:
        self._head_only = True
        try:
            self.do_GET()
        finally:
            self._head_only = False

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in STATIC_FILES:
            filename, mime = STATIC_FILES[path]
            file_path = BASE_DIR / filename
            if not file_path.exists():
                self._send_json(404, {"error": "Fail tidak dijumpai."})
                return
            self._send_bytes(
                200,
                file_path.read_bytes(),
                mime,
                extra_headers={"Cache-Control": "no-cache, must-revalidate"},
            )
            return

        if path == "/health":
            self._send_json(200, {"status": "ok", "storage": STORAGE.mode})
            return

        if path == "/api/bootstrap":
            self._handle_bootstrap()
            return

        if path == "/api/courses":
            data = STORAGE.load_data()
            self._send_json(200, {"courses": compute_course_views(data, self._current_user())})
            return

        if path == "/api/registrations":
            if not self._require_admin():
                return
            data = STORAGE.load_data()
            self._send_json(200, {"registrations": data.get("registrations", [])})
            return

        if path == "/api/registrations/export.csv":
            if not self._require_admin():
                return
            self._handle_export_csv()
            return

        if path == "/api/admin/learning-report":
            if not self._require_admin():
                return
            self._handle_admin_learning_report()
            return

        if path == "/api/admin/learning-report/export.csv":
            if not self._require_admin():
                return
            self._handle_export_learning_report_csv()
            return

        if path == "/api/admin/staff":
            if not self._require_admin():
                return
            self._handle_admin_list_staff()
            return

        admin_content_match = re.match(r"^/api/admin/courses/([A-Za-z0-9_-]+)/content$", path)
        if admin_content_match:
            if not self._require_admin():
                return
            self._handle_admin_get_course_content(admin_content_match.group(1))
            return

        learn_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/learn$", path)
        if learn_match:
            self._handle_get_course_learn(learn_match.group(1))
            return

        cert_match = re.match(r"^/api/certificates/([A-Za-z0-9_-]+)$", path)
        if cert_match:
            self._handle_get_certificate(cert_match.group(1))
            return

        mat_match = re.match(r"^/api/materials/([A-Za-z0-9_-]+)/download$", path)
        if mat_match:
            self._handle_download_material(mat_match.group(1))
            return

        self._send_json(404, {"error": "Laluan tidak dijumpai."})

    # ------------------------------------------------------------------
    # POST Routes
    # ------------------------------------------------------------------
    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/auth/login":
            self._handle_login()
            return

        if path == "/api/auth/logout":
            self._handle_logout()
            return

        if path == "/api/auth/change-password":
            self._handle_change_password()
            return

        if path == "/api/admin/generate-course":
            if not self._require_admin():
                return
            self._handle_generate_course()
            return

        if path == "/api/admin/staff":
            if not self._require_admin():
                return
            self._handle_admin_create_staff()
            return

        if path == "/api/admin/staff/bulk":
            if not self._require_admin():
                return
            self._handle_admin_bulk_staff()
            return

        admin_staff_reset_match = re.match(r"^/api/admin/staff/([A-Za-z0-9_-]+)/reset-password$", path)
        if admin_staff_reset_match:
            if not self._require_admin():
                return
            self._handle_admin_reset_staff_password(admin_staff_reset_match.group(1))
            return

        if path == "/api/courses":
            if not self._require_admin():
                return
            self._handle_create_course()
            return

        if path == "/api/registrations":
            self._handle_create_registration()
            return

        mat_upload_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/materials$", path)
        if mat_upload_match:
            if not self._require_admin():
                return
            self._handle_add_material(mat_upload_match.group(1))
            return

        prog_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/progress$", path)
        if prog_match:
            self._handle_mark_module_progress(prog_match.group(1))
            return

        mod_start_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/modules/([A-Za-z0-9_-]+)/start$", path)
        if mod_start_match:
            self._handle_start_module_read(mod_start_match.group(1), mod_start_match.group(2))
            return

        quiz_start_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/quiz/start$", path)
        if quiz_start_match:
            self._handle_quiz_start(quiz_start_match.group(1))
            return

        quiz_submit_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/quiz/submit$", path)
        if quiz_submit_match:
            self._handle_quiz_submit(quiz_submit_match.group(1))
            return

        self._send_json(404, {"error": "Laluan tidak dijumpai."})

    # ------------------------------------------------------------------
    # PUT Routes
    # ------------------------------------------------------------------
    def do_PUT(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        course_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)$", path)
        if course_match:
            if not self._require_admin():
                return
            self._handle_update_course(course_match.group(1))
            return

        admin_content_match = re.match(r"^/api/admin/courses/([A-Za-z0-9_-]+)/content$", path)
        if admin_content_match:
            if not self._require_admin():
                return
            self._handle_admin_update_course_content(admin_content_match.group(1))
            return

        admin_staff_match = re.match(r"^/api/admin/staff/([A-Za-z0-9_-]+)$", path)
        if admin_staff_match:
            if not self._require_admin():
                return
            self._handle_admin_update_staff(admin_staff_match.group(1))
            return

        self._send_json(404, {"error": "Laluan tidak dijumpai."})

    # ------------------------------------------------------------------
    # DELETE Routes
    # ------------------------------------------------------------------
    def do_DELETE(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        course_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)$", path)
        if course_match:
            if not self._require_admin():
                return
            self._handle_delete_course(course_match.group(1))
            return

        mat_del_match = re.match(r"^/api/courses/([A-Za-z0-9_-]+)/materials/([A-Za-z0-9_-]+)$", path)
        if mat_del_match:
            if not self._require_admin():
                return
            self._handle_delete_material(mat_del_match.group(1), mat_del_match.group(2))
            return

        reg_del_match = re.match(r"^/api/registrations/([A-Za-z0-9_-]+)$", path)
        if reg_del_match:
            self._handle_delete_registration(reg_del_match.group(1))
            return

        admin_staff_del_match = re.match(r"^/api/admin/staff/([A-Za-z0-9_-]+)$", path)
        if admin_staff_del_match:
            if not self._require_admin():
                return
            self._handle_admin_delete_staff(admin_staff_del_match.group(1))
            return

        self._send_json(404, {"error": "Laluan tidak dijumpai."})

    # ------------------------------------------------------------------
    # Handler Implementations
    # ------------------------------------------------------------------
    def _handle_bootstrap(self) -> None:
        user = self._current_user()
        data = STORAGE.load_data()
        courses = compute_course_views(data, user)

        all_regs = data.get("registrations", [])
        all_certs = data.get("certificates", [])
        learner_key = get_learner_key(user)

        if user and user.get("role") == "admin":
            my_regs = all_regs
            my_certs = all_certs
        elif user and user.get("role") == "staff":
            staff_id_upper = user.get("staffId", "").upper()
            my_regs = [r for r in all_regs if r.get("staffId", "").upper() == staff_id_upper]
            my_certs = [c for c in all_certs if c.get("learnerKey") == learner_key]
            staff_rec = next(
                (s for s in data.get("staffDirectory", []) if str(s.get("staffId", "")).strip().upper() == staff_id_upper),
                None,
            )
            if staff_rec is not None:
                user = dict(user)
                user["mustChangePassword"] = bool(staff_rec.get("mustChangePassword", False))
        else:
            my_regs = []
            my_certs = []

        storage_info = dict(STORAGE.status_info())
        if not (user and user.get("role") == "admin"):
            storage_info.pop("folderId", None)
            storage_info["note"] = (
                "Storan Google Drive aktif."
                if storage_info.get("mode") == "gdrive"
                else "Storan pelayan tempatan aktif."
            )

        self._send_json(
            200,
            {
                "storage": storage_info,
                "aiGateway": ai_gateway_status(),
                "usingDefaultAdminPass": USING_DEFAULT_ADMIN_PASS,
                "user": user,
                "courses": courses,
                "myRegistrations": my_regs,
                "myCertificates": my_certs,
            },
        )

    def _handle_login(self) -> None:
        body = self._read_json()
        if body is None:
            return

        role = str(body.get("role", "")).strip()
        if role == "admin":
            client_ip = self._client_ip()
            now = time.time()
            with ADMIN_LOGIN_LOCK:
                recent = [
                    ts for ts in ADMIN_LOGIN_FAILURES.get(client_ip, []) if now - ts < LOGIN_WINDOW_SECONDS
                ]
                ADMIN_LOGIN_FAILURES[client_ip] = recent
                if len(recent) >= LOGIN_MAX_FAILURES:
                    retry_after = max(1, int(LOGIN_WINDOW_SECONDS - (now - recent[0])))
                    self._send_json(
                        429,
                        {"error": "Terlalu banyak cubaan log masuk Admin yang gagal. Sila cuba lagi sebentar lagi."},
                        extra_headers={"Retry-After": str(retry_after)},
                    )
                    return

            username = str(body.get("username", "")).strip()
            password = str(body.get("password", ""))
            if not (
                secrets.compare_digest(username, ADMIN_USERNAME)
                and secrets.compare_digest(password, ADMIN_PASSWORD)
            ):
                with ADMIN_LOGIN_LOCK:
                    ADMIN_LOGIN_FAILURES.setdefault(client_ip, []).append(time.time())
                self._send_json(401, {"error": "Nama pengguna atau kata laluan Admin tidak sah."})
                return

            with ADMIN_LOGIN_LOCK:
                ADMIN_LOGIN_FAILURES.pop(client_ip, None)

            user_info = {
                "role": "admin",
                "displayName": "Admin Latihan",
                "username": username,
            }
        elif role == "staff":
            client_ip = self._client_ip()
            now = time.time()
            with STAFF_LOGIN_LOCK:
                recent = [
                    ts for ts in STAFF_LOGIN_FAILURES.get(client_ip, []) if now - ts < LOGIN_WINDOW_SECONDS
                ]
                STAFF_LOGIN_FAILURES[client_ip] = recent
                if len(recent) >= LOGIN_MAX_FAILURES:
                    retry_after = max(1, int(LOGIN_WINDOW_SECONDS - (now - recent[0])))
                    self._send_json(
                        429,
                        {"error": "Terlalu banyak cubaan log masuk kakitangan yang gagal. Sila cuba lagi sebentar lagi."},
                        extra_headers={"Retry-After": str(retry_after)},
                    )
                    return

            staff_id = str(body.get("staffId", "")).strip().upper()
            staff_pin = str(body.get("pin", "")).strip()

            if len(staff_id) < 2:
                self._send_json(400, {"error": "Sila masukkan ID Kakitangan yang sah."})
                return

            data = STORAGE.load_data()
            directory = data.get("staffDirectory", [])
            if not directory:
                self._send_json(
                    403,
                    {"error": "Senarai kakitangan belum didaftarkan oleh Admin. Sila hubungi Admin Latihan."},
                )
                return

            staff_rec = next(
                (s for s in directory if str(s.get("staffId", "")).strip().upper() == staff_id),
                None,
            )
            if not staff_rec or not staff_rec.get("active", True):
                with STAFF_LOGIN_LOCK:
                    STAFF_LOGIN_FAILURES.setdefault(client_ip, []).append(time.time())
                self._send_json(
                    403,
                    {"error": "ID Kakitangan ini tidak berdaftar atau tidak aktif dalam senarai rasmi SPD."},
                )
                return

            if staff_rec.get("pinHash"):
                if not staff_pin or not verify_pin(staff_pin, str(staff_rec.get("pinHash", ""))):
                    with STAFF_LOGIN_LOCK:
                        STAFF_LOGIN_FAILURES.setdefault(client_ip, []).append(time.time())
                    self._send_json(401, {"error": "PIN / Kata Laluan kakitangan tidak sah."})
                    return

            with STAFF_LOGIN_LOCK:
                STAFF_LOGIN_FAILURES.pop(client_ip, None)

            user_info = {
                "role": "staff",
                "displayName": staff_rec.get("name", staff_id),
                "staffId": staff_rec.get("staffId", staff_id),
                "staffEmail": staff_rec.get("email", ""),
                "staffDept": staff_rec.get("dept", "Seksyen Penawanan Data"),
                "mustChangePassword": bool(staff_rec.get("mustChangePassword", False)),
            }
        else:
            self._send_json(400, {"error": "Peranan log masuk tidak sah."})
            return

        token = create_session(user_info)
        cookie_header = self._build_session_cookie(token, SESSION_TTL_SECONDS)
        self._send_json(200, {"user": user_info}, extra_headers={"Set-Cookie": cookie_header})

    def _handle_logout(self) -> None:
        delete_session(self._get_cookie_token())
        cookie_header = self._build_session_cookie("", 0)
        self._send_json(200, {"ok": True}, extra_headers={"Set-Cookie": cookie_header})

    def _handle_change_password(self) -> None:
        user = self._require_user()
        if not user:
            return
        if user.get("role") != "staff":
            self._send_json(400, {"error": "Fungsi tukar kata laluan ini adalah untuk akaun Kakitangan."})
            return

        body = self._read_json()
        if body is None:
            return

        current_password = str(body.get("currentPassword", "")).strip()
        new_password = str(body.get("newPassword", "")).strip()
        confirm_password = str(body.get("confirmPassword", "")).strip()

        if len(new_password) < 6:
            self._send_json(400, {"error": "Kata laluan baharu mestilah sekurang-kurangnya 6 aksara."})
            return
        if new_password != confirm_password:
            self._send_json(400, {"error": "Pengesahan kata laluan baharu tidak sepadan."})
            return

        staff_id_upper = str(user.get("staffId", "")).strip().upper()
        error_holder: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            directory = data.setdefault("staffDirectory", [])
            target = next(
                (s for s in directory if str(s.get("staffId", "")).strip().upper() == staff_id_upper),
                None,
            )
            if not target:
                error_holder["status"] = 404
                error_holder["error"] = "Akaun kakitangan tidak dijumpai dalam senarai rasmi."
                return

            stored_hash = str(target.get("pinHash", ""))
            if stored_hash:
                if not current_password or not verify_pin(current_password, stored_hash):
                    error_holder["status"] = 401
                    error_holder["error"] = "Kata laluan semasa / sementara tidak sah."
                    return
                if verify_pin(new_password, stored_hash):
                    error_holder["status"] = 400
                    error_holder["error"] = "Kata laluan baharu mestilah berbeza daripada kata laluan sementara."
                    return

            target["pinHash"] = hash_pin(new_password)
            target["mustChangePassword"] = False
            target["updatedAt"] = datetime.now(timezone.utc).isoformat()

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(error_holder["status"], {"error": error_holder["error"]})
            return

        updated_user = update_session_user(self._get_cookie_token(), {"mustChangePassword": False}) or {
            **user,
            "mustChangePassword": False,
        }
        self._send_json(200, {"ok": True, "user": updated_user})

    def _handle_generate_course(self) -> None:
        """Jana kursus pembacaan + kuiz secara automatik daripada fail nota (.docx/.txt/.md) atau teks tampalan."""
        content_type = self.headers.get("Content-Type", "")
        user = self._current_user()
        uploader = user.get("displayName", "Admin") if user else "Admin"

        uploaded_file_meta = None
        if content_type.startswith("multipart/form-data"):
            raw = self._read_body()
            if raw is None:
                return
            fields, files = parse_multipart_form(content_type, raw)
            notes_text = fields.get("notesText", "").strip()
            file_entry = files.get("noteFile")

            if file_entry and file_entry.get("filename"):
                ext = Path(file_entry["filename"]).suffix.lower()
                if ext not in NOTE_IMPORT_EXTENSIONS:
                    self._send_json(
                        400,
                        {"error": "Format nota yang disokong untuk penjanaan automatik ialah .pdf, .docx, .txt, atau .md."},
                    )
                    return
                if len(file_entry["bytes"]) == 0:
                    self._send_json(400, {"error": "Fail nota yang dipilih adalah kosong."})
                    return
                if len(file_entry["bytes"]) > MAX_UPLOAD_BYTES:
                    self._send_json(413, {"error": "Saiz fail nota melebihi 15 MB."})
                    return
                try:
                    extracted = extract_text_from_file(file_entry["filename"], file_entry["bytes"])
                except Exception as exc:
                    self._send_json(400, {"error": f"Gagal membaca fail nota: {exc}"})
                    return
                notes_text = (notes_text + "\n\n" + extracted).strip() if notes_text else extracted
                saved_file = STORAGE.save_file(
                    file_entry["filename"], file_entry["bytes"], file_entry["contentType"]
                )
                uploaded_file_meta = {
                    "id": f"mat-{uuid.uuid4().hex[:8]}",
                    "type": "file",
                    "title": f"Nota Sumber: {Path(file_entry['filename']).stem}",
                    "description": "Fail nota asal yang digunakan untuk menjana modul kursus ini.",
                    **saved_file,
                    "uploadedBy": uploader,
                    "uploadedAt": datetime.now(timezone.utc).isoformat(),
                }
        else:
            fields = self._read_json()
            if fields is None:
                return
            notes_text = str(fields.get("notesText", "")).strip()

        if len(notes_text) < 60:
            if uploaded_file_meta and uploaded_file_meta.get("storageKey"):
                STORAGE.delete_file(uploaded_file_meta["storageKey"])
            self._send_json(
                400,
                {"error": "Kandungan nota terlalu pendek. Sila masukkan sekurang-kurangnya beberapa ayat atau muat naik fail nota (.docx, .txt, .md)."},
            )
            return

        try:
            pass_score = int(fields.get("passScore", 70) or 70)
            question_count = int(fields.get("questionCount", 5) or 5)
            raw_bank = fields.get("bankCount", "")
            bank_count = int(raw_bank) if str(raw_bank).strip() else None
        except ValueError:
            pass_score, question_count, bank_count = 70, 5, None

        use_ai_raw = str(fields.get("useAi", "true")).strip().lower()
        use_ai = use_ai_raw not in ("false", "0", "no", "off")
        ai_model = str(fields.get("aiModel", "")).strip() or "qwen3.6-27b"
        include_graphics = str(fields.get("includeGraphics", "true")).strip().lower() not in ("false", "0", "no", "off")
        include_web_images = str(fields.get("includeWebImages", "true")).strip().lower() not in ("false", "0", "no", "off")

        try:
            if use_ai and ai_gateway_status().get("enabled"):
                new_course = build_course_with_ai(
                    raw_text=notes_text,
                    title=str(fields.get("title", "")).strip(),
                    code=str(fields.get("code", "")).strip(),
                    category=str(fields.get("category", "Latihan")).strip(),
                    trainer=str(fields.get("trainer", "Unit Pembangunan Bakat")).strip(),
                    pass_score=pass_score,
                    question_count=question_count,
                    bank_count=bank_count,
                    ai_model=ai_model,
                    include_graphics=include_graphics,
                    include_web_images=include_web_images,
                )
            else:
                new_course = build_course_from_notes(
                    raw_text=notes_text,
                    title=str(fields.get("title", "")).strip(),
                    code=str(fields.get("code", "")).strip(),
                    category=str(fields.get("category", "Latihan")).strip(),
                    trainer=str(fields.get("trainer", "Unit Pembangunan Bakat")).strip(),
                    pass_score=pass_score,
                    question_count=question_count,
                    bank_count=bank_count,
                )
        except Exception as exc:
            if uploaded_file_meta and uploaded_file_meta.get("storageKey"):
                STORAGE.delete_file(uploaded_file_meta["storageKey"])
            self._send_json(400, {"error": f"Gagal menjana kursus daripada nota: {exc}"})
            return

        if uploaded_file_meta:
            new_course["materials"].append(uploaded_file_meta)

        def mutate(data: dict[str, Any]) -> None:
            existing_codes = {c.get("code", "").upper() for c in data.get("courses", [])}
            while new_course["code"].upper() in existing_codes:
                new_course["code"] = f"SPD-{uuid.uuid4().hex[:3].upper()}"
            data.setdefault("courses", []).insert(0, new_course)

        STORAGE.mutate_data(mutate)
        self._send_json(
            201,
            {
                "course": {
                    "id": new_course["id"],
                    "code": new_course["code"],
                    "title": new_course["title"],
                    "moduleCount": len(new_course["modules"]),
                    "quizCount": min(int(new_course.get("quizPickCount", len(new_course["quiz"]))), len(new_course["quiz"])),
                    "quizBankCount": len(new_course["quiz"]),
                    "passScore": new_course["passScore"],
                    "generationMode": new_course.get("generationMode", "local"),
                    "fallbackReason": new_course.get("fallbackReason", ""),
                }
            },
        )

    def _handle_get_course_learn(self, course_id: str) -> None:
        user = self._require_user()
        if not user:
            return
        data = STORAGE.load_data()
        course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
        if not course:
            self._send_json(404, {"error": "Kursus tidak dijumpai."})
            return

        modules = course.get("modules", [])
        if not modules:
            self._send_json(400, {"error": "Kursus ini belum mempunyai modul pembacaan kendiri."})
            return

        learner_key = get_learner_key(user)
        progress = build_user_progress_summary(data, course, learner_key)

        # Mulakan pemasa bacaan untuk modul pertama yang belum selesai
        completed_set = set(progress.get("completedModuleIds", []))
        first_unread = next((m for m in modules if m["id"] not in completed_set), None)
        if first_unread and learner_key:
            read_key = f"{learner_key}::{course_id}::{first_unread['id']}"
            with MODULE_READ_LOCK:
                MODULE_READ_STARTS.setdefault(read_key, time.time())

        self._send_json(
            200,
            {
                "course": {
                    "id": course["id"],
                    "code": course["code"],
                    "title": course["title"],
                    "category": course["category"],
                    "trainer": course["trainer"],
                    "passScore": int(course.get("passScore", 70)),
                },
                "modules": modules,
                "progress": progress,
                "minReadSeconds": MODULE_MIN_READ_SECONDS,
            },
        )

    def _handle_start_module_read(self, course_id: str, module_id: str) -> None:
        user = self._require_user()
        if not user:
            return
        learner_key = get_learner_key(user)
        if not learner_key:
            self._send_json(401, {"error": "Sesi tidak sah."})
            return

        read_key = f"{learner_key}::{course_id}::{module_id}"
        with MODULE_READ_LOCK:
            started_at = MODULE_READ_STARTS.setdefault(read_key, time.time())
        elapsed = max(0, int(time.time() - started_at))
        remaining = max(0, MODULE_MIN_READ_SECONDS - elapsed)
        self._send_json(200, {"remainingSeconds": remaining, "minReadSeconds": MODULE_MIN_READ_SECONDS})

    def _handle_mark_module_progress(self, course_id: str) -> None:
        user = self._require_user()
        if not user:
            return
        body = self._read_json()
        if body is None:
            return
        module_id = str(body.get("moduleId", "")).strip()
        if not module_id:
            self._send_json(400, {"error": "ID modul diperlukan."})
            return

        learner_key = get_learner_key(user)
        if MODULE_MIN_READ_SECONDS > 0 and learner_key:
            read_key = f"{learner_key}::{course_id}::{module_id}"
            with MODULE_READ_LOCK:
                started_at = MODULE_READ_STARTS.get(read_key)
            if started_at is None:
                with MODULE_READ_LOCK:
                    MODULE_READ_STARTS[read_key] = time.time()
                self._send_json(
                    400,
                    {
                        "error": f"Sila baca nota modul ini sekurang-kurangnya {MODULE_MIN_READ_SECONDS} saat sebelum meneruskan.",
                        "remainingSeconds": MODULE_MIN_READ_SECONDS,
                    },
                )
                return
            elapsed = time.time() - started_at
            if elapsed < MODULE_MIN_READ_SECONDS - 1:
                remaining = max(1, int(MODULE_MIN_READ_SECONDS - elapsed))
                self._send_json(
                    400,
                    {
                        "error": f"Sila baca nota modul ini sekurang-kurangnya {MODULE_MIN_READ_SECONDS} saat (baki {remaining} saat).",
                        "remainingSeconds": remaining,
                    },
                )
                return
        outcome: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
            if not course:
                outcome["status"] = 404
                outcome["error"] = "Kursus tidak dijumpai."
                return
            valid_ids = {m["id"] for m in course.get("modules", [])}
            if module_id not in valid_ids:
                outcome["status"] = 400
                outcome["error"] = "Modul tidak sah bagi kursus ini."
                return

            prog_map = data.setdefault("learningProgress", {})
            key = f"{course_id}::{learner_key}"
            rec = prog_map.setdefault(
                key,
                {
                    "courseId": course_id,
                    "learnerKey": learner_key,
                    "completedModuleIds": [],
                    "attempts": 0,
                    "bestScore": None,
                    "passed": False,
                    "certificateId": None,
                },
            )
            if module_id not in rec["completedModuleIds"]:
                rec["completedModuleIds"].append(module_id)
            rec["updatedAt"] = datetime.now(timezone.utc).isoformat()
            outcome["progress"] = build_user_progress_summary(data, course, learner_key)

        STORAGE.mutate_data(mutate)
        if "error" in outcome:
            self._send_json(outcome["status"], {"error": outcome["error"]})
            return
        self._send_json(200, {"progress": outcome["progress"]})

    def _handle_quiz_start(self, course_id: str) -> None:
        """Mulakan cubaan kuiz baharu dengan susunan soalan & pilihan jawapan rawak berbeza."""
        user = self._require_user()
        if not user:
            return
        data = STORAGE.load_data()
        course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
        if not course:
            self._send_json(404, {"error": "Kursus tidak dijumpai."})
            return

        learner_key = get_learner_key(user)
        progress = build_user_progress_summary(data, course, learner_key)
        if not progress["canTakeQuiz"]:
            self._send_json(
                400,
                {"error": "Sila habiskan bacaan semua modul kursus (100%) terlebih dahulu sebelum menjawab kuiz."},
            )
            return

        raw_quiz = list(course.get("quiz", []))
        if not raw_quiz:
            self._send_json(400, {"error": "Kuiz belum tersedia bagi kursus ini."})
            return

        # Rawakkan bank soalan, pilih bilangan soalan yang ditetapkan, dan rawakkan pilihan A/B/C/D
        SECURE_RNG.shuffle(raw_quiz)
        pick_count = int(course.get("quizPickCount") or len(raw_quiz))
        selected_quiz = raw_quiz[: min(pick_count, len(raw_quiz))]

        attempt_id = f"att-{secrets.token_urlsafe(12)}"
        client_questions = []
        answer_key: dict[str, dict[str, Any]] = {}

        for q in selected_quiz:
            indexed_opts = list(enumerate(q.get("options", [])))
            SECURE_RNG.shuffle(indexed_opts)

            shuffled_texts = []
            new_correct_idx = 0
            for new_idx, (orig_idx, text) in enumerate(indexed_opts):
                shuffled_texts.append(text)
                if orig_idx == int(q.get("correctIndex", 0)):
                    new_correct_idx = new_idx

            qid = q["id"]
            client_questions.append(
                {
                    "id": qid,
                    "moduleTitle": q.get("moduleTitle", ""),
                    "prompt": q["prompt"],
                    "options": shuffled_texts,
                }
            )
            answer_key[qid] = {
                "correctIndex": new_correct_idx,
                "correctText": shuffled_texts[new_correct_idx] if shuffled_texts else "",
                "explanation": q.get("explanation", ""),
                "prompt": q["prompt"],
            }

        with QUIZ_ATTEMPTS_LOCK:
            # Bersihkan cubaan lama yang tamat tempoh
            now = time.time()
            expired = [k for k, v in QUIZ_ATTEMPTS.items() if v["expiresAt"] < now]
            for k in expired:
                QUIZ_ATTEMPTS.pop(k, None)

            QUIZ_ATTEMPTS[attempt_id] = {
                "courseId": course_id,
                "learnerKey": learner_key,
                "answerKey": answer_key,
                "orderIds": [q["id"] for q in client_questions],
                "expiresAt": now + QUIZ_ATTEMPT_TTL_SECONDS,
            }

        self._send_json(
            200,
            {
                "attemptId": attempt_id,
                "passScore": int(course.get("passScore", 70)),
                "questions": client_questions,
            },
        )

    def _handle_quiz_submit(self, course_id: str) -> None:
        """Semak jawapan kuiz di pelayan; keluarkan sijil jika lulus, minta ulang jawab jika gagal."""
        user = self._require_user()
        if not user:
            return
        body = self._read_json()
        if body is None:
            return

        attempt_id = str(body.get("attemptId", "")).strip()
        answers = body.get("answers", {})
        if not attempt_id or not isinstance(answers, dict):
            self._send_json(400, {"error": "Data penghantaran kuiz tidak sah."})
            return

        learner_key = get_learner_key(user)
        with QUIZ_ATTEMPTS_LOCK:
            attempt = QUIZ_ATTEMPTS.get(attempt_id)
            if not attempt or attempt["courseId"] != course_id or attempt["learnerKey"] != learner_key:
                self._send_json(400, {"error": "Sesi kuiz telah tamat atau tidak sah. Sila mulakan cubaan baharu."})
                return
            QUIZ_ATTEMPTS.pop(attempt_id, None)

        answer_key = attempt["answerKey"]
        order_ids = attempt["orderIds"]
        if len(answers) < len(order_ids):
            # Kembalikan cubaan jika belum habis jawab? Lebih selamat: semak dan minta lengkapkan semua soalan sebelum tolak
            self._send_json(400, {"error": "Sila jawab semua soalan kuiz sebelum menghantar."})
            return

        correct_count = 0
        review_items = []
        for qid in order_ids:
            meta = answer_key[qid]
            try:
                chosen = int(answers.get(qid, -1))
            except (TypeError, ValueError):
                chosen = -1
            is_correct = chosen == meta["correctIndex"]
            if is_correct:
                correct_count += 1
            review_items.append(
                {
                    "id": qid,
                    "prompt": meta["prompt"],
                    "isCorrect": is_correct,
                    "explanation": meta["explanation"],
                }
            )

        total_questions = len(order_ids)
        score_percent = int(round((correct_count / total_questions) * 100)) if total_questions > 0 else 0

        outcome: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
            if not course:
                outcome["status"] = 404
                outcome["error"] = "Kursus tidak dijumpai."
                return

            pass_score = int(course.get("passScore", 70))
            passed_now = score_percent >= pass_score

            prog_map = data.setdefault("learningProgress", {})
            key = f"{course_id}::{learner_key}"
            rec = prog_map.setdefault(
                key,
                {
                    "courseId": course_id,
                    "learnerKey": learner_key,
                    "completedModuleIds": [m["id"] for m in course.get("modules", [])],
                    "attempts": 0,
                    "bestScore": None,
                    "passed": False,
                    "certificateId": None,
                },
            )
            rec["attempts"] = int(rec.get("attempts", 0)) + 1
            prev_best = rec.get("bestScore")
            rec["bestScore"] = score_percent if prev_best is None else max(int(prev_best), score_percent)
            rec["lastAttemptAt"] = datetime.now(timezone.utc).isoformat()

            cert_obj = None
            if passed_now:
                rec["passed"] = True
                if rec.get("certificateId"):
                    cert_obj = next(
                        (c for c in data.get("certificates", []) if c["id"] == rec["certificateId"]),
                        None,
                    )
                if not cert_obj:
                    year = datetime.now(timezone.utc).year
                    cert_id = f"SIJIL-{year}-{secrets.token_hex(3).upper()}"
                    cert_obj = {
                        "id": cert_id,
                        "courseId": course["id"],
                        "courseCode": course["code"],
                        "courseTitle": course["title"],
                        "durationHours": course.get("durationHours", 1),
                        "learnerKey": learner_key,
                        "staffName": user.get("displayName", "Kakitangan"),
                        "staffId": user.get("staffId") or user.get("username", "ADMIN"),
                        "staffDept": user.get("staffDept") or "Organisasi Dalaman",
                        "scorePercent": score_percent,
                        "issuedAt": datetime.now(timezone.utc).isoformat(),
                    }
                    data.setdefault("certificates", []).insert(0, cert_obj)
                    rec["certificateId"] = cert_id

            outcome["result"] = {
                "passed": passed_now,
                "scorePercent": score_percent,
                "correctCount": correct_count,
                "totalQuestions": total_questions,
                "passScore": pass_score,
                "attempts": rec["attempts"],
                "certificate": cert_obj,
                "review": review_items,
            }

        STORAGE.mutate_data(mutate)
        if "error" in outcome:
            self._send_json(outcome["status"], {"error": outcome["error"]})
            return
        self._send_json(200, outcome["result"])

    def _handle_get_certificate(self, cert_id: str) -> None:
        data = STORAGE.load_data()
        cert = next((c for c in data.get("certificates", []) if c.get("id") == cert_id), None)
        if not cert:
            self._send_json(404, {"error": "Sijil tidak dijumpai."})
            return
        self._send_json(200, {"certificate": cert})

    def _handle_admin_get_course_content(self, course_id: str) -> None:
        data = STORAGE.load_data()
        course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
        if not course:
            self._send_json(404, {"error": "Kursus tidak dijumpai."})
            return
        self._send_json(
            200,
            {
                "course": {
                    "id": course["id"],
                    "code": course["code"],
                    "title": course["title"],
                    "passScore": int(course.get("passScore", 70)),
                    "quizPickCount": int(course.get("quizPickCount") or len(course.get("quiz", []))),
                },
                "modules": course.get("modules", []),
                "quiz": course.get("quiz", []),
            },
        )

    def _handle_admin_update_course_content(self, course_id: str) -> None:
        body = self._read_json()
        if body is None:
            return

        try:
            pass_score = int(body.get("passScore", 70))
            quiz_pick_count = int(body.get("quizPickCount", 5))
        except (TypeError, ValueError):
            self._send_json(400, {"error": "Markah lulus dan bilangan soalan mesti berupa nombor bulat."})
            return

        if pass_score < 50 or pass_score > 100:
            self._send_json(400, {"error": "Markah lulus mestilah antara 50% hingga 100%."})
            return

        raw_modules = body.get("modules", [])
        raw_quiz = body.get("quiz", [])
        if not isinstance(raw_modules, list) or not isinstance(raw_quiz, list):
            self._send_json(400, {"error": "Format modul atau kuiz tidak sah."})
            return

        cleaned_modules: list[dict[str, Any]] = []
        for idx, m in enumerate(raw_modules, start=1):
            if not isinstance(m, dict):
                continue
            m_title = str(m.get("title", "")).strip()
            m_content = str(m.get("content", "")).strip()
            if not m_title or not m_content:
                self._send_json(400, {"error": f"Tajuk dan kandungan Modul {idx} tidak boleh kosong."})
                return
            raw_kps = m.get("keyPoints", [])
            if isinstance(raw_kps, str):
                kps = [line.strip() for line in raw_kps.splitlines() if line.strip()]
            elif isinstance(raw_kps, list):
                kps = [str(x).strip() for x in raw_kps if str(x).strip()]
            else:
                kps = []
            est_mins = max(1, (len(m_content.split()) + 139) // 140)
            cleaned_modules.append(
                {
                    "id": str(m.get("id", "")).strip() or f"mod-{idx}-{uuid.uuid4().hex[:5]}",
                    "order": idx,
                    "title": m_title,
                    "content": m_content,
                    "keyPoints": kps,
                    "estMinutes": est_mins,
                }
            )

        cleaned_quiz: list[dict[str, Any]] = []
        for idx, q in enumerate(raw_quiz, start=1):
            if not isinstance(q, dict):
                continue
            q_prompt = str(q.get("prompt", "")).strip()
            raw_opts = q.get("options", [])
            opts = [str(o).strip() for o in raw_opts if str(o).strip()] if isinstance(raw_opts, list) else []
            if not q_prompt or len(opts) < 2:
                self._send_json(400, {"error": f"Soalan {idx} memerlukan teks soalan dan sekurang-kurangnya 2 pilihan jawapan."})
                return
            try:
                correct_idx = int(q.get("correctIndex", 0))
            except (TypeError, ValueError):
                correct_idx = 0
            if correct_idx < 0 or correct_idx >= len(opts):
                correct_idx = 0
            cleaned_quiz.append(
                {
                    "id": str(q.get("id", "")).strip() or f"q-{uuid.uuid4().hex[:6]}",
                    "moduleTitle": str(q.get("moduleTitle", "")).strip() or "Umum",
                    "prompt": q_prompt,
                    "options": opts,
                    "correctIndex": correct_idx,
                    "explanation": str(q.get("explanation", "")).strip() or "Rujuk nota modul berkaitan.",
                }
            )

        effective_pick = min(max(1, quiz_pick_count), len(cleaned_quiz)) if cleaned_quiz else 0
        outcome: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
            if not course:
                outcome["status"] = 404
                outcome["error"] = "Kursus tidak dijumpai."
                return
            course["modules"] = cleaned_modules
            course["quiz"] = cleaned_quiz
            course["passScore"] = pass_score
            course["quizPickCount"] = effective_pick

        STORAGE.mutate_data(mutate)
        if "error" in outcome:
            self._send_json(outcome["status"], {"error": outcome["error"]})
            return
        self._send_json(
            200,
            {
                "ok": True,
                "moduleCount": len(cleaned_modules),
                "quizBankCount": len(cleaned_quiz),
                "quizCount": effective_pick,
            },
        )

    def _handle_create_course(self) -> None:
        body = self._read_json()
        if body is None:
            return

        error_holder: dict[str, str] = {}
        created_holder: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            cleaned, err = validate_course_payload(body, data.get("courses", []))
            if err:
                error_holder["error"] = err
                return
            new_course = {
                "id": f"kdp-{uuid.uuid4().hex[:6]}",
                **cleaned,
                "seatsTaken": 0,
                "materials": [],
                "modules": [],
                "quiz": [],
                "passScore": 70,
            }
            data.setdefault("courses", []).insert(0, new_course)
            created_holder["course"] = new_course

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(400, {"error": error_holder["error"]})
            return
        self._send_json(201, {"course": created_holder["course"]})

    def _handle_update_course(self, course_id: str) -> None:
        body = self._read_json()
        if body is None:
            return

        error_holder: dict[str, Any] = {}
        updated_holder: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            courses = data.get("courses", [])
            target = next((c for c in courses if c["id"] == course_id), None)
            if not target:
                error_holder["status"] = 404
                error_holder["error"] = "Kursus tidak dijumpai."
                return
            cleaned, err = validate_course_payload(body, courses, editing_id=course_id)
            if err:
                error_holder["status"] = 400
                error_holder["error"] = err
                return
            target.update(cleaned)
            updated_holder["course"] = target

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(error_holder["status"], {"error": error_holder["error"]})
            return
        self._send_json(200, {"course": updated_holder["course"]})

    def _handle_delete_course(self, course_id: str) -> None:
        files_to_remove: list[str] = []
        found = {"ok": False}

        def mutate(data: dict[str, Any]) -> None:
            courses = data.get("courses", [])
            target = next((c for c in courses if c["id"] == course_id), None)
            if not target:
                return
            found["ok"] = True
            for mat in target.get("materials", []):
                if mat.get("type") == "file" and mat.get("storageKey"):
                    files_to_remove.append(mat["storageKey"])
            data["courses"] = [c for c in courses if c["id"] != course_id]
            data["registrations"] = [
                r for r in data.get("registrations", []) if r.get("courseId") != course_id
            ]

        STORAGE.mutate_data(mutate)
        if not found["ok"]:
            self._send_json(404, {"error": "Kursus tidak dijumpai."})
            return

        for key in files_to_remove:
            STORAGE.delete_file(key)
        self._send_json(200, {"ok": True})

    def _handle_add_material(self, course_id: str) -> None:
        content_type = self.headers.get("Content-Type", "")
        user = self._current_user()
        uploader = user.get("displayName", "Admin") if user else "Admin"

        if content_type.startswith("multipart/form-data"):
            raw = self._read_body()
            if raw is None:
                return
            fields, files = parse_multipart_form(content_type, raw)
            file_entry = files.get("file")
            if not file_entry or not file_entry.get("filename"):
                self._send_json(400, {"error": "Sila pilih fail nota untuk dimuat naik."})
                return

            file_bytes = file_entry["bytes"]
            if len(file_bytes) == 0:
                self._send_json(400, {"error": "Fail yang dipilih adalah kosong."})
                return
            if len(file_bytes) > MAX_UPLOAD_BYTES:
                self._send_json(413, {"error": "Saiz fail melebihi had maksimum 15 MB."})
                return

            ext = Path(file_entry["filename"]).suffix.lower()
            if ext not in ALLOWED_EXTENSIONS:
                allowed_list = ", ".join(sorted(ALLOWED_EXTENSIONS))
                self._send_json(
                    400,
                    {"error": f"Jenis fail '{ext or 'tiada sambungan'}' tidak dibenarkan. Jenis dibenarkan: {allowed_list}"},
                )
                return

            title = fields.get("title", "").strip() or Path(file_entry["filename"]).stem
            description = fields.get("description", "").strip()

            current_data = STORAGE.load_data()
            if not any(c["id"] == course_id for c in current_data.get("courses", [])):
                self._send_json(404, {"error": "Kursus tidak dijumpai."})
                return

            saved_meta = STORAGE.save_file(
                file_entry["filename"], file_bytes, file_entry["contentType"]
            )
            material = {
                "id": f"mat-{uuid.uuid4().hex[:8]}",
                "type": "file",
                "title": title,
                "description": description,
                **saved_meta,
                "uploadedBy": uploader,
                "uploadedAt": datetime.now(timezone.utc).isoformat(),
            }
        else:
            body = self._read_json()
            if body is None:
                return
            title = str(body.get("title", "")).strip()
            url = str(body.get("url", "")).strip()
            description = str(body.get("description", "")).strip()
            if len(title) < 3:
                self._send_json(400, {"error": "Sila masukkan tajuk bahan atau pautan."})
                return
            if not is_valid_http_url(url):
                self._send_json(400, {"error": "Pautan mesti bermula dengan http:// atau https://."})
                return
            material = {
                "id": f"mat-{uuid.uuid4().hex[:8]}",
                "type": "link",
                "title": title,
                "url": url,
                "description": description,
                "uploadedBy": uploader,
                "uploadedAt": datetime.now(timezone.utc).isoformat(),
            }

        found = {"ok": False}

        def mutate(data: dict[str, Any]) -> None:
            course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
            if not course:
                return
            found["ok"] = True
            course.setdefault("materials", []).append(material)

        STORAGE.mutate_data(mutate)
        if not found["ok"]:
            if material.get("type") == "file" and material.get("storageKey"):
                STORAGE.delete_file(material["storageKey"])
            self._send_json(404, {"error": "Kursus tidak dijumpai."})
            return

        self._send_json(201, {"material": material})

    def _handle_delete_material(self, course_id: str, material_id: str) -> None:
        removed: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
            if not course:
                return
            mats = course.get("materials", [])
            target = next((m for m in mats if m["id"] == material_id), None)
            if not target:
                return
            removed["mat"] = target
            course["materials"] = [m for m in mats if m["id"] != material_id]

        STORAGE.mutate_data(mutate)
        if "mat" not in removed:
            self._send_json(404, {"error": "Bahan tidak dijumpai."})
            return

        mat = removed["mat"]
        if mat.get("type") == "file" and mat.get("storageKey"):
            STORAGE.delete_file(mat["storageKey"])
        self._send_json(200, {"ok": True})

    def _handle_download_material(self, material_id: str) -> None:
        data = STORAGE.load_data()
        target_mat = None
        for course in data.get("courses", []):
            for mat in course.get("materials", []):
                if mat.get("id") == material_id:
                    target_mat = mat
                    break
            if target_mat:
                break

        if not target_mat or target_mat.get("type") != "file":
            self._send_json(404, {"error": "Fail bahan tidak dijumpai."})
            return

        try:
            file_bytes, _ = STORAGE.read_file(target_mat["storageKey"])
        except FileNotFoundError:
            self._send_json(404, {"error": "Fail asal tidak lagi wujud dalam storan."})
            return
        except Exception as exc:
            print(f"[Portal] Ralat muat turun bahan {material_id}: {exc}")
            self._send_json(500, {"error": "Gagal memuat turun fail daripada storan buat masa ini."})
            return

        file_name = target_mat.get("fileName", "nota")
        mime_type = target_mat.get("mimeType") or mimetypes.guess_type(file_name)[0] or "application/octet-stream"
        quoted_name = urllib.parse.quote(file_name)
        headers = {
            "Content-Disposition": f"attachment; filename=\"{file_name}\"; filename*=UTF-8''{quoted_name}",
            "Cache-Control": "private, max-age=300",
        }
        self._send_bytes(200, file_bytes, mime_type, extra_headers=headers)

    def _handle_create_registration(self) -> None:
        body = self._read_json()
        if body is None:
            return

        course_id = str(body.get("courseId", "")).strip()
        staff_name = str(body.get("staffName", "")).strip()
        staff_id = str(body.get("staffId", "")).strip().upper()
        staff_email = str(body.get("staffEmail", "")).strip()
        staff_dept = str(body.get("staffDept", "")).strip()
        supervisor_email = str(body.get("supervisorEmail", "")).strip()

        if len(staff_name) < 3:
            self._send_json(400, {"error": "Sila masukkan nama penuh kakitangan."})
            return
        if len(staff_id) < 3:
            self._send_json(400, {"error": "Sila masukkan ID kakitangan yang sah."})
            return
        if not is_valid_email(staff_email):
            self._send_json(400, {"error": "Sila masukkan alamat e-mel rasmi yang sah."})
            return
        if not staff_dept:
            self._send_json(400, {"error": "Sila pilih jabatan atau unit anda."})
            return
        if not is_valid_email(supervisor_email):
            self._send_json(400, {"error": "Sila masukkan alamat e-mel penyelia yang sah."})
            return

        error_holder: dict[str, Any] = {}
        created_holder: dict[str, Any] = {}
        matched_staff_holder: dict[str, Any] = {}
        current_user = self._current_user()

        def mutate(data: dict[str, Any]) -> None:
            directory = data.get("staffDirectory", [])
            if not directory:
                error_holder["status"] = 403
                error_holder["error"] = "Senarai kakitangan belum didaftarkan oleh Admin. Sila hubungi Admin Latihan."
                return

            staff_rec = next(
                (s for s in directory if str(s.get("staffId", "")).strip().upper() == staff_id),
                None,
            )
            if not staff_rec or not staff_rec.get("active", True):
                error_holder["status"] = 403
                error_holder["error"] = "ID Kakitangan ini tidak berdaftar atau tidak aktif dalam senarai rasmi SPD."
                return

            if not current_user and staff_rec.get("pinHash"):
                error_holder["status"] = 401
                error_holder["error"] = "Akaun ini dilindungi PIN. Sila log masuk terlebih dahulu sebelum mendaftar kursus."
                return

            matched_staff_holder["staff"] = staff_rec

            course = next((c for c in data.get("courses", []) if c["id"] == course_id), None)
            if not course:
                error_holder["status"] = 404
                error_holder["error"] = "Kursus yang dipilih tidak dijumpai."
                return

            regs = data.setdefault("registrations", [])
            if any(
                r.get("courseId") == course_id and r.get("staffId", "").upper() == staff_id
                for r in regs
            ):
                error_holder["status"] = 409
                error_holder["error"] = f"ID kakitangan {staff_id} telah pun berdaftar bagi kursus ini."
                return

            live_taken = sum(1 for r in regs if r.get("courseId") == course_id)
            if int(course.get("seatsTaken", 0)) + live_taken >= int(course.get("seatsTotal", 0)):
                error_holder["status"] = 409
                error_holder["error"] = "Maaf, tempat bagi kursus ini telah penuh."
                return

            record = {
                "id": f"reg-{uuid.uuid4().hex[:8]}",
                "courseId": course["id"],
                "courseCode": course["code"],
                "courseTitle": course["title"],
                "staffName": staff_rec.get("name") or staff_name,
                "staffId": staff_id,
                "staffEmail": staff_email or staff_rec.get("email", ""),
                "staffDept": staff_dept or staff_rec.get("dept", "Seksyen Penawanan Data"),
                "supervisorEmail": supervisor_email,
                "registeredAt": datetime.now(timezone.utc).isoformat(),
            }
            regs.insert(0, record)
            created_holder["registration"] = record

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(error_holder["status"], {"error": error_holder["error"]})
            return

        headers: dict[str, str] = {}
        if not current_user:
            rec = matched_staff_holder.get("staff", {})
            staff_user = {
                "role": "staff",
                "displayName": rec.get("name") or staff_name,
                "staffId": staff_id,
                "staffEmail": rec.get("email") or staff_email,
                "staffDept": rec.get("dept") or staff_dept,
            }
            token = create_session(staff_user)
            headers["Set-Cookie"] = self._build_session_cookie(token, SESSION_TTL_SECONDS)

        self._send_json(201, {"registration": created_holder["registration"]}, extra_headers=headers)

    def _handle_delete_registration(self, reg_id: str) -> None:
        user = self._current_user()
        if not user:
            self._send_json(401, {"error": "Sila log masuk untuk membatalkan pendaftaran."})
            return

        outcome: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            regs = data.get("registrations", [])
            target = next((r for r in regs if r.get("id") == reg_id), None)
            if not target:
                outcome["status"] = 404
                outcome["error"] = "Rekod pendaftaran tidak dijumpai."
                return

            if user.get("role") != "admin" and target.get("staffId", "").upper() != user.get("staffId", "").upper():
                outcome["status"] = 403
                outcome["error"] = "Anda hanya boleh membatalkan pendaftaran milik anda sendiri."
                return

            data["registrations"] = [r for r in regs if r.get("id") != reg_id]
            outcome["ok"] = True

        STORAGE.mutate_data(mutate)
        if "error" in outcome:
            self._send_json(outcome["status"], {"error": outcome["error"]})
            return
        self._send_json(200, {"ok": True})

    def _build_learning_report_rows(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        courses_by_id = {c["id"]: c for c in data.get("courses", [])}
        certs_by_id = {c["id"]: c for c in data.get("certificates", [])}
        regs_by_staff: dict[str, dict[str, Any]] = {}
        for r in data.get("registrations", []):
            sid = str(r.get("staffId", "")).upper()
            if sid and sid not in regs_by_staff:
                regs_by_staff[sid] = r
        dir_by_staff: dict[str, dict[str, Any]] = {
            str(s.get("staffId", "")).upper(): s for s in data.get("staffDirectory", []) if s.get("staffId")
        }

        rows: list[dict[str, Any]] = []
        for _, rec in data.get("learningProgress", {}).items():
            cid = rec.get("courseId", "")
            course = courses_by_id.get(cid)
            if not course:
                continue
            modules = course.get("modules", [])
            total_mods = len(modules)
            valid_ids = {m["id"] for m in modules}
            done_mods = len([mid for mid in rec.get("completedModuleIds", []) if mid in valid_ids])
            percent = int(round((done_mods / total_mods) * 100)) if total_mods > 0 else 0

            learner_key = str(rec.get("learnerKey", ""))
            cert_id = rec.get("certificateId")
            cert = certs_by_id.get(cert_id) if cert_id else None

            staff_id = learner_key.split(":", 1)[1] if ":" in learner_key else learner_key
            reg_match = regs_by_staff.get(staff_id.upper(), {})
            dir_match = dir_by_staff.get(staff_id.upper(), {})

            staff_name = (
                (cert or {}).get("staffName")
                or dir_match.get("name")
                or reg_match.get("staffName")
                or ("Admin Latihan" if learner_key.startswith("admin:") else staff_id)
            )
            staff_dept = (
                (cert or {}).get("staffDept")
                or dir_match.get("dept")
                or reg_match.get("staffDept")
                or "Seksyen Penawanan Data"
            )

            rows.append(
                {
                    "courseId": cid,
                    "courseCode": course.get("code", ""),
                    "courseTitle": course.get("title", ""),
                    "durationHours": int(course.get("durationHours", 1)),
                    "learnerKey": learner_key,
                    "staffId": staff_id,
                    "staffName": staff_name,
                    "staffDept": staff_dept,
                    "completedModules": done_mods,
                    "totalModules": total_mods,
                    "percent": percent,
                    "attempts": int(rec.get("attempts", 0)),
                    "bestScore": rec.get("bestScore"),
                    "passed": bool(rec.get("passed", False)),
                    "certificateId": cert_id,
                    "issuedAt": (cert or {}).get("issuedAt", ""),
                    "updatedAt": rec.get("updatedAt", ""),
                }
            )

        rows.sort(key=lambda x: x.get("updatedAt") or x.get("issuedAt") or "", reverse=True)
        return rows

    def _handle_admin_learning_report(self) -> None:
        data = STORAGE.load_data()
        rows = self._build_learning_report_rows(data)
        summary = {
            "totalRecords": len(rows),
            "totalPassed": sum(1 for r in rows if r["passed"]),
            "totalInProgress": sum(1 for r in rows if not r["passed"] and r["percent"] > 0),
            "totalCertificates": sum(1 for r in rows if r.get("certificateId")),
        }
        self._send_json(200, {"rows": rows, "summary": summary})

    def _handle_export_learning_report_csv(self) -> None:
        data = STORAGE.load_data()
        rows = self._build_learning_report_rows(data)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "ID Kakitangan",
                "Nama Kakitangan",
                "Jabatan / Unit",
                "Kod Kursus",
                "Tajuk Kursus",
                "Jam Latihan",
                "Modul Selesai",
                "Jumlah Modul",
                "Kemajuan (%)",
                "Cubaan Kuiz",
                "Markah Terbaik (%)",
                "Status",
                "No. Sijil",
                "Tarikh Sijil (UTC)",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    csv_safe_cell(r["staffId"]),
                    csv_safe_cell(r["staffName"]),
                    csv_safe_cell(r["staffDept"]),
                    csv_safe_cell(r["courseCode"]),
                    csv_safe_cell(r["courseTitle"]),
                    r["durationHours"],
                    r["completedModules"],
                    r["totalModules"],
                    r["percent"],
                    r["attempts"],
                    "" if r["bestScore"] is None else r["bestScore"],
                    "Lulus & Bersijil" if r["passed"] else "Sedang Belajar",
                    csv_safe_cell(r["certificateId"] or ""),
                    csv_safe_cell(r["issuedAt"]),
                ]
            )
        csv_bytes = ("\ufeff" + output.getvalue()).encode("utf-8")
        headers = {
            "Content-Disposition": 'attachment; filename="laporan-kemajuan-latihan.csv"',
            "Cache-Control": "no-store",
        }
        self._send_bytes(200, csv_bytes, "text/csv; charset=utf-8", extra_headers=headers)

    def _handle_export_csv(self) -> None:
        data = STORAGE.load_data()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "Kod Kursus",
                "Tajuk Kursus",
                "Nama Kakitangan",
                "ID Kakitangan",
                "E-mel Kakitangan",
                "Jabatan / Unit",
                "E-mel Penyelia",
                "Tarikh Daftar (UTC)",
            ]
        )
        for r in data.get("registrations", []):
            writer.writerow(
                [
                    csv_safe_cell(r.get("courseCode", "")),
                    csv_safe_cell(r.get("courseTitle", "")),
                    csv_safe_cell(r.get("staffName", "")),
                    csv_safe_cell(r.get("staffId", "")),
                    csv_safe_cell(r.get("staffEmail", "")),
                    csv_safe_cell(r.get("staffDept", "")),
                    csv_safe_cell(r.get("supervisorEmail", "")),
                    csv_safe_cell(r.get("registeredAt", "")),
                ]
            )

        csv_bytes = ("\ufeff" + output.getvalue()).encode("utf-8")
        headers = {
            "Content-Disposition": 'attachment; filename="senarai-peserta-kursus.csv"',
            "Cache-Control": "no-store",
        }
        self._send_bytes(200, csv_bytes, "text/csv; charset=utf-8", extra_headers=headers)

    # ------------------------------------------------------------------
    # Admin Staff Directory (Senarai Kakitangan Rasmi SPD)
    # ------------------------------------------------------------------
    def _handle_admin_list_staff(self) -> None:
        data = STORAGE.load_data()
        staff_list = [sanitize_staff_record(s) for s in data.get("staffDirectory", [])]
        staff_list.sort(key=lambda s: (not s["active"], s["name"].lower(), s["staffId"].lower()))
        self._send_json(200, {"staff": staff_list})

    def _handle_admin_create_staff(self) -> None:
        body = self._read_json()
        if body is None:
            return

        requested_staff_id = str(body.get("staffId", "")).strip().upper()
        name = str(body.get("name", "")).strip()
        email = str(body.get("email", "")).strip()
        dept = str(body.get("dept", "")).strip() or "Seksyen Penawanan Data"
        pin = str(body.get("pin", "")).strip()
        active = bool(body.get("active", True))

        if len(name) < 2:
            self._send_json(400, {"error": "Nama penuh kakitangan diperlukan."})
            return
        if requested_staff_id and (len(requested_staff_id) < 2 or not re.match(r"^[A-Z0-9._/-]+$", requested_staff_id)):
            self._send_json(400, {"error": "ID Kakitangan tidak sah (gunakan huruf, nombor, atau tanda - / _)."})
            return
        if email and not is_valid_email(email):
            self._send_json(400, {"error": "Format e-mel kakitangan tidak sah."})
            return
        if pin and len(pin) < 4:
            self._send_json(400, {"error": "Kata laluan mestilah sekurang-kurangnya 4 aksara (atau biarkan kosong untuk jana automatik)."})
            return

        error_holder: dict[str, Any] = {}
        created_holder: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            directory = data.setdefault("staffDirectory", [])
            existing_ids = {str(s.get("staffId", "")).strip().upper() for s in directory}
            if requested_staff_id:
                if requested_staff_id in existing_ids:
                    error_holder["status"] = 409
                    error_holder["error"] = f"ID Kakitangan {requested_staff_id} sudah wujud dalam senarai."
                    return
                final_staff_id = requested_staff_id
            else:
                final_staff_id = generate_staff_id(name, existing_ids)

            temp_password = pin if pin else generate_temp_password()
            must_change = bool(body.get("mustChangePassword", True))

            now_iso = datetime.now(timezone.utc).isoformat()
            rec = {
                "id": f"stf-{uuid.uuid4().hex[:8]}",
                "staffId": final_staff_id,
                "name": name,
                "email": email,
                "dept": dept,
                "active": active,
                "pinHash": hash_pin(temp_password),
                "mustChangePassword": must_change,
                "createdAt": now_iso,
                "updatedAt": now_iso,
            }
            directory.append(rec)
            created_holder["staff"] = sanitize_staff_record(rec)
            created_holder["tempPassword"] = temp_password

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(error_holder["status"], {"error": error_holder["error"]})
            return
        self._send_json(
            201,
            {
                "staff": created_holder["staff"],
                "tempPassword": created_holder["tempPassword"],
            },
        )

    def _handle_admin_bulk_staff(self) -> None:
        body = self._read_json()
        if body is None:
            return

        raw_text = str(body.get("lines", "")).strip()
        default_dept = str(body.get("defaultDept", "")).strip() or "Seksyen Penawanan Data"
        if not raw_text:
            self._send_json(400, {"error": "Sila tampal sekurang-kurangnya satu baris nama kakitangan."})
            return

        parsed_rows: list[dict[str, str]] = []
        skipped_invalid = 0
        header_tokens = {"ID", "ID KAKITANGAN", "NO STAF", "NO. STAF", "STAFF ID", "STAFFID", "NAMA", "NAMA PENUH", "NAME", "FULL NAME"}

        for raw_line in raw_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if "\t" in line:
                parts = [p.strip() for p in line.split("\t") if p.strip() != ""]
            elif ";" in line:
                parts = [p.strip() for p in line.split(";")]
            elif "," in line:
                parts = [p.strip() for p in line.split(",")]
            else:
                parts = [line]

            if not parts:
                continue

            first_upper = parts[0].upper()
            if first_upper in header_tokens:
                continue

            sid = ""
            name = ""
            email = ""
            pin = ""

            if len(parts) == 1:
                # Hanya nama penuh -> ID & kata laluan dijana automatik
                name = parts[0]
            elif len(parts) == 2:
                # Sama ada (Nama, E-mel) atau (ID, Nama)
                if "@" in parts[1] and is_valid_email(parts[1]):
                    name = parts[0]
                    email = parts[1]
                elif re.match(r"^[A-Z0-9._/-]+$", first_upper) and " " not in parts[0] and len(parts[0]) >= 2:
                    sid = first_upper
                    name = parts[1]
                else:
                    name = parts[0]
            else:
                # 3+ kolum: semak sama ada kolum 1 ialah ID atau Nama
                if re.match(r"^[A-Z0-9._/-]+$", first_upper) and " " not in parts[0] and len(parts[0]) >= 2:
                    sid = first_upper
                    name = parts[1]
                    email = parts[2] if len(parts) >= 3 else ""
                    pin = parts[3] if len(parts) >= 4 else ""
                else:
                    name = parts[0]
                    email = parts[1] if is_valid_email(parts[1]) else ""
                    pin = parts[2] if len(parts) >= 3 else ""

            if len(name) < 2:
                skipped_invalid += 1
                continue
            if email and not is_valid_email(email):
                if not pin and len(email) >= 4 and "@" not in email:
                    pin = email
                    email = ""
                else:
                    email = ""
            if pin and len(pin) < 4:
                pin = ""

            parsed_rows.append({"staffId": sid, "name": name, "email": email, "pin": pin})

        if not parsed_rows:
            self._send_json(
                400,
                {"error": "Tiada baris kakitangan yang sah dijumpai. Tampal senarai Nama Penuh (satu nama setiap baris) atau Nama, E-mel."},
            )
            return

        result_holder: dict[str, Any] = {"added": 0, "skipped": skipped_invalid, "created": []}

        def mutate(data: dict[str, Any]) -> None:
            directory = data.setdefault("staffDirectory", [])
            existing_ids = {str(s.get("staffId", "")).strip().upper() for s in directory}
            now_iso = datetime.now(timezone.utc).isoformat()
            added_count = 0
            dup_count = 0
            created_creds: list[dict[str, str]] = []
            for row in parsed_rows:
                final_sid = row["staffId"] or generate_staff_id(row["name"], existing_ids)
                if final_sid in existing_ids:
                    dup_count += 1
                    continue
                existing_ids.add(final_sid)
                temp_pw = row["pin"] if row["pin"] else generate_temp_password()
                directory.append(
                    {
                        "id": f"stf-{uuid.uuid4().hex[:8]}",
                        "staffId": final_sid,
                        "name": row["name"],
                        "email": row["email"],
                        "dept": default_dept,
                        "active": True,
                        "pinHash": hash_pin(temp_pw),
                        "mustChangePassword": True,
                        "createdAt": now_iso,
                        "updatedAt": now_iso,
                    }
                )
                created_creds.append(
                    {
                        "staffId": final_sid,
                        "name": row["name"],
                        "email": row["email"],
                        "tempPassword": temp_pw,
                    }
                )
                added_count += 1
            result_holder["added"] = added_count
            result_holder["skipped"] = skipped_invalid + dup_count
            result_holder["total"] = len(directory)
            result_holder["created"] = created_creds

        STORAGE.mutate_data(mutate)
        self._send_json(201, result_holder)

    def _handle_admin_reset_staff_password(self, staff_rec_id: str) -> None:
        error_holder: dict[str, Any] = {}
        result_holder: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            directory = data.setdefault("staffDirectory", [])
            target = next((s for s in directory if s.get("id") == staff_rec_id), None)
            if not target:
                error_holder["status"] = 404
                error_holder["error"] = "Rekod kakitangan tidak dijumpai."
                return
            temp_pw = generate_temp_password()
            target["pinHash"] = hash_pin(temp_pw)
            target["mustChangePassword"] = True
            target["updatedAt"] = datetime.now(timezone.utc).isoformat()
            result_holder["staff"] = sanitize_staff_record(target)
            result_holder["tempPassword"] = temp_pw

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(error_holder["status"], {"error": error_holder["error"]})
            return
        self._send_json(200, result_holder)

    def _handle_admin_update_staff(self, staff_rec_id: str) -> None:
        body = self._read_json()
        if body is None:
            return

        error_holder: dict[str, Any] = {}
        updated_holder: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            directory = data.setdefault("staffDirectory", [])
            target = next((s for s in directory if s.get("id") == staff_rec_id), None)
            if not target:
                error_holder["status"] = 404
                error_holder["error"] = "Rekod kakitangan tidak dijumpai."
                return

            if "staffId" in body:
                new_sid = str(body.get("staffId", "")).strip().upper()
                if len(new_sid) < 2 or not re.match(r"^[A-Z0-9._/-]+$", new_sid):
                    error_holder["status"] = 400
                    error_holder["error"] = "ID Kakitangan tidak sah."
                    return
                if any(
                    s.get("id") != staff_rec_id and str(s.get("staffId", "")).strip().upper() == new_sid
                    for s in directory
                ):
                    error_holder["status"] = 409
                    error_holder["error"] = f"ID Kakitangan {new_sid} sudah digunakan oleh kakitangan lain."
                    return
                target["staffId"] = new_sid

            if "name" in body:
                new_name = str(body.get("name", "")).strip()
                if len(new_name) < 2:
                    error_holder["status"] = 400
                    error_holder["error"] = "Nama penuh kakitangan diperlukan."
                    return
                target["name"] = new_name

            if "email" in body:
                new_email = str(body.get("email", "")).strip()
                if new_email and not is_valid_email(new_email):
                    error_holder["status"] = 400
                    error_holder["error"] = "Format e-mel kakitangan tidak sah."
                    return
                target["email"] = new_email

            if "dept" in body:
                target["dept"] = str(body.get("dept", "")).strip() or "Seksyen Penawanan Data"

            if "active" in body:
                target["active"] = bool(body.get("active"))

            if body.get("clearPin"):
                target["pinHash"] = ""
            elif "pin" in body and str(body.get("pin", "")).strip():
                new_pin = str(body.get("pin", "")).strip()
                if len(new_pin) < 4:
                    error_holder["status"] = 400
                    error_holder["error"] = "PIN / Kata Laluan mestilah sekurang-kurangnya 4 aksara."
                    return
                target["pinHash"] = hash_pin(new_pin)

            target["updatedAt"] = datetime.now(timezone.utc).isoformat()
            updated_holder["staff"] = sanitize_staff_record(target)

        STORAGE.mutate_data(mutate)
        if "error" in error_holder:
            self._send_json(error_holder["status"], {"error": error_holder["error"]})
            return
        self._send_json(200, {"staff": updated_holder["staff"]})

    def _handle_admin_delete_staff(self, staff_rec_id: str) -> None:
        outcome: dict[str, Any] = {}

        def mutate(data: dict[str, Any]) -> None:
            directory = data.setdefault("staffDirectory", [])
            before = len(directory)
            data["staffDirectory"] = [s for s in directory if s.get("id") != staff_rec_id]
            if len(data["staffDirectory"]) == before:
                outcome["status"] = 404
                outcome["error"] = "Rekod kakitangan tidak dijumpai."
                return
            outcome["ok"] = True

        STORAGE.mutate_data(mutate)
        if "error" in outcome:
            self._send_json(outcome["status"], {"error": outcome["error"]})
            return
        self._send_json(200, {"ok": True})


def run_server() -> None:
    status = STORAGE.status_info()
    server = ThreadingHTTPServer((HOST, PORT), PortalRequestHandler)
    print(f"Portal WadahUkur Seksyen Penawanan Data berjalan di http://{HOST}:{PORT}")
    print(f"Mod storan aktif: {status['label']} ({status['mode']})")
    if status.get("note"):
        print(f"Nota storan: {status['note']}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPelayan dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
