"""
Penjana Kursus Pembacaan & Kuiz Automatik daripada Nota Mentah (.txt, .md, .docx, atau teks).
Memecahkan nota kepada modul pembacaan berstruktur dan membina soalan kuiz aneka pilihan
berdasarkan isi kandungan sebenar nota yang dimuat naik.
"""

from __future__ import annotations

import html
import io
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any


STOPWORDS = {
    "yang", "dan", "atau", "untuk", "dengan", "pada", "dalam", "dari", "daripada",
    "kepada", "oleh", "adalah", "ialah", "akan", "telah", "boleh", "perlu", "harus",
    "mesti", "tidak", "bukan", "juga", "serta", "seperti", "bagi", "sebagai", "kerana",
    "jika", "apabila", "semua", "setiap", "lebih", "kurang", "sangat", "amat", "itu",
    "ini", "tersebut", "mereka", "kita", "kami", "anda", "saya", "dia", "nya", "di", "ke",
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were", "have",
    "has", "had", "will", "can", "should", "must", "not", "but", "into", "over", "under",
}


def _clean_extracted_text(text: str) -> str:
    """Bersihkan aksara kawalan tersembunyi dan jarak pelik daripada hasil ekstrak dokumen."""
    # Buang aksara kawalan ASCII (kecuali tab/newline)
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text or "")
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def _is_garbled_pdf_text(text: str) -> bool:
    """Kesan teks PDF rosak akibat pengekodan fon lama (ToUnicode CMap korup, cth: '+ela☐asan ala\" a☐as')."""
    if not text or len(text) < 40:
        return False
    sample = text[:4000]
    total_chars = max(1, len(sample))
    # 1. Aksara gantian / simbol kotak / Private Use Area (U+E000-U+F8FF) / aksara kawalan
    weird_glyphs = len(re.findall(r"[\ufffd\u25a0-\u25ff\u2260-\u22ff\ue000-\uf8ff\x00-\x08\x0b\x0c\x0e-\x1f]", sample))
    if weird_glyphs / total_chars > 0.015:
        return True
    # 2. Simbol pelik di tengah-tengah perkataan huruf (cth: sepe≡"i, ala", mem-okus, Pe$arasan, !agi)
    corrupt_words = len(re.findall(r"[A-Za-z][\"!$%*+<=>?\\^_`~≡\ufffd][A-Za-z]", sample))
    words = max(1, len(sample.split()))
    if corrupt_words >= 4 and (corrupt_words / words) > 0.04:
        return True
    return False


def _extract_pdf_with_fitz(content_bytes: bytes) -> str:
    try:
        import pymupdf as fitz  # type: ignore
    except ImportError:
        import fitz  # type: ignore

    pages: list[str] = []
    with fitz.open(stream=content_bytes, filetype="pdf") as doc:
        for page in doc:
            text = (page.get_text("text") or "").strip()
            if text:
                pages.append(text)
    return "\n\n".join(pages).strip()


def _extract_pdf_with_pypdf(content_bytes: bytes) -> str:
    from pypdf import PdfReader  # type: ignore

    reader = PdfReader(io.BytesIO(content_bytes))
    pages: list[str] = []
    for page in reader.pages:
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(text)
    return "\n\n".join(pages).strip()


def extract_text_from_file(filename: str, content_bytes: bytes) -> str:
    """Ekstrak teks bersih daripada fail .pdf, .docx, .txt, atau .md."""
    ext = Path(filename or "").suffix.lower()
    if ext == ".pdf":
        candidates: list[str] = []
        # Cuba PyMuPDF (fitz) dahulu kerana lebih tepat mengendalikan fon PDF lama
        try:
            fitz_text = _extract_pdf_with_fitz(content_bytes)
            if fitz_text:
                candidates.append(fitz_text)
        except ImportError:
            pass
        except Exception:
            pass

        # Jika tiada atau bercelaru, cuba pypdf sebagai sandaran
        if not candidates or _is_garbled_pdf_text(candidates[0]):
            try:
                pypdf_text = _extract_pdf_with_pypdf(content_bytes)
                if pypdf_text:
                    candidates.append(pypdf_text)
            except ImportError:
                if not candidates:
                    raise RuntimeError("Pakej pymupdf atau pypdf diperlukan untuk membaca fail .pdf.")
            except Exception:
                pass

        if not candidates:
            raise ValueError(
                "Fail PDF ini tidak mengandungi teks yang boleh diekstrak (mungkin PDF imbasan/gambar). "
                "Sila gunakan PDF berasaskan teks, tukar kepada .docx, atau tampal nota secara manual."
            )

        # Pilih hasil pertama yang bersih (tidak bercelaru)
        for raw_cand in candidates:
            if not _is_garbled_pdf_text(raw_cand):
                cleaned = _clean_extracted_text(raw_cand)
                if len(cleaned) >= 20:
                    return cleaned

        # Semua pengekstrak mendapat teks bercelaru -> fon CMap PDF lama rosak
        raise ValueError(
            "Fail PDF ini menggunakan pengekodan fon lama yang rosak/bercelaru apabila diekstrak "
            "(aksara menjadi simbol pelik). Sila tukar PDF ini kepada fail Word (.docx) terlebih dahulu "
            "atau salin teks bersih dan tampal ke ruangan nota."
        )

    if ext == ".docx":
        try:
            from docx import Document  # type: ignore
        except ImportError as exc:
            raise RuntimeError("Pakej python-docx diperlukan untuk membaca fail .docx.") from exc
        doc = Document(io.BytesIO(content_bytes))
        lines: list[str] = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            style_name = (para.style.name or "").lower() if para.style else ""
            if "heading" in style_name or "title" in style_name:
                lines.append(f"## {text}")
            else:
                lines.append(text)
        for table in doc.tables:
            for row in table.rows:
                cells = [c.text.strip() for c in row.cells if c.text.strip()]
                if cells:
                    lines.append(" — ".join(cells))
        return "\n\n".join(lines)

    # .txt, .md, atau teks biasa
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return content_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content_bytes.decode("utf-8", errors="replace")


def _is_heading_line(line: str) -> tuple[bool, str]:
    stripped = line.strip()
    if not stripped:
        return False, ""

    # Markdown heading (# Tajuk)
    md_match = re.match(r"^#{1,4}\s+(.+)$", stripped)
    if md_match:
        return True, md_match.group(1).strip(" :-")

    # Bab / Modul / Topik / Bahagian / Unit
    bm_match = re.match(
        r"^(?:bab|modul|topik|bahagian|unit|seksyen|chapter|module|topic|section)\s*\d*[\s:.-]*(.+)$",
        stripped,
        flags=re.IGNORECASE,
    )
    if bm_match and len(stripped) <= 110:
        return True, stripped.strip(" :-")

    # Nombor tajuk pendek: "1. Pengenalan Keselamatan" (bukan ayat panjang)
    num_match = re.match(r"^\d{1,2}[\.\)]\s+([A-Za-z0-9].{2,80})$", stripped)
    if num_match and not stripped.endswith((".", "?", "!")) and len(stripped.split()) <= 12:
        return True, num_match.group(1).strip(" :-")

    # HURUF BESAR SEMUA pendek
    if stripped.isupper() and 4 <= len(stripped) <= 75 and len(stripped.split()) <= 10:
        return True, stripped.title()

    return False, ""


def _split_sentences(text: str) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    parts = re.split(r"(?<=[.!?])\s+|\n+", clean)
    result = []
    for p in parts:
        s = p.strip(" -•*\t")
        if len(s) >= 24:
            result.append(s)
    return result


def _extract_key_points(body_text: str) -> list[str]:
    points: list[str] = []
    for raw in body_text.splitlines():
        line = raw.strip()
        if re.match(r"^[-•*]\s+.+", line):
            item = re.sub(r"^[-•*]\s+", "", line).strip()
            if len(item) >= 12:
                points.append(item)
    if points:
        return points[:4]

    sentences = _split_sentences(body_text)
    return sentences[:3]


def parse_notes_into_modules(raw_text: str, fallback_title: str = "Kursus Pembacaan Dalaman") -> tuple[str, list[dict[str, Any]]]:
    """Pecahkan nota mentah kepada senarai modul pembacaan yang teratur."""
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        raise ValueError("Kandungan nota tidak boleh kosong.")

    lines = normalized.split("\n")
    inferred_title = fallback_title
    sections: list[dict[str, Any]] = []
    current_title: str | None = None
    current_lines: list[str] = []

    for idx, line in enumerate(lines):
        is_head, head_text = _is_heading_line(line)
        if is_head:
            if idx == 0 and fallback_title == "Kursus Pembacaan Dalaman" and len(head_text) >= 4:
                inferred_title = head_text
                continue
            if current_title is not None or any(l.strip() for l in current_lines):
                body = "\n".join(current_lines).strip()
                if body:
                    sections.append(
                        {
                            "title": current_title or f"Modul {len(sections) + 1}: Pengenalan",
                            "content": body,
                        }
                    )
            current_title = head_text
            current_lines = []
        else:
            current_lines.append(line)

    tail_body = "\n".join(current_lines).strip()
    if tail_body:
        sections.append(
            {
                "title": current_title or (f"Modul {len(sections) + 1}" if sections else "Modul 1: Ringkasan Nota"),
                "content": tail_body,
            }
        )

    # Jika nota tiada tajuk dan cuma 1 blok panjang, pecahkan mengikut perenggan supaya ada progress track
    if len(sections) == 1:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", sections[0]["content"]) if p.strip()]
        if len(paragraphs) >= 3:
            chunk_size = max(1, math.ceil(len(paragraphs) / min(4, len(paragraphs))))
            new_sections = []
            for i in range(0, len(paragraphs), chunk_size):
                chunk = "\n\n".join(paragraphs[i : i + chunk_size])
                first_line = paragraphs[i].split(".")[0][:64].strip()
                mod_num = len(new_sections) + 1
                new_sections.append(
                    {
                        "title": f"Modul {mod_num}: {first_line}" if len(first_line) >= 8 else f"Modul {mod_num}",
                        "content": chunk,
                    }
                )
            sections = new_sections

    # Hadkan maksimum 10 modul agar pengalaman bacaan kemas
    modules: list[dict[str, Any]] = []
    for idx, sec in enumerate(sections[:10], start=1):
        word_count = len(sec["content"].split())
        est_minutes = max(2, math.ceil(word_count / 140))
        modules.append(
            {
                "id": f"mod-{idx}-{uuid.uuid4().hex[:5]}",
                "order": idx,
                "title": sec["title"],
                "content": sec["content"],
                "keyPoints": _extract_key_points(sec["content"]),
                "estMinutes": est_minutes,
            }
        )

    return inferred_title, modules


def _extract_candidate_terms(text: str) -> list[str]:
    words = re.findall(r"[A-Za-z0-9\-]{5,}", text)
    seen: set[str] = set()
    candidates: list[str] = []
    for w in words:
        low = w.lower()
        if low in STOPWORDS or low.isdigit() or low in seen:
            continue
        seen.add(low)
        candidates.append(w)
    return candidates


def _shorten(text: str, max_len: int = 135) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rsplit(" ", 1)[0] + "…"


def generate_quiz_from_modules(modules: list[dict[str, Any]], desired_count: int = 10) -> list[dict[str, Any]]:
    """
    Hasilkan bank soalan kuiz aneka pilihan (4 pilihan) berdasarkan fakta, istilah, dan bahagian
    dalam modul nota.
    """
    desired_count = max(3, min(20, int(desired_count or 10)))
    questions: list[dict[str, Any]] = []

    all_terms: list[str] = []
    all_sentences: list[tuple[str, str]] = []  # (module_title, sentence)
    all_definitions: list[tuple[str, str, str]] = []  # (module_title, term, definition)

    for mod in modules:
        all_terms.extend(_extract_candidate_terms(mod["content"]))
        for line in mod["content"].splitlines():
            clean_line = line.strip(" -•*\t")
            # Corak definisi: "Istilah: penerangan..." atau "Istilah - penerangan..."
            def_match = re.match(r"^([A-Za-z0-9 ()/&-]{3,45})\s*[:–—-]\s*(.{20,220})$", clean_line)
            if def_match:
                term, desc = def_match.group(1).strip(), def_match.group(2).strip()
                if len(term.split()) <= 6:
                    all_definitions.append((mod["title"], term, desc))
        for sent in _split_sentences(mod["content"]):
            all_sentences.append((mod["title"], sent))

    unique_terms = list(dict.fromkeys(all_terms))
    fallback_terms = ["Prosedur Operasi", "Pematuhan Dalaman", "Laporan Berkala", "Semakan Penyelia", "Kawalan Kualiti", "Garis Panduan"]

    # 1. Soalan berasaskan definisi / poin "Istilah: Penerangan"
    for mod_title, term, desc in all_definitions:
        if len(questions) >= desired_count:
            break
        distractors = [d[2] for d in all_definitions if d[1].lower() != term.lower()]
        for _, sent in all_sentences:
            if len(distractors) >= 3:
                break
            if term.lower() not in sent.lower() and sent not in distractors:
                distractors.append(sent)
        while len(distractors) < 3:
            distractors.append(
                [
                    "Langkah ini tidak berkaitan dengan polisi atau skop latihan dalaman.",
                    "Perkara ini hanya terpakai kepada pihak luar tanpa kelulusan jabatan.",
                    "Tindakan ini tidak perlu direkodkan dalam sebarang dokumen rasmi.",
                ][len(distractors)]
            )
        options = [_shorten(desc)] + [_shorten(d) for d in distractors[:3]]
        questions.append(
            {
                "id": f"q-{uuid.uuid4().hex[:6]}",
                "moduleTitle": mod_title,
                "prompt": f"Berdasarkan modul \"{mod_title}\", pernyataan manakah yang paling tepat menerangkan \"{term}\"?",
                "options": options,
                "correctIndex": 0,
                "explanation": f"Dalam nota \"{mod_title}\", {term} diterangkan sebagai: {_shorten(desc, 180)}",
            }
        )

    # 2. Soalan isi tempat kosong (istilah penting daripada ayat nota)
    used_sentences: set[str] = set()
    for mod_title, sent in all_sentences:
        if len(questions) >= desired_count:
            break
        if sent in used_sentences or len(sent) < 35 or len(sent) > 220:
            continue
        terms_in_sent = _extract_candidate_terms(sent)
        if not terms_in_sent:
            continue
        # Pilih istilah yang agak panjang dan bermakna
        target_term = max(terms_in_sent, key=len)
        blanked = re.sub(rf"\b{re.escape(target_term)}\b", "________", sent, count=1)
        if blanked == sent:
            continue

        distractors = [t for t in unique_terms if t.lower() != target_term.lower() and len(t) >= 5][:10]
        picked_distractors: list[str] = []
        for d in distractors:
            if d.lower() not in sent.lower():
                picked_distractors.append(d)
            if len(picked_distractors) == 3:
                break
        for fb in fallback_terms:
            if len(picked_distractors) == 3:
                break
            if fb.lower() != target_term.lower() and fb not in picked_distractors:
                picked_distractors.append(fb)

        used_sentences.add(sent)
        questions.append(
            {
                "id": f"q-{uuid.uuid4().hex[:6]}",
                "moduleTitle": mod_title,
                "prompt": f"Lengkapkan pernyataan daripada nota \"{mod_title}\" berikut:\n\"{_shorten(blanked, 190)}\"",
                "options": [target_term] + picked_distractors[:3],
                "correctIndex": 0,
                "explanation": f"Istilah yang tepat mengikut nota ialah \"{target_term}\".",
            }
        )

    # 3. Soalan padanan modul / fakta utama jika masih belum cukup bilangan soalan
    if len(modules) >= 2:
        for mod in modules:
            if len(questions) >= desired_count:
                break
            key_pts = mod.get("keyPoints") or _split_sentences(mod["content"])
            if not key_pts:
                continue
            correct_pt = _shorten(key_pts[0])
            other_pts: list[str] = []
            for other in modules:
                if other["id"] == mod["id"]:
                    continue
                opts = other.get("keyPoints") or _split_sentences(other["content"])
                if opts:
                    other_pts.append(_shorten(opts[0]))
            while len(other_pts) < 3:
                other_pts.append(
                    [
                        "Kandungan ini tidak termasuk dalam modul latihan yang ditetapkan.",
                        "Pernyataan ini merujuk kepada prosedur tidak rasmi di luar organisasi.",
                        "Tiada sebarang tindakan susulan diperlukan selepas membaca modul ini.",
                    ][len(other_pts)]
                )
            questions.append(
                {
                    "id": f"q-{uuid.uuid4().hex[:6]}",
                    "moduleTitle": mod["title"],
                    "prompt": f"Antara berikut, manakah isi penting yang dibincangkan dalam \"{mod['title']}\"?",
                    "options": [correct_pt] + other_pts[:3],
                    "correctIndex": 0,
                    "explanation": f"Isi tersebut terkandung secara langsung dalam modul \"{mod['title']}\".",
                }
            )

    # 4. Pastikan sentiasa ada sekurang-kurangnya 3 soalan walaupun nota sangat ringkas
    while len(questions) < min(3, desired_count):
        mod = modules[len(questions) % len(modules)]
        questions.append(
            {
                "id": f"q-{uuid.uuid4().hex[:6]}",
                "moduleTitle": mod["title"],
                "prompt": f"Apakah tindakan yang disarankan selepas melengkapkan pembacaan modul \"{mod['title']}\"?",
                "options": [
                    "Mengaplikasikan panduan daripada nota dalam tugasan harian dan mematuhi polisi organisasi.",
                    "Mengabaikan garis panduan kerana latihan ini sekadar pilihan.",
                    "Menyimpan nota tanpa berkongsi sebarang amalan baik bersama pasukan.",
                    "Menunggu arahan luar sebelum mematuhi prosedur dalaman.",
                ],
                "correctIndex": 0,
                "explanation": "Matlamat utama kursus dalaman ialah memastikan kakitangan memahami dan mengamalkan prosedur yang ditetapkan.",
            }
        )

    return questions[:desired_count]


def build_course_from_notes(
    raw_text: str,
    title: str = "",
    code: str = "",
    category: str = "Teknikal & Digital",
    trainer: str = "Unit Pembangunan Bakat",
    pass_score: int = 70,
    question_count: int = 5,
    bank_count: int | None = None,
) -> dict[str, Any]:
    """Bina objek kursus lengkap (termasuk modul pembacaan & bank kuiz) daripada nota mentah."""
    inferred_title, modules = parse_notes_into_modules(
        raw_text, fallback_title=title.strip() or "Kursus Pembacaan Dalaman"
    )
    final_title = title.strip() or inferred_title
    pick_count = max(3, min(12, int(question_count or 5)))
    target_bank_size = max(pick_count, min(20, int(bank_count or max(pick_count * 2, 10))))
    quiz = generate_quiz_from_modules(modules, desired_count=target_bank_size)
    effective_pick = min(pick_count, len(quiz))

    total_minutes = sum(m["estMinutes"] for m in modules)
    duration_hours = max(1, math.ceil(total_minutes / 60))

    first_summary = ""
    if modules:
        sents = _split_sentences(modules[0]["content"])
        first_summary = _shorten(sents[0], 170) if sents else _shorten(modules[0]["content"], 170)

    objectives = [f"Memahami dan menguasai topik: {m['title']}" for m in modules[:4]]

    return {
        "id": f"kdp-{uuid.uuid4().hex[:6]}",
        "code": (code.strip().upper() or f"KDP-{uuid.uuid4().hex[:3].upper()}"),
        "title": final_title,
        "category": category or "Teknikal & Digital",
        "format": "Dalam Talian",
        "date": "Pembelajaran Kendiri",
        "time": f"Anggaran {total_minutes} minit bacaan + Kuiz",
        "durationHours": duration_hours,
        "location": "Portal WadahUkur Seksyen Penawanan Data (Modul Pembacaan & Kuiz)",
        "trainer": trainer.strip() or "Unit Pembangunan Bakat",
        "prerequisite": "Terbuka kepada semua kakitangan",
        "seatsTotal": 200,
        "seatsTaken": 0,
        "summary": first_summary or "Kursus pembacaan kendiri yang dijana secara automatik daripada nota dalaman.",
        "objectives": objectives,
        "materials": [],
        "passScore": max(50, min(100, int(pass_score or 70))),
        "quizPickCount": effective_pick,
        "modules": modules,
        "quiz": quiz,
        "generatedFromNotes": True,
        "generationMode": "local",
    }


# ==============================================================================
# VPS SG AI Gateway Integration (Qwen3 27B) + Grafik SVG & Imej Rujukan
# ==============================================================================
ALLOWED_AI_MODELS = ("qwen3.6-27b", "qwen3.8-27b")


def ai_gateway_status() -> dict[str, Any]:
    url = os.environ.get("AI_GATEWAY_URL", "").strip()
    token = os.environ.get("AI_GATEWAY_TOKEN", "").strip()
    default_model = os.environ.get("AI_GATEWAY_MODEL", "qwen3.6-27b").strip() or "qwen3.6-27b"
    if default_model not in ALLOWED_AI_MODELS:
        default_model = "qwen3.6-27b"
    return {
        "enabled": bool(url and token),
        "defaultModel": default_model,
        "models": list(ALLOWED_AI_MODELS),
    }


def _strip_thinking_blocks(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.IGNORECASE | re.DOTALL).strip()


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    cleaned = _strip_thinking_blocks(raw_text)
    # Buang pagar markdown ```json ... ``` jika ada
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        cleaned = fenced.group(1).strip()
    else:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("Respons AI bukan objek JSON.")
    return parsed


def call_ai_gateway(prompt: str, system: str = "", model: str = "", timeout: int = 120) -> str:
    """Panggil AI Gateway peribadi di VPS Singapore (qwen3.6-27b / qwen3.8-27b)."""
    url = os.environ.get("AI_GATEWAY_URL", "").strip()
    token = os.environ.get("AI_GATEWAY_TOKEN", "").strip()
    if not url or not token:
        raise RuntimeError("AI_GATEWAY_URL atau AI_GATEWAY_TOKEN belum dikonfigurasi.")

    chosen_model = (model or os.environ.get("AI_GATEWAY_MODEL", "qwen3.6-27b")).strip()
    if chosen_model not in ALLOWED_AI_MODELS:
        chosen_model = "qwen3.6-27b"

    payload: dict[str, Any] = {
        "prompt": prompt,
        "model": chosen_model,
    }
    if system.strip():
        payload["system"] = system.strip()

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-AI-Token": token,
            "User-Agent": "WadahUkurSPD-Portal/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw_bytes = resp.read()
        raw_str = raw_bytes.decode("utf-8", errors="replace").strip()

    try:
        data = json.loads(raw_str)
    except json.JSONDecodeError:
        return _strip_thinking_blocks(raw_str)

    if isinstance(data, dict):
        for key in ("response", "answer", "text", "content", "output", "result"):
            val = data.get(key)
            if isinstance(val, str) and val.strip():
                return _strip_thinking_blocks(val)
        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            msg = choices[0].get("message") or {}
            if isinstance(msg.get("content"), str):
                return _strip_thinking_blocks(msg["content"])
    return _strip_thinking_blocks(raw_str)


def sanitize_svg(svg_raw: str) -> str:
    """Sanitasi SVG supaya bebas daripada skrip/XSS sebelum dipaparkan dalam Bilik Bacaan."""
    if not svg_raw or "<svg" not in svg_raw.lower():
        return ""
    match = re.search(r"<svg\b.*?</svg>", svg_raw, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return ""
    svg = match.group(0)
    # Buang tag berbahaya
    for tag in ("script", "foreignObject", "iframe", "object", "embed", "audio", "video"):
        svg = re.sub(rf"<{tag}\b.*?</{tag}>", "", svg, flags=re.IGNORECASE | re.DOTALL)
        svg = re.sub(rf"<{tag}\b[^>]*/>", "", svg, flags=re.IGNORECASE)
    # Buang event handlers on* dan pautan javascript: / luar
    svg = re.sub(r"\son[a-z]+\s*=\s*(['\"]).*?\1", "", svg, flags=re.IGNORECASE | re.DOTALL)
    svg = re.sub(r"(?:xlink:)?href\s*=\s*(['\"])\s*(?:javascript:|https?:|data:text/html).*?\1", "", svg, flags=re.IGNORECASE)
    if "viewBox" not in svg:
        svg = re.sub(r"<svg\b", '<svg viewBox="0 0 760 250"', svg, count=1, flags=re.IGNORECASE)
    return svg


def _wrap_svg_lines(text: str, max_chars: int = 20, max_lines: int = 3) -> list[str]:
    words = (text or "").split()
    if not words:
        return [""]
    lines: list[str] = []
    curr = ""
    for w in words:
        candidate = f"{curr} {w}".strip()
        if len(candidate) <= max_chars or not curr:
            curr = candidate
        else:
            lines.append(curr)
            curr = w
            if len(lines) >= max_lines - 1:
                break
    if curr and len(lines) < max_lines:
        lines.append(curr)
    if len(lines) == max_lines and len(" ".join(words)) > sum(len(l) for l in lines) + 4:
        lines[-1] = lines[-1][: max(4, max_chars - 1)].rstrip() + "…"
    return lines


def build_module_infographic_svg(
    title: str,
    steps: list[dict[str, str]],
    diagram_type: str = "flow",
) -> str:
    """Hasilkan grafik infografik SVG yang kemas, responsif dan bertema WadahUkur."""
    clean_steps = [s for s in steps if (s.get("label") or "").strip()][:4]
    if not clean_steps:
        clean_steps = [{"label": _shorten(title, 34), "detail": "Konsep teras modul"}]

    n = len(clean_steps)
    width = 760
    height = 248
    pad_x = 26
    gap = 18 if diagram_type == "flow" else 14
    box_w = int((width - pad_x * 2 - gap * (n - 1)) / n)
    box_y = 66
    box_h = 152

    accents = ["#1d4ed8", "#0d9488", "#0284c7", "#1e3a8a"]
    header_title = html.escape(_shorten(title, 62))
    badge_text = {
        "flow": "ALIRAN KERJA MODUL",
        "pillars": "KOMPONEN UTAMA",
        "checklist": "SENARAI SEMAK KUNCI",
    }.get(diagram_type, "RINGKASAN VISUAL")

    parts = [
        f'<svg class="module-svg-graphic" viewBox="0 0 {width} {height}" role="img" aria-label="{header_title}" xmlns="http://www.w3.org/2000/svg">',
        "<defs>",
        '<linearGradient id="wuBg" x1="0%" y1="0%" x2="100%" y2="100%">',
        '<stop offset="0%" stop-color="#f8fafc"/>',
        '<stop offset="100%" stop-color="#eff6ff"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#wuBg)" stroke="#cbd5e1" stroke-width="1.5"/>',
        f'<rect x="{pad_x}" y="18" width="154" height="22" rx="11" fill="#dbeafe"/>',
        f'<text x="{pad_x + 77}" y="33" text-anchor="middle" font-family="Plus Jakarta Sans, Segoe UI, sans-serif" font-size="10" font-weight="700" fill="#1d4ed8" letter-spacing="0.6">{badge_text}</text>',
        f'<text x="{pad_x + 166}" y="34" font-family="Space Grotesk, Segoe UI, sans-serif" font-size="14" font-weight="700" fill="#0f172a">{header_title}</text>',
    ]

    for idx, step in enumerate(clean_steps):
        x = pad_x + idx * (box_w + gap)
        accent = accents[idx % len(accents)]
        label_lines = _wrap_svg_lines(step.get("label", ""), max_chars=max(13, box_w // 9), max_lines=2)
        detail_lines = _wrap_svg_lines(step.get("detail", ""), max_chars=max(16, box_w // 7), max_lines=3)

        parts.append(
            f'<rect x="{x}" y="{box_y}" width="{box_w}" height="{box_h}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>'
        )
        parts.append(f'<rect x="{x}" y="{box_y}" width="{box_w}" height="6" rx="3" fill="{accent}"/>')
        parts.append(f'<circle cx="{x + 22}" cy="{box_y + 28}" r="12" fill="{accent}"/>')
        parts.append(
            f'<text x="{x + 22}" y="{box_y + 32}" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="11" font-weight="700" fill="#ffffff">0{idx + 1}</text>'
        )

        ty = box_y + 60
        for line in label_lines:
            parts.append(
                f'<text x="{x + 14}" y="{ty}" font-family="Space Grotesk, Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#0f172a">{html.escape(line)}</text>'
            )
            ty += 16

        dy = ty + 6
        for line in detail_lines:
            parts.append(
                f'<text x="{x + 14}" y="{dy}" font-family="Plus Jakarta Sans, Segoe UI, sans-serif" font-size="11" fill="#475569">{html.escape(line)}</text>'
            )
            dy += 15

        if diagram_type == "flow" and idx < n - 1:
            ax1 = x + box_w + 3
            ax2 = x + box_w + gap - 3
            ay = box_y + box_h // 2
            parts.append(
                f'<line x1="{ax1}" y1="{ay}" x2="{ax2 - 4}" y2="{ay}" stroke="#1d4ed8" stroke-width="2"/>'
            )
            parts.append(
                f'<polygon points="{ax2},{ay} {ax2 - 6},{ay - 4} {ax2 - 6},{ay + 4}" fill="#1d4ed8"/>'
            )

    parts.append("</svg>")
    return "".join(parts)


def fetch_wikimedia_image(query: str, timeout: int = 6) -> dict[str, str] | None:
    """Cari imej rujukan berlesen terbuka daripada Wikimedia Commons (pilihan)."""
    clean_q = re.sub(r"[^A-Za-z0-9\s-]", " ", query or "").strip()
    if len(clean_q) < 3:
        return None
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrlimit": "4",
            "gsrsearch": f"{clean_q} filetype:bitmap",
            "prop": "imageinfo",
            "iiprop": "url|mime",
            "iiurlwidth": "900",
            "format": "json",
        }
    )
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "WadahUkurSPD-Portal/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return None

    pages = (data.get("query") or {}).get("pages") or {}
    for page in pages.values():
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = str(info.get("mime", "")).lower()
        thumb = str(info.get("thumburl") or info.get("url") or "")
        if not thumb.startswith("https://upload.wikimedia.org/"):
            continue
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        clean_title = str(page.get("title", "")).replace("File:", "").rsplit(".", 1)[0]
        return {
            "url": thumb,
            "caption": _shorten(clean_title, 90),
            "credit": "Wikimedia Commons",
            "sourceUrl": str(info.get("descriptionurl") or thumb),
        }
    return None


def build_course_with_ai(
    raw_text: str,
    title: str = "",
    code: str = "",
    category: str = "Latihan",
    trainer: str = "Unit Pembangunan Bakat",
    pass_score: int = 70,
    question_count: int = 5,
    bank_count: int | None = None,
    ai_model: str = "qwen3.6-27b",
    include_graphics: bool = True,
    include_web_images: bool = True,
) -> dict[str, Any]:
    """Jana kursus lengkap menggunakan AI Gateway VPS SG (Qwen3 27B) + grafik visual & fallback automatik."""
    pick_count = max(3, min(12, int(question_count or 5)))
    target_bank_size = max(pick_count, min(16, int(bank_count or max(pick_count * 2, 10))))

    status = ai_gateway_status()
    if not status["enabled"]:
        course = build_course_from_notes(
            raw_text=raw_text,
            title=title,
            code=code,
            category=category,
            trainer=trainer,
            pass_score=pass_score,
            question_count=question_count,
            bank_count=bank_count,
        )
        if include_graphics:
            for mod in course["modules"]:
                steps = [{"label": _shorten(pt, 32), "detail": ""} for pt in mod.get("keyPoints", [])[:4]]
                mod["graphicSvg"] = build_module_infographic_svg(mod["title"], steps, "flow")
                mod["graphicCaption"] = f"Rajah ringkasan visual: {mod['title']}"
        return course

    excerpt = re.sub(r"\s+\n", "\n", raw_text.strip())[:16000]
    system_prompt = (
        "Anda ialah Pakar Reka Bentuk Pengajaran (Instructional Designer) untuk portal latihan rasmi "
        "WadahUkur Seksyen Penawanan Data (BPT Sabah). "
        "Tulis dalam Bahasa Melayu yang profesional, jelas, dan tepat berdasarkan dokumen sumber sahaja. "
        "WAJIB pulangkan SATU objek JSON sah sahaja tanpa sebarang teks lain di luar JSON."
    )

    user_prompt = f"""Bina satu kursus latihan dalaman interaktif berdasarkan dokumen nota di bawah.

Keperluan struktur JSON (WAJIB ikut kunci tepat ini):
{{
  "title": "Tajuk kursus yang ringkas dan profesional",
  "summary": "Ringkasan kursus 2 ayat",
  "objectives": ["Objektif 1", "Objektif 2", "Objektif 3"],
  "modules": [
    {{
      "title": "Tajuk Modul",
      "content": "Kandungan bacaan 2 hingga 3 perenggan yang jelas, teratur, dan padat dengan fakta daripada dokumen (dipisahkan dengan \\n\\n).",
      "keyPoints": ["Poin penting 1", "Poin penting 2", "Poin penting 3"],
      "diagramType": "flow",
      "diagramSteps": [
        {{"label": "Tajuk Langkah 1 (3-5 patah)", "detail": "Huraian ringkas (5-10 patah)"}},
        {{"label": "Tajuk Langkah 2", "detail": "Huraian ringkas"}},
        {{"label": "Tajuk Langkah 3", "detail": "Huraian ringkas"}}
      ],
      "graphicCaption": "Keterangan ringkas bagi rajah visual modul ini",
      "imageQuery": "2-4 English keywords for relevant Wikimedia Commons photo (e.g. 'topographic map surveying' or 'drone lidar mapping')"
    }}
  ],
  "quiz": [
    {{
      "moduleTitle": "Tajuk Modul berkaitan",
      "prompt": "Soalan aneka pilihan yang menguji pemahaman sebenar berdasarkan dokumen",
      "options": ["Pilihan A", "Pilihan B", "Pilihan C", "Pilihan D"],
      "correctIndex": 0,
      "explanation": "Penjelasan ringkas mengapa jawapan itu betul berdasarkan nota."
    }}
  ]
}}

Peraturan:
- Hasilkan 3 hingga 5 modul bacaan yang meliputi seluruh isi penting dokumen.
- `diagramType` mestilah salah satu daripada: "flow", "pillars", atau "checklist".
- Hasilkan tepat {target_bank_size} soalan kuiz berkualiti (4 pilihan jawapan setiap soalan, `correctIndex` antara 0 hingga 3).
- Jangan reka fakta yang bercanggah dengan dokumen.
{f'- Gunakan tajuk kursus: "{title.strip()}"' if title.strip() else ''}

DOKUMEN SUMBER:
\"\"\"
{excerpt}
\"\"\""""

    try:
        ai_raw = call_ai_gateway(prompt=user_prompt, system=system_prompt, model=ai_model, timeout=120)
        parsed = _extract_json_object(ai_raw)

        raw_modules = parsed.get("modules") or []
        raw_quiz = parsed.get("quiz") or []
        if not isinstance(raw_modules, list) or len(raw_modules) == 0:
            raise ValueError("AI tidak memulangkan modul bacaan.")

        modules: list[dict[str, Any]] = []
        for idx, rm in enumerate(raw_modules[:6], start=1):
            if not isinstance(rm, dict):
                continue
            m_title = str(rm.get("title", "")).strip() or f"Modul {idx}"
            m_content = str(rm.get("content", "")).strip()
            if len(m_content) < 30:
                continue
            key_pts = [str(p).strip() for p in (rm.get("keyPoints") or []) if str(p).strip()][:5]
            if not key_pts:
                key_pts = [_shorten(s, 130) for s in _split_sentences(m_content)[:3]]

            word_count = len(m_content.split())
            est_minutes = max(2, min(15, math.ceil(word_count / 120)))

            mod_obj: dict[str, Any] = {
                "id": f"mod-{idx}-{uuid.uuid4().hex[:4]}",
                "order": idx,
                "title": m_title,
                "content": m_content,
                "keyPoints": key_pts,
                "estMinutes": est_minutes,
            }

            if include_graphics:
                custom_svg = sanitize_svg(str(rm.get("svg", "")))
                if custom_svg:
                    mod_obj["graphicSvg"] = custom_svg
                else:
                    d_steps = [
                        {
                            "label": str(st.get("label", "")).strip(),
                            "detail": str(st.get("detail", "")).strip(),
                        }
                        for st in (rm.get("diagramSteps") or [])
                        if isinstance(st, dict) and str(st.get("label", "")).strip()
                    ]
                    if not d_steps:
                        d_steps = [{"label": _shorten(pt, 30), "detail": ""} for pt in key_pts[:4]]
                    d_type = str(rm.get("diagramType", "flow")).strip().lower()
                    if d_type not in ("flow", "pillars", "checklist"):
                        d_type = "flow"
                    mod_obj["graphicSvg"] = build_module_infographic_svg(m_title, d_steps, d_type)
                mod_obj["graphicCaption"] = (
                    str(rm.get("graphicCaption", "")).strip() or f"Infografik ringkasan: {m_title}"
                )

            if include_web_images:
                img_q = str(rm.get("imageQuery", "")).strip()
                if img_q:
                    ref_img = fetch_wikimedia_image(img_q)
                    if ref_img:
                        mod_obj["referenceImage"] = ref_img

            modules.append(mod_obj)

        if not modules:
            raise ValueError("Tiada modul bacaan yang sah daripada AI.")

        quiz: list[dict[str, Any]] = []
        for rq in raw_quiz[:20]:
            if not isinstance(rq, dict):
                continue
            q_prompt = str(rq.get("prompt") or rq.get("question") or "").strip()
            opts = [str(o).strip() for o in (rq.get("options") or []) if str(o).strip()]
            if not q_prompt or len(opts) < 4:
                continue
            try:
                c_idx = int(rq.get("correctIndex", 0))
            except (TypeError, ValueError):
                c_idx = 0
            if c_idx < 0 or c_idx >= 4:
                c_idx = 0
            quiz.append(
                {
                    "id": f"q-{uuid.uuid4().hex[:6]}",
                    "moduleTitle": str(rq.get("moduleTitle", "")).strip() or modules[0]["title"],
                    "prompt": q_prompt,
                    "options": opts[:4],
                    "correctIndex": c_idx,
                    "explanation": str(rq.get("explanation", "")).strip()
                    or "Jawapan adalah berdasarkan kandungan rasmi dokumen latihan.",
                }
            )

        if len(quiz) < 3:
            quiz.extend(generate_quiz_from_modules(modules, desired_count=max(3, target_bank_size - len(quiz))))

        effective_pick = min(pick_count, len(quiz))
        total_minutes = sum(m["estMinutes"] for m in modules)
        duration_hours = max(1, math.ceil(total_minutes / 60))
        final_title = title.strip() or str(parsed.get("title", "")).strip() or "Kursus Latihan Dalaman"
        final_summary = (
            str(parsed.get("summary", "")).strip()
            or _shorten(modules[0]["content"], 170)
        )
        final_objectives = [
            str(o).strip() for o in (parsed.get("objectives") or []) if str(o).strip()
        ][:5] or [f"Memahami dan menguasai topik: {m['title']}" for m in modules[:4]]

        return {
            "id": f"kdp-{uuid.uuid4().hex[:6]}",
            "code": (code.strip().upper() or f"SPD-{uuid.uuid4().hex[:3].upper()}"),
            "title": final_title,
            "category": category or "Latihan",
            "format": "Dalam Talian",
            "date": "Pembelajaran Kendiri",
            "time": f"Anggaran {total_minutes} minit bacaan + Kuiz",
            "durationHours": duration_hours,
            "location": "Portal WadahUkur Seksyen Penawanan Data (Modul Pembacaan & Kuiz)",
            "trainer": trainer.strip() or "Unit Pembangunan Bakat",
            "prerequisite": "Terbuka kepada semua kakitangan",
            "seatsTotal": 200,
            "seatsTaken": 0,
            "summary": final_summary,
            "objectives": final_objectives,
            "materials": [],
            "passScore": max(50, min(100, int(pass_score or 70))),
            "quizPickCount": effective_pick,
            "modules": modules,
            "quiz": quiz,
            "generatedFromNotes": True,
            "generationMode": f"ai:{ai_model or status['defaultModel']}",
        }
    except Exception as exc:
        print(f"[AI Gateway] Gagal menjana kursus dengan AI ({exc}). Menggunakan penjana tempatan.")
        course = build_course_from_notes(
            raw_text=raw_text,
            title=title,
            code=code,
            category=category,
            trainer=trainer,
            pass_score=pass_score,
            question_count=question_count,
            bank_count=bank_count,
        )
        if include_graphics:
            for mod in course["modules"]:
                steps = [{"label": _shorten(pt, 32), "detail": ""} for pt in mod.get("keyPoints", [])[:4]]
                mod["graphicSvg"] = build_module_infographic_svg(mod["title"], steps, "flow")
                mod["graphicCaption"] = f"Rajah ringkasan visual: {mod['title']}"
        course["generationMode"] = "local-fallback"
        course["fallbackReason"] = str(exc)[:180]
        return course
