"""
Penjana Kursus Pembacaan & Kuiz Automatik daripada Nota Mentah (.txt, .md, .docx, atau teks).
Memecahkan nota kepada modul pembacaan berstruktur dan membina soalan kuiz aneka pilihan
berdasarkan isi kandungan sebenar nota yang dimuat naik.
"""

from __future__ import annotations

import io
import math
import re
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


def extract_text_from_file(filename: str, content_bytes: bytes) -> str:
    """Ekstrak teks bersih daripada fail .pdf, .docx, .txt, atau .md."""
    ext = Path(filename or "").suffix.lower()
    if ext == ".pdf":
        try:
            from pypdf import PdfReader  # type: ignore
        except ImportError as exc:
            raise RuntimeError("Pakej pypdf diperlukan untuk membaca fail .pdf.") from exc
        reader = PdfReader(io.BytesIO(content_bytes))
        pages: list[str] = []
        for page in reader.pages:
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(text)
        combined = "\n\n".join(pages).strip()
        if len(combined) < 20:
            raise ValueError(
                "Fail PDF ini tidak mengandungi teks yang boleh diekstrak (mungkin PDF imbasan/gambar). "
                "Sila gunakan PDF berasaskan teks atau tampal nota secara manual."
            )
        return combined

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
    }
