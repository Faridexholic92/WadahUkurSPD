"""
Lapisan storan untuk Portal Akademi Dalaman.
Menyokong dua mod:
  1. GoogleDriveStorageBackend — Simpan portal-data.json dan semua fail nota terus ke folder Google Drive.
  2. LocalStorageBackend       — Storan tempatan (data/portal-data.json & data/uploads/) apabila Google Drive belum disambungkan.
"""

from __future__ import annotations

import io
import json
import os
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional, Tuple


DEFAULT_COURSES = [
    {
        "id": "kdp-101",
        "code": "KDP-101",
        "title": "Analisis Data Operasi Menggunakan Excel & Power Query",
        "category": "Teknikal & Digital",
        "format": "Bersemuka",
        "date": "14 Jan 2027",
        "time": "9:00 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Makmal Latihan B, Aras 3",
        "trainer": "En. Hafizuddin Roslan (Unit Analitik)",
        "prerequisite": "Asas penggunaan hamparan Excel",
        "seatsTotal": 20,
        "seatsTaken": 14,
        "summary": (
            "Pelajari kaedah membersihkan data mentah, membina papan pemuka ringkas, "
            "dan mengautomasikan laporan mingguan tanpa makro rumit."
        ),
        "objectives": [
            "Menggabungkan fail laporan daripada pelbagai jabatan menggunakan Power Query.",
            "Menyusun Jadual Pangsi (Pivot Table) dan petunjuk utama yang mudah dibaca pihak pengurusan.",
            "Mengelakkan ralat formula lazim dalam penyediaan laporan bulanan.",
        ],
        "materials": [
            {
                "id": "mat-seed-1",
                "type": "link",
                "title": "Panduan Rasmi Microsoft Power Query",
                "url": "https://learn.microsoft.com/en-us/power-query/",
                "description": "Rujukan langkah demi langkah untuk latihan pembersihan data sebelum bengkel.",
                "uploadedBy": "Admin Latihan",
                "uploadedAt": "2026-12-01T09:00:00Z",
            }
        ],
        "passScore": 70,
        "modules": [
            {
                "id": "kdp101-m1",
                "order": 1,
                "title": "Modul 1: Pengenalan Power Query & Import Data",
                "estMinutes": 3,
                "content": (
                    "Power Query ialah alat terbina dalam Microsoft Excel yang membolehkan kakitangan mengimport, "
                    "menggabungkan, dan membersihkan data mentah daripada pelbagai fail CSV atau Excel secara automatik.\n\n"
                    "Berbanding menyalin dan menampal data secara manual setiap minggu, setiap langkah pembersihan "
                    "dalam Power Query direkodkan supaya anda hanya perlu menekan butang Refresh apabila fail baharu masuk."
                ),
                "keyPoints": [
                    "Gunakan menu Data > Get Data untuk menyambung fail CSV atau folder laporan.",
                    "Setiap langkah transformasi direkodkan secara automatik dan boleh diulang dengan satu klik Refresh.",
                ],
            },
            {
                "id": "kdp101-m2",
                "order": 2,
                "title": "Modul 2: Pembersihan Data & Jadual Pangsi (Pivot Table)",
                "estMinutes": 3,
                "content": (
                    "Sebelum membina laporan pengurusan, pastikan baris kosong dibuang, jenis data tarikh dan angka "
                    "ditetapkan dengan tepat, serta tiada ruang kosong tersembunyi (Trim).\n\n"
                    "Selepas data bersih dimuatkan ke helaian Excel, gunakan Pivot Table untuk meringkaskan jumlah "
                    "mengikut jabatan, bulan, atau kategori tanpa menulis formula panjang yang mudah ralat."
                ),
                "keyPoints": [
                    "Buang baris kosong dan gunakan fungsi Trim bagi mengelakkan kategori berganda.",
                    "Pivot Table meringkaskan data besar dengan cepat dan mengurangkan ralat formula manual.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "kdp101-q1",
                "moduleTitle": "Modul 1: Pengenalan Power Query & Import Data",
                "prompt": "Apakah kelebihan utama menggunakan Power Query berbanding salin-dan-tampal manual dalam Excel?",
                "options": [
                    "Langkah pembersihan data direkodkan dan boleh dikemas kini semula dengan satu klik Refresh.",
                    "Ia menukar fail Excel menjadi pembentangan slaid secara automatik.",
                    "Ia memadamkan semua fail asal selepas dibuka.",
                    "Ia hanya boleh digunakan apabila tiada sambungan komputer.",
                ],
                "correctIndex": 0,
                "explanation": "Power Query merekodkan semua langkah pembersihan supaya laporan berulang boleh dikemas kini dengan klik Refresh.",
            },
            {
                "id": "kdp101-q2",
                "moduleTitle": "Modul 2: Pembersihan Data & Jadual Pangsi (Pivot Table)",
                "prompt": "Mengapakah fungsi Trim penting semasa membersihkan data teks sebelum membina Pivot Table?",
                "options": [
                    "Untuk membuang ruang kosong tersembunyi supaya nama jabatan tidak terpecah menjadi kategori berganda.",
                    "Untuk memadamkan semua angka dalam jadual kewangan.",
                    "Untuk menukar warna latar belakang helaian kerja.",
                    "Untuk mengunci fail dengan kata laluan.",
                ],
                "correctIndex": 0,
                "explanation": "Ruang kosong tersembunyi menyebabkan nilai seperti 'Operasi' dan 'Operasi ' dikira sebagai dua kategori berbeza.",
            },
            {
                "id": "kdp101-q3",
                "moduleTitle": "Modul 2: Pembersihan Data & Jadual Pangsi (Pivot Table)",
                "prompt": "Apakah kegunaan utama Pivot Table dalam penyediaan laporan bulanan?",
                "options": [
                    "Meringkaskan data besar mengikut kategori atau bulan dengan pantas tanpa formula rumit.",
                    "Menghantar e-mel peringatan kepada semua kakitangan secara automatik.",
                    "Mengimbas virus pada fail lampiran jabatan.",
                    "Mencetak sijil penyertaan kursus.",
                ],
                "correctIndex": 0,
                "explanation": "Pivot Table membantu meringkaskan dan menganalisis data operasi dengan cepat dan tepat.",
            },
        ],
    },
    {
        "id": "kdp-104",
        "code": "KDP-104",
        "title": "Keselamatan Siber & Perlindungan Data Dalaman (PDPA)",
        "category": "Pematuhan & Keselamatan",
        "format": "Dalam Talian",
        "date": "19 Jan 2027",
        "time": "9:30 pagi – 12:30 tengah hari",
        "durationHours": 3,
        "location": "Microsoft Teams (Pautan dihantar selepas pengesahan)",
        "trainer": "Pn. Sabrina Chong (Unit Pematuhan & Risiko)",
        "prerequisite": "Wajib untuk semua kakitangan baharu dan tahunan",
        "seatsTotal": 60,
        "seatsTaken": 42,
        "summary": (
            "Kenal pasti ancaman pancingan data (phishing), tatacara pengendalian dokumen sulit, "
            "serta tanggungjawab kakitangan di bawah polisi keselamatan maklumat."
        ),
        "objectives": [
            "Mengesan tanda e-mel pancingan data dan kaedah melaporkannya dengan segera.",
            "Mematuhi garis panduan penyimpanan dan perkongsian data peribadi pelanggan.",
            "Mengamalkan pengurusan kata laluan dan pengesahan dua faktor (2FA) yang betul.",
        ],
        "materials": [],
        "passScore": 70,
        "modules": [
            {
                "id": "kdp104-m1",
                "order": 1,
                "title": "Modul 1: Mengesan E-mel Pancingan Data (Phishing)",
                "estMinutes": 3,
                "content": (
                    "Pancingan data (phishing) ialah teknik penyamaran melalui e-mel atau mesej yang "
                    "mendesak kakitangan mengklik pautan palsu atau mendedahkan kata laluan.\n\n"
                    "Tanda utama e-mel phishing termasuk alamat penghantar yang mencurigakan, nada "
                    "mendesak seperti 'akaun akan disekat dalam 2 jam', serta lampiran fail yang tidak dijangka.\n\n"
                    "Jika menerima e-mel mencurigakan, jangan klik pautan atau muat turun lampiran. "
                    "Laporkan terus kepada Unit Keselamatan IT melalui butang Report Phishing."
                ),
                "keyPoints": [
                    "Semak alamat e-mel penuh penghantar sebelum bertindak.",
                    "Jangan masukkan kata laluan kerja pada halaman log masuk yang dibuka daripada pautan e-mel.",
                    "Laporkan e-mel mencurigakan kepada Unit Keselamatan IT dengan segera.",
                ],
            },
            {
                "id": "kdp104-m2",
                "order": 2,
                "title": "Modul 2: Pengendalian Data Peribadi (PDPA)",
                "estMinutes": 3,
                "content": (
                    "Di bawah Akta Perlindungan Data Peribadi (PDPA), maklumat pelanggan dan kakitangan "
                    "seperti nombor kad pengenalan, alamat rumah, dan maklumat akaun bank hanya boleh "
                    "digunakan bagi tujuan rasmi yang dibenarkan.\n\n"
                    "Dokumen sulit tidak boleh dihantar ke e-mel peribadi, aplikasi sembang tidak rasmi, "
                    "atau disimpan dalam pemacu USB tanpa penyulitan (encryption)."
                ),
                "keyPoints": [
                    "Gunakan hanya sistem dan storan awan rasmi organisasi untuk fail sulit.",
                    "Elakkan penghantaran data pelanggan melalui e-mel peribadi atau USB tidak disulitkan.",
                    "Hadkan akses fail hanya kepada kakitangan yang memerlukan atas urusan tugas.",
                ],
            },
            {
                "id": "kdp104-m3",
                "order": 3,
                "title": "Modul 3: Kata Laluan Kukuh & Pengesahan Dua Faktor (2FA)",
                "estMinutes": 2,
                "content": (
                    "Kata laluan akaun kerja mestilah sekurang-kurangnya 12 aksara menggabungkan huruf besar, "
                    "huruf kecil, nombor, dan simbol. Elakkan penggunaan semula kata laluan yang sama di laman web luar.\n\n"
                    "Pengesahan Dua Faktor (2FA) menambah lapisan perlindungan kedua supaya akaun kekal "
                    "selamat walaupun kata laluan bocor. Kunci skrin komputer setiap kali meninggalkan meja."
                ),
                "keyPoints": [
                    "Gunakan kata laluan unik sekurang-kurangnya 12 aksara.",
                    "Aktifkan Pengesahan Dua Faktor (2FA) pada semua sistem organisasi.",
                    "Kunci skrin komputer (Win + L) apabila meninggalkan ruang kerja.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "kdp104-q1",
                "moduleTitle": "Modul 1: Mengesan E-mel Pancingan Data (Phishing)",
                "prompt": "Apakah tindakan paling tepat apabila anda menerima e-mel mendesak yang meminta anda mengesahkan kata laluan melalui pautan?",
                "options": [
                    "Jangan klik pautan tersebut dan laporkan terus kepada Unit Keselamatan IT.",
                    "Klik pautan untuk menyemak sama ada logo syarikat kelihatan asli.",
                    "Balas e-mel tersebut untuk bertanya identiti penghantar.",
                    "Majukan e-mel tersebut kepada semua rakan sekerja untuk berjaga-jaga.",
                ],
                "correctIndex": 0,
                "explanation": "E-mel pancingan data hendaklah dilaporkan terus kepada Unit Keselamatan IT tanpa mengklik pautan atau membalasnya.",
            },
            {
                "id": "kdp104-q2",
                "moduleTitle": "Modul 2: Pengendalian Data Peribadi (PDPA)",
                "prompt": "Bagaimanakah cara yang dibenarkan untuk menyimpan dan berkongsi fail mengandungi data peribadi pelanggan?",
                "options": [
                    "Simpan dalam storan rasmi organisasi dengan akses terhad kepada kakitangan berkaitan sahaja.",
                    "Hantar ke e-mel peribadi supaya mudah disambung kerja di rumah.",
                    "Simpan dalam pemacu USB peribadi tanpa penyulitan.",
                    "Kongsi dalam kumpulan sembang peribadi bersama rakan sepasukan.",
                ],
                "correctIndex": 0,
                "explanation": "Polisi PDPA mewajibkan data sulit disimpan hanya dalam sistem rasmi organisasi dengan kawalan akses yang betul.",
            },
            {
                "id": "kdp104-q3",
                "moduleTitle": "Modul 3: Kata Laluan Kukuh & Pengesahan Dua Faktor (2FA)",
                "prompt": "Mengapakah Pengesahan Dua Faktor (2FA) penting untuk akaun rasmi kakitangan?",
                "options": [
                    "Menambah lapisan keselamatan kedua walaupun kata laluan telah diketahui pihak lain.",
                    "Membolehkan kakitangan menggunakan kata laluan pendek yang mudah diingat.",
                    "Menggantikan keperluan mengunci skrin komputer semasa keluar rehat.",
                    "Mempercepatkan muat turun fail daripada internet.",
                ],
                "correctIndex": 0,
                "explanation": "2FA melindungi akaun daripada akses tanpa kebenaran walaupun kata laluan utama bocor.",
            },
            {
                "id": "kdp104-q4",
                "moduleTitle": "Modul 3: Kata Laluan Kukuh & Pengesahan Dua Faktor (2FA)",
                "prompt": "Apakah panjang minimum kata laluan kukuh yang disarankan dalam modul keselamatan ini?",
                "options": [
                    "Sekurang-kurangnya 12 aksara unik dengan gabungan huruf, nombor, dan simbol.",
                    "Sekurang-kurangnya 6 aksara menggunakan tarikh lahir.",
                    "8 aksara huruf kecil sahaja supaya mudah ditaip.",
                    "Kata laluan yang sama seperti akaun media sosial peribadi.",
                ],
                "correctIndex": 0,
                "explanation": "Kata laluan kerja hendaklah sekurang-kurangnya 12 aksara unik dan tidak digunakan semula di laman luar.",
            },
        ],
    },
    {
        "id": "kdp-202",
        "code": "KDP-202",
        "title": "Kepimpinan Penyeliaan & Maklum Balas Berkesan",
        "category": "Kepimpinan",
        "format": "Bersemuka",
        "date": "26 – 27 Jan 2027",
        "time": "9:00 pagi – 5:00 petang",
        "durationHours": 14,
        "location": "Bilik Seminar Utama, Aras 5",
        "trainer": "Dr. Kamarul Ariffin (Perunding Pembangunan Organisasi)",
        "prerequisite": "Terbuka kepada Eksekutif Kanan, Ketua Unit dan Penyelia",
        "seatsTotal": 16,
        "seatsTaken": 14,
        "summary": (
            "Bengkel praktikal bagi pengurus barisan hadapan untuk mengendalikan sesi bimbingan, "
            "menetapkan sasaran kerja yang jelas, dan menangani konflik pasukan."
        ),
        "objectives": [
            "Menjalankan perbualan semakan prestasi secara objektif dan membina.",
            "Mengagihkan tugasan mengikut keupayaan pasukan sambil memantau kemajuan.",
            "Menyelesaikan salah faham dalam pasukan sebelum menjejaskan operasi.",
        ],
        "materials": [],
    },
    {
        "id": "kdp-208",
        "code": "KDP-208",
        "title": "Penulisan Kertas Kerja & Pembentangan Pengurusan",
        "category": "Komunikasi & Operasi",
        "format": "Hibrid",
        "date": "4 Feb 2027",
        "time": "9:00 pagi – 4:00 petang",
        "durationHours": 6,
        "location": "Bilik Mesyuarat Meranti / Dalam Talian",
        "trainer": "Pn. Farah Diyana (Komunikasi Korporat)",
        "prerequisite": "Tiada prasyarat khusus",
        "seatsTotal": 25,
        "seatsTaken": 11,
        "summary": (
            "Susun cadangan projek dan laporan keputusan dengan struktur yang padat "
            "supaya mudah dinilai oleh jawatankuasa pengurusan."
        ),
        "objectives": [
            "Menulis ringkasan eksekutif yang menekankan isu, pilihan, dan impak kos.",
            "Menyediakan slaid pembentangan yang jelas tanpa teks berlebihan.",
            "Menjawab soalan kritikal semasa sesi pembentangan dengan yakin.",
        ],
        "materials": [],
        "passScore": 70,
        "modules": [
            {
                "id": "kdp208-m1",
                "order": 1,
                "title": "Modul 1: Struktur Ringkasan Eksekutif",
                "estMinutes": 2,
                "content": (
                    "Kertas kerja pengurusan yang berkesan bermula dengan Ringkasan Eksekutif sepanjang setengah "
                    "hingga satu muka surat. Nyatakan tujuan kertas kerja, masalah utama, cadangan tindakan, "
                    "serta implikasi kos atau risiko secara terus terang pada perenggan pertama.\n\n"
                    "Elakkan menyembunyikan cadangan keputusan di muka surat terakhir kerana pihak pengurusan "
                    "memerlukan gambaran jelas sejak awal bacaan."
                ),
                "keyPoints": [
                    "Mulakan kertas kerja dengan tujuan, isu teras, dan cadangan keputusan yang jelas.",
                    "Sertakan anggaran kos, tempoh pelaksanaan, dan risiko utama dalam ringkasan eksekutif.",
                ],
            },
            {
                "id": "kdp208-m2",
                "order": 2,
                "title": "Modul 2: Reka Bentuk Slaid Pembentangan yang Padat",
                "estMinutes": 2,
                "content": (
                    "Slaid pembentangan berfungsi sebagai sokongan visual, bukan skrip penuh untuk dibaca perkataan "
                    "demi perkataan. Gunakan satu mesej utama bagi setiap slaid, hadkan kepada 3 hingga 5 poin "
                    "ringkas, dan gunakan jadual atau carta hanya apabila perbandingan angka membantu keputusan."
                ),
                "keyPoints": [
                    "Satu slaid mewakili satu mesej utama yang jelas.",
                    "Elakkan perenggan panjang pada slaid; letakkan perincian teknikal dalam lampiran kertas kerja.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "kdp208-q1",
                "moduleTitle": "Modul 1: Struktur Ringkasan Eksekutif",
                "prompt": "Di bahagian manakah cadangan keputusan utama perlu dinyatakan dalam kertas kerja pengurusan?",
                "options": [
                    "Pada bahagian awal dalam Ringkasan Eksekutif supaya mudah dinilai pihak pengurusan.",
                    "Disembunyikan di bahagian lampiran terakhir sahaja.",
                    "Tidak perlu dinyatakan dalam kertas kerja bertulis.",
                    "Hanya disebut secara lisan selepas mesyuarat tamat.",
                ],
                "correctIndex": 0,
                "explanation": "Ringkasan Eksekutif yang baik meletakkan isu, pilihan, dan cadangan keputusan di bahagian awal.",
            },
            {
                "id": "kdp208-q2",
                "moduleTitle": "Modul 2: Reka Bentuk Slaid Pembentangan yang Padat",
                "prompt": "Apakah amalan terbaik bagi kandungan teks pada setiap slaid pembentangan pengurusan?",
                "options": [
                    "Fokus kepada satu mesej utama dengan 3 hingga 5 poin ringkas yang mudah dibaca.",
                    "Salin keseluruhan kertas kerja 10 muka surat ke dalam slaid.",
                    "Gunakan saiz fon yang sangat kecil supaya semua jadual muat dalam satu slaid.",
                    "Gunakan animasi berlebihan pada setiap baris teks.",
                ],
                "correctIndex": 0,
                "explanation": "Slaid berfungsi sebagai sokongan visual yang padat, bukan skrip penuh.",
            },
            {
                "id": "kdp208-q3",
                "moduleTitle": "Modul 1: Struktur Ringkasan Eksekutif",
                "prompt": "Apakah maklumat penting yang wajar disertakan bersama cadangan tindakan dalam kertas kerja?",
                "options": [
                    "Implikasi kos, tempoh pelaksanaan, dan risiko utama.",
                    "Senarai penuh perbualan tidak rasmi pasukan.",
                    "Hanya latar belakang sejarah tanpa anggaran kos.",
                    "Maklumat peribadi semua kakitangan jabatan.",
                ],
                "correctIndex": 0,
                "explanation": "Pihak pengurusan memerlukan impak kos, tempoh, dan risiko untuk membuat keputusan yang tepat.",
            },
        ],
    },
    {
        "id": "kdp-305",
        "code": "KDP-305",
        "title": "Asas Automasi Aliran Kerja dengan Power Automate",
        "category": "Teknikal & Digital",
        "format": "Dalam Talian",
        "date": "11 Feb 2027",
        "time": "2:00 petang – 5:00 petang",
        "durationHours": 3,
        "location": "Microsoft Teams (Sesi Praktikal)",
        "trainer": "En. Daniel Lim (Bahagian Teknologi Maklumat)",
        "prerequisite": "Akaun Microsoft 365 organisasi yang aktif",
        "seatsTotal": 30,
        "seatsTaken": 28,
        "summary": (
            "Kurangkan kerja berulang seperti penghantaran peringatan kelulusan dan "
            "pengarkiban borang menggunakan aliran kerja tanpa kod."
        ),
        "objectives": [
            "Membina aliran kelulusan dokumen automatik daripada borang dalam talian.",
            "Menghubungkan notifikasi e-mel dan Microsoft Teams dengan senarai tugasan.",
            "Menguji dan menyemak log ralat aliran kerja dengan selamat.",
        ],
        "materials": [],
    },
    {
        "id": "kdp-312",
        "code": "KDP-312",
        "title": "Pengurusan Risiko Projek & Perolehan Dalaman",
        "category": "Pematuhan & Keselamatan",
        "format": "Bersemuka",
        "date": "18 Feb 2027",
        "time": "9:00 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Dewan Latihan Angsana, Aras 2",
        "trainer": "En. Azman Shah (Audit & Perolehan)",
        "prerequisite": "Kakitangan yang terlibat dengan sebut harga atau projek jabatan",
        "seatsTotal": 20,
        "seatsTaken": 20,
        "summary": (
            "Fahami tatacara perolehan dalaman, kawalan konflik kepentingan, dan pemetaan "
            "risiko bagi mengelakkan kelewatan serta teguran audit."
        ),
        "objectives": [
            "Menyediakan spesifikasi sebut harga yang telus dan mematuhi polisi kewangan.",
            "Mengenal pasti risiko utama jadual dan vendor pada peringkat awal projek.",
            "Mendokumentasikan rekod keputusan perolehan untuk semakan audit.",
        ],
        "materials": [],
    },
]


def sanitize_filename(name: str) -> str:
    """Bersihkan nama fail bagi mengelakkan path traversal atau aksara tidak sah."""
    base = Path(name or "dokumen").name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]+", "_", base).strip(" .")
    return cleaned or "dokumen"


def default_data_payload() -> dict[str, Any]:
    return {
        "courses": json.loads(json.dumps(DEFAULT_COURSES)),
        "registrations": [],
        "learningProgress": {},
        "certificates": [],
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }


class LocalStorageBackend:
    """Simpan data portal dan fail nota dalam folder tempatan (data/)."""

    mode = "local"

    def __init__(self, base_dir: Path, fallback_reason: str = "") -> None:
        self.base_dir = base_dir
        self.data_dir = base_dir / "data"
        self.uploads_dir = self.data_dir / "uploads"
        self.data_file = self.data_dir / "portal-data.json"
        self.fallback_reason = fallback_reason
        self._lock = threading.Lock()

        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        if not self.data_file.exists():
            self._write_json_unlocked(default_data_payload())
        else:
            self._backfill_default_modules()

    def _backfill_default_modules(self) -> None:
        """Pastikan kursus lalai sedia ada menerima modul bacaan & kuiz jika belum wujud."""
        with self._lock:
            data = self._read_json_unlocked()
            defaults_by_id = {c["id"]: c for c in DEFAULT_COURSES}
            changed = False
            for course in data.get("courses", []):
                seed = defaults_by_id.get(course.get("id"))
                if seed and seed.get("modules") and not course.get("modules"):
                    course["modules"] = json.loads(json.dumps(seed["modules"]))
                    course["quiz"] = json.loads(json.dumps(seed.get("quiz", [])))
                    course["passScore"] = seed.get("passScore", 70)
                    changed = True
            if "learningProgress" not in data:
                data["learningProgress"] = {}
                changed = True
            if "certificates" not in data:
                data["certificates"] = []
                changed = True
            if changed:
                self._write_json_unlocked(data)

    def status_info(self) -> dict[str, Any]:
        return {
            "mode": "local",
            "label": "Storan Tempatan (Pelayan)",
            "gdriveConfigured": False,
            "folderId": None,
            "note": self.fallback_reason
            or "Google Drive belum dikonfigurasi. Semua data dan nota disimpan dalam folder data/ pelayan.",
        }

    def _read_json_unlocked(self) -> dict[str, Any]:
        with self.data_file.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _write_json_unlocked(self, payload: dict[str, Any]) -> None:
        payload["updatedAt"] = datetime.now(timezone.utc).isoformat()
        tmp_path = self.data_file.with_suffix(".json.tmp")
        with tmp_path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_path, self.data_file)

    def load_data(self) -> dict[str, Any]:
        with self._lock:
            return self._read_json_unlocked()

    def mutate_data(self, mutator) -> Any:
        with self._lock:
            data = self._read_json_unlocked()
            result = mutator(data)
            self._write_json_unlocked(data)
            return result

    def save_file(self, original_name: str, content_bytes: bytes, mime_type: str) -> dict[str, Any]:
        safe_name = sanitize_filename(original_name)
        stored_name = f"{uuid.uuid4().hex[:12]}_{safe_name}"
        target_path = (self.uploads_dir / stored_name).resolve()
        if not str(target_path).startswith(str(self.uploads_dir.resolve())):
            raise ValueError("Nama fail tidak sah.")
        target_path.write_bytes(content_bytes)
        return {
            "storageKey": stored_name,
            "fileName": safe_name,
            "mimeType": mime_type or "application/octet-stream",
            "sizeBytes": len(content_bytes),
            "storageProvider": "local",
        }

    def read_file(self, storage_key: str) -> Tuple[bytes, str]:
        safe_key = Path(storage_key).name
        target_path = (self.uploads_dir / safe_key).resolve()
        if not str(target_path).startswith(str(self.uploads_dir.resolve())) or not target_path.exists():
            raise FileNotFoundError("Fail nota tidak dijumpai.")
        return target_path.read_bytes(), safe_key

    def delete_file(self, storage_key: str) -> None:
        if not storage_key:
            return
        safe_key = Path(storage_key).name
        target_path = (self.uploads_dir / safe_key).resolve()
        if str(target_path).startswith(str(self.uploads_dir.resolve())) and target_path.exists():
            target_path.unlink(missing_ok=True)


class GoogleDriveStorageBackend:
    """
    Simpan portal-data.json dan semua fail nota terus ke folder Google Drive menggunakan
    Google Drive API v3 (Service Account).
    """

    mode = "gdrive"
    DATA_FILENAME = "portal-data.json"

    def __init__(
        self,
        folder_id: str,
        service_account_file: Optional[str] = None,
        service_account_info: Optional[dict[str, Any]] = None,
        oauth_info: Optional[dict[str, str]] = None,
    ) -> None:
        from google.oauth2 import service_account
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        self.folder_id = folder_id
        self.service_account_file = service_account_file or ""
        self._lock = threading.Lock()

        scopes = ["https://www.googleapis.com/auth/drive"]
        if oauth_info:
            creds = Credentials(
                token=None,
                refresh_token=oauth_info["refresh_token"],
                token_uri="https://oauth2.googleapis.com/token",
                client_id=oauth_info["client_id"],
                client_secret=oauth_info["client_secret"],
                scopes=scopes,
            )
        elif service_account_info:
            creds = service_account.Credentials.from_service_account_info(
                service_account_info, scopes=scopes
            )
        elif service_account_file:
            creds = service_account.Credentials.from_service_account_file(
                service_account_file, scopes=scopes
            )
        else:
            raise ValueError("Kelayakan Google Drive tidak dibekalkan.")

        self.service = build("drive", "v3", credentials=creds, cache_discovery=False)
        self._data_file_id: Optional[str] = self._find_data_file_id()
        if not self._data_file_id:
            self._write_json_unlocked(default_data_payload())

    def status_info(self) -> dict[str, Any]:
        return {
            "mode": "gdrive",
            "label": "Bersambung ke Google Drive",
            "gdriveConfigured": True,
            "folderId": self.folder_id,
            "note": "Semua data kursus, pendaftaran, dan fail nota disegerakkan terus dalam folder Google Drive organisasi.",
        }

    def _find_data_file_id(self) -> Optional[str]:
        query = (
            f"name = '{self.DATA_FILENAME}' and '{self.folder_id}' in parents "
            "and trashed = false"
        )
        resp = (
            self.service.files()
            .list(q=query, spaces="drive", fields="files(id, name)", pageSize=1)
            .execute()
        )
        files = resp.get("files", [])
        return files[0]["id"] if files else None

    def _read_json_unlocked(self) -> dict[str, Any]:
        from googleapiclient.http import MediaIoBaseDownload

        if not self._data_file_id:
            self._data_file_id = self._find_data_file_id()
        if not self._data_file_id:
            payload = default_data_payload()
            self._write_json_unlocked(payload)
            return payload

        request = self.service.files().get_media(fileId=self._data_file_id)
        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        return json.loads(buffer.getvalue().decode("utf-8"))

    def _write_json_unlocked(self, payload: dict[str, Any]) -> None:
        from googleapiclient.http import MediaIoBaseUpload

        payload["updatedAt"] = datetime.now(timezone.utc).isoformat()
        raw_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        media = MediaIoBaseUpload(io.BytesIO(raw_bytes), mimetype="application/json", resumable=False)

        if self._data_file_id:
            self.service.files().update(fileId=self._data_file_id, media_body=media).execute()
        else:
            metadata = {
                "name": self.DATA_FILENAME,
                "parents": [self.folder_id],
                "mimeType": "application/json",
            }
            created = (
                self.service.files()
                .create(body=metadata, media_body=media, fields="id")
                .execute()
            )
            self._data_file_id = created["id"]

    def load_data(self) -> dict[str, Any]:
        with self._lock:
            return self._read_json_unlocked()

    def mutate_data(self, mutator) -> Any:
        with self._lock:
            data = self._read_json_unlocked()
            result = mutator(data)
            self._write_json_unlocked(data)
            return result

    def save_file(self, original_name: str, content_bytes: bytes, mime_type: str) -> dict[str, Any]:
        from googleapiclient.http import MediaIoBaseUpload

        safe_name = sanitize_filename(original_name)
        metadata = {
            "name": f"{uuid.uuid4().hex[:8]}_{safe_name}",
            "parents": [self.folder_id],
        }
        media = MediaIoBaseUpload(
            io.BytesIO(content_bytes),
            mimetype=mime_type or "application/octet-stream",
            resumable=False,
        )
        with self._lock:
            created = (
                self.service.files()
                .create(body=metadata, media_body=media, fields="id, webViewLink")
                .execute()
            )
        return {
            "storageKey": created["id"],
            "fileName": safe_name,
            "mimeType": mime_type or "application/octet-stream",
            "sizeBytes": len(content_bytes),
            "storageProvider": "gdrive",
            "driveWebViewLink": created.get("webViewLink", ""),
        }

    def read_file(self, storage_key: str) -> Tuple[bytes, str]:
        from googleapiclient.http import MediaIoBaseDownload

        with self._lock:
            meta = self.service.files().get(fileId=storage_key, fields="name").execute()
            request = self.service.files().get_media(fileId=storage_key)
            buffer = io.BytesIO()
            downloader = MediaIoBaseDownload(buffer, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
        return buffer.getvalue(), meta.get("name", "dokumen")

    def delete_file(self, storage_key: str) -> None:
        if not storage_key:
            return
        with self._lock:
            try:
                self.service.files().delete(fileId=storage_key).execute()
            except Exception:
                pass


def load_dotenv_file(env_path: Path) -> None:
    """Muat pemboleh ubah dari fail .env jika wujud (tanpa kebergantungan luar)."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def create_storage_backend(base_dir: Path):
    """Pilih GoogleDriveStorageBackend jika dikonfigurasi (OAuth2 atau Service Account), jika tidak guna LocalStorageBackend."""
    load_dotenv_file(base_dir / ".env")
    folder_id = os.environ.get("GOOGLE_DRIVE_FOLDER_ID", "").strip()
    oauth_client_id = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    oauth_client_secret = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "").strip()
    oauth_refresh_token = os.environ.get("GOOGLE_OAUTH_REFRESH_TOKEN", "").strip()
    sa_json_raw = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    sa_file = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip()

    if folder_id and oauth_client_id and oauth_client_secret and oauth_refresh_token:
        try:
            return GoogleDriveStorageBackend(
                folder_id=folder_id,
                oauth_info={
                    "client_id": oauth_client_id,
                    "client_secret": oauth_client_secret,
                    "refresh_token": oauth_refresh_token,
                },
            )
        except ImportError:
            return LocalStorageBackend(
                base_dir,
                fallback_reason=(
                    "Pakej Google Drive belum dipasang. Jalankan 'pip install -r requirements.txt' "
                    "untuk mengaktifkan penyegerakan Google Drive."
                ),
            )
        except Exception as exc:
            return LocalStorageBackend(
                base_dir,
                fallback_reason=f"Gagal menyambung ke Google Drive melalui OAuth ({exc}). Menggunakan storan tempatan.",
            )

    if folder_id and sa_json_raw:
        try:
            sa_info = json.loads(sa_json_raw)
            return GoogleDriveStorageBackend(folder_id=folder_id, service_account_info=sa_info)
        except ImportError:
            return LocalStorageBackend(
                base_dir,
                fallback_reason=(
                    "Pakej Google Drive belum dipasang. Jalankan 'pip install -r requirements.txt' "
                    "untuk mengaktifkan penyegerakan Google Drive."
                ),
            )
        except Exception as exc:
            return LocalStorageBackend(
                base_dir,
                fallback_reason=f"Gagal membaca GOOGLE_SERVICE_ACCOUNT_JSON ({exc}). Menggunakan storan tempatan.",
            )

    if folder_id and sa_file:
        sa_path = Path(sa_file)
        if not sa_path.is_absolute():
            sa_path = (base_dir / sa_path).resolve()
        if not sa_path.exists():
            return LocalStorageBackend(
                base_dir,
                fallback_reason=(
                    f"Fail akaun perkhidmatan Google Drive tidak ditemui ({sa_file}). "
                    "Menggunakan storan tempatan buat sementara waktu."
                ),
            )
        try:
            return GoogleDriveStorageBackend(folder_id=folder_id, service_account_file=str(sa_path))
        except ImportError:
            return LocalStorageBackend(
                base_dir,
                fallback_reason=(
                    "Pakej Google Drive belum dipasang. Jalankan 'pip install -r requirements.txt' "
                    "untuk mengaktifkan penyegerakan Google Drive."
                ),
            )
        except Exception as exc:
            return LocalStorageBackend(
                base_dir,
                fallback_reason=f"Gagal menyambung ke Google Drive ({exc}). Menggunakan storan tempatan.",
            )

    return LocalStorageBackend(base_dir)
