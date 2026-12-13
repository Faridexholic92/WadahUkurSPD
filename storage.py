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


CATALOG_VERSION = "spd-2027-v1"

DEFAULT_COURSES = [
    {
        "id": "spd-01",
        "code": "SPD-01",
        "title": "Pengenalan Portal MySPD V2",
        "category": "Generik",
        "format": "Bersemuka",
        "date": "25.01.2027 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Kakitangan Seksyen Penawanan Data, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Memberi pendedahan dan kefahaman kepada peserta mengenai fungsi, ciri-ciri baharu serta "
            "tatacara penggunaan Portal MySPD V2 bagi melancarkan pengurusan maklumat dan pemantauan aktiviti."
        ),
        "objectives": [
            "Memahami fungsi utama dan ciri-ciri baharu dalam Portal MySPD V2.",
            "Mengurus maklumat dan pemantauan aktiviti harian Seksyen Penawanan Data dengan lebih cekap.",
            "Memastikan penyampaian perkhidmatan dalaman SPD berjalan secara sistematik.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd01-m1",
                "order": 1,
                "title": "Modul 1: Fungsi & Ciri Baharu Portal MySPD V2",
                "estMinutes": 3,
                "content": (
                    "Portal MySPD V2 dibangunkan bagi menyokong pengurusan maklumat, pemantauan aktiviti, "
                    "dan penyampaian perkhidmatan dalaman Seksyen Penawanan Data (SPD), Bahagian Pemetaan "
                    "Topografi Sabah.\n\n"
                    "Melalui antaramuka yang dikemas kini, setiap kakitangan dapat menyemak status tugasan, "
                    "rekod aktiviti seksyen, serta rujukan operasi secara berpusat."
                ),
                "keyPoints": [
                    "Portal MySPD V2 memusatkan pengurusan maklumat dan pemantauan aktiviti SPD.",
                    "Membantu penyampaian perkhidmatan dalaman secara lebih cekap dan sistematik.",
                ],
            },
            {
                "id": "spd01-m2",
                "order": 2,
                "title": "Modul 2: Tatacara Penggunaan & Pengemaskinian Rekod",
                "estMinutes": 2,
                "content": (
                    "Peserta perlu memastikan setiap maklumat aktiviti dimasukkan mengikut format yang "
                    "ditetapkan dalam Portal MySPD V2 dan disemak sebelum dihantar untuk pemantauan "
                    "peringkat seksyen."
                ),
                "keyPoints": [
                    "Rekod aktiviti hendaklah dikemas kini mengikut tatacara rasmi MySPD V2.",
                    "Semak ketepatan maklumat sebelum pengesahan akhir dibuat.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd01-q1",
                "moduleTitle": "Modul 1: Fungsi & Ciri Baharu Portal MySPD V2",
                "prompt": "Apakah tujuan utama penggunaan Portal MySPD V2 di Seksyen Penawanan Data (SPD)?",
                "options": [
                    "Melancarkan pengurusan maklumat, pemantauan aktiviti, dan penyampaian perkhidmatan dalaman SPD secara sistematik.",
                    "Menggantikan sepenuhnya semua perisian pemetaan desktop di jabatan.",
                    "Digunakan hanya untuk urusan cuti tahunan kakitangan.",
                    "Menghantar laporan kewangan kepada agensi luar.",
                ],
                "correctIndex": 0,
                "explanation": "Portal MySPD V2 digunakan untuk pengurusan maklumat, pemantauan aktiviti, dan penyampaian perkhidmatan dalaman SPD.",
            },
            {
                "id": "spd01-q2",
                "moduleTitle": "Modul 2: Tatacara Penggunaan & Pengemaskinian Rekod",
                "prompt": "Apakah amalan yang perlu dipatuhi sebelum menghantar rekod aktiviti dalam MySPD V2?",
                "options": [
                    "Menyemak ketepatan maklumat mengikut format yang ditetapkan terlebih dahulu.",
                    "Mengosongkan semua ruangan catatan untuk menjimatkan masa.",
                    "Berkongsi kata laluan akaun bersama rakan sekerja lain.",
                    "Menangguhkan pengemaskinian sehingga hujung tahun.",
                ],
                "correctIndex": 0,
                "explanation": "Maklumat aktiviti hendaklah disemak ketepatannya mengikut format rasmi MySPD V2.",
            },
            {
                "id": "spd01-q3",
                "moduleTitle": "Modul 1: Fungsi & Ciri Baharu Portal MySPD V2",
                "prompt": "Siapakah kumpulan sasaran bagi kursus Pengenalan Portal MySPD V2 ini?",
                "options": [
                    "Kakitangan Seksyen Penawanan Data, BPT Sabah.",
                    "Pelajar latihan industri luar sahaja.",
                    "Kontraktor pembinaan awam.",
                    "Orang awam di luar jabatan.",
                ],
                "correctIndex": 0,
                "explanation": "Kursus ini disasarkan kepada 21 orang kakitangan Seksyen Penawanan Data, BPT Sabah.",
            },
        ],
    },
    {
        "id": "spd-02",
        "code": "SPD-02",
        "title": "Pengenalan Portal WadahUkur SPD",
        "category": "Generik",
        "format": "Bersemuka",
        "date": "26.01.2026 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Kakitangan Seksyen Penawanan Data, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Memperkenalkan Portal WadahUkur SPD sebagai platform rasmi perkongsian maklumat, rujukan teknikal, "
            "dan penyelarasan aktiviti ukur di bawah SPD."
        ),
        "objectives": [
            "Mengenali peranan Portal WadahUkur SPD sebagai platform rasmi perkongsian maklumat dan rujukan teknikal.",
            "Menyelaraskan aktiviti ukur di bawah Seksyen Penawanan Data melalui kemudahan portal.",
            "Menggunakan bahan rujukan portal bagi menyokong kelancaran tugasan harian.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd02-m1",
                "order": 1,
                "title": "Modul 1: Peranan Portal WadahUkur SPD",
                "estMinutes": 2,
                "content": (
                    "Portal WadahUkur SPD berfungsi sebagai platform rasmi perkongsian maklumat, rujukan "
                    "teknikal, dan penyelarasan aktiviti ukur di bawah Seksyen Penawanan Data, BPT Sabah.\n\n"
                    "Warga SPD boleh mengakses nota latihan, garis panduan teknikal, dan modul pembelajaran "
                    "kendiri terus melalui portal ini."
                ),
                "keyPoints": [
                    "Platform rasmi perkongsian maklumat dan rujukan teknikal SPD.",
                    "Menyokong penyelarasan aktiviti ukur dan kelancaran tugasan harian.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd02-q1",
                "moduleTitle": "Modul 1: Peranan Portal WadahUkur SPD",
                "prompt": "Apakah fungsi utama Portal WadahUkur SPD?",
                "options": [
                    "Platform rasmi perkongsian maklumat, rujukan teknikal, dan penyelarasan aktiviti ukur di bawah SPD.",
                    "Sistem pembayaran bil utiliti jabatan.",
                    "Laman web media sosial luaran.",
                    "Perisian suntingan video hiburan.",
                ],
                "correctIndex": 0,
                "explanation": "Portal WadahUkur SPD ialah platform rasmi perkongsian maklumat, rujukan teknikal, dan penyelarasan aktiviti ukur SPD.",
            },
            {
                "id": "spd02-q2",
                "moduleTitle": "Modul 1: Peranan Portal WadahUkur SPD",
                "prompt": "Bagaimanakah Portal WadahUkur SPD membantu tugasan harian kakitangan?",
                "options": [
                    "Menyediakan akses pantas kepada nota latihan dan rujukan teknikal secara berpusat.",
                    "Menghapuskan semua keperluan semakan kualiti data.",
                    "Menggantikan peralatan ukur di lapangan.",
                    "Menyimpan fail peribadi kakitangan tanpa kawalan.",
                ],
                "correctIndex": 0,
                "explanation": "Kemudahan rujukan teknikal dan bahan kursus dalam portal membantu kelancaran tugasan harian.",
            },
            {
                "id": "spd02-q3",
                "moduleTitle": "Modul 1: Peranan Portal WadahUkur SPD",
                "prompt": "Di manakah cadangan tempat pelaksanaan kursus Pengenalan Portal WadahUkur SPD?",
                "options": [
                    "Seksyen Penawanan Data, BPT Sabah.",
                    "Pejabat Daerah Luar Negeri.",
                    "Pusat Konvensyen Swasta.",
                    "Tapak Projek Luar.",
                ],
                "correctIndex": 0,
                "explanation": "Kursus dijalankan di Seksyen Penawanan Data, BPT Sabah untuk 21 orang peserta.",
            },
        ],
    },
    {
        "id": "spd-03",
        "code": "SPD-03",
        "title": "Pengenalan Portal Mysihat-JUPEM",
        "category": "Generik",
        "format": "Bersemuka",
        "date": "27.02.2026 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Kakitangan Seksyen Penawanan Data, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Memberi pendedahan kepada warga SPD mengenai fungsi dan tatacara penggunaan Portal Mysihat-JUPEM "
            "bagi perekodan dan pemantauan kesihatan serta program kesejahteraan warga kerja."
        ),
        "objectives": [
            "Memahami fungsi utama Portal Mysihat-JUPEM untuk warga kerja jabatan.",
            "Merekod dan memantau maklumat kesihatan serta penyertaan program kesejahteraan.",
            "Membudayakan gaya hidup sihat dalam kalangan warga Seksyen Penawanan Data.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd03-m1",
                "order": 1,
                "title": "Modul 1: Perekodan & Pemantauan Kesihatan Mysihat-JUPEM",
                "estMinutes": 2,
                "content": (
                    "Portal Mysihat-JUPEM disediakan untuk memudahkan kakitangan merekod tahap kesihatan, "
                    "menyertai program kesejahteraan jabatan, dan memantau perkembangan gaya hidup sihat "
                    "secara berkala."
                ),
                "keyPoints": [
                    "Memudahkan perekodan dan pemantauan kesihatan warga SPD.",
                    "Menggalakkan penyertaan aktif dalam program kesejahteraan jabatan.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd03-q1",
                "moduleTitle": "Modul 1: Perekodan & Pemantauan Kesihatan Mysihat-JUPEM",
                "prompt": "Apakah tujuan utama Portal Mysihat-JUPEM diperkenalkan kepada warga SPD?",
                "options": [
                    "Memudahkan perekodan, pemantauan kesihatan, dan penyertaan program kesejahteraan warga kerja.",
                    "Menguruskan permohonan permit penerbangan UAV.",
                    "Menyimpan data topografi dan geodesi jabatan.",
                    "Memproses tuntutan perjalanan luar stesen.",
                ],
                "correctIndex": 0,
                "explanation": "Portal Mysihat-JUPEM bertujuan memudahkan perekodan dan pemantauan kesihatan serta program kesejahteraan.",
            },
            {
                "id": "spd03-q2",
                "moduleTitle": "Modul 1: Perekodan & Pemantauan Kesihatan Mysihat-JUPEM",
                "prompt": "Apakah budaya kerja yang ingin dipupuk melalui penggunaan Portal Mysihat-JUPEM?",
                "options": [
                    "Membudayakan gaya hidup sihat di jabatan.",
                    "Mengurangkan waktu rehat kakitangan.",
                    "Mengelakkan pemeriksaan kesihatan berkala.",
                    "Menghadkan aktiviti sukan jabatan.",
                ],
                "correctIndex": 0,
                "explanation": "Portal ini menyokong pembudayaan gaya hidup sihat dalam kalangan warga kerja JUPEM.",
            },
            {
                "id": "spd03-q3",
                "moduleTitle": "Modul 1: Perekodan & Pemantauan Kesihatan Mysihat-JUPEM",
                "prompt": "Berapakah bilangan peserta sasaran bagi kursus Pengenalan Portal Mysihat-JUPEM?",
                "options": [
                    "21 orang warga Seksyen Penawanan Data, BPT Sabah.",
                    "5 orang ketua unit sahaja.",
                    "100 orang peserta luar.",
                    "Tiada had atau sasaran.",
                ],
                "correctIndex": 0,
                "explanation": "Seramai 21 orang warga Seksyen Penawanan Data, BPT Sabah disasarkan menyertai sesi ini.",
            },
        ],
    },
    {
        "id": "spd-04",
        "code": "SPD-04",
        "title": "Kaedah Menggunakan ArcGIS Pro Tools: Pendigitan Data Topografi, Hydrography, Hypsography, Height & Registration Image TIFF/PDF",
        "category": "Latihan",
        "format": "Bersemuka",
        "date": "23.02.2027 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Kakitangan pemprosesan data ArcGIS Pro, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Memantapkan kemahiran penggunaan ArcGIS Pro Tools bagi kerja pendigitan data topografi, "
            "pengekstrakan data hydrography, hypsography, height, serta registration imej TIFF/PDF."
        ),
        "objectives": [
            "Menguasai alat pendigitan data topografi dalam ArcGIS Pro dengan tepat.",
            "Melaksanakan pengekstrakan data hydrography, hypsography, dan height mengikut piawaian.",
            "Menjalankan registration imej TIFF/PDF bagi mempercepatkan penyiapan produk kerja.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd04-m1",
                "order": 1,
                "title": "Modul 1: Pendigitan Topografi & Pengekstrakan Lapisan Data",
                "estMinutes": 3,
                "content": (
                    "Kerja pendigitan data topografi dalam ArcGIS Pro melibatkan pengekstrakan lapisan utama "
                    "seperti Hydrography (unsur air), Hypsography (kontur/bentuk muka bumi), dan Height (ketinggian).\n\n"
                    "Penggunaan alatan suntingan dan snapping yang betul memastikan geometri data bersih "
                    "dan mempercepatkan proses penyiapan produk peta."
                ),
                "keyPoints": [
                    "Gunakan alatan pendigitan ArcGIS Pro yang sesuai bagi Hydrography, Hypsography, dan Height.",
                    "Pastikan topologi dan snapping disemak bagi mengelakkan ralat geometri.",
                ],
            },
            {
                "id": "spd04-m2",
                "order": 2,
                "title": "Modul 2: Registration Image TIFF / PDF dalam ArcGIS Pro",
                "estMinutes": 2,
                "content": (
                    "Sebelum imej imbasan TIFF atau PDF boleh digunakan sebagai rujukan pendigitan, proses "
                    "georeferencing / registration perlu dilakukan menggunakan titik kawalan yang tepat dan "
                    "sistem koordinat yang betul."
                ),
                "keyPoints": [
                    "Tetapkan sistem koordinat projek yang tepat sebelum proses registration.",
                    "Semak nilai ralat RMS (Root Mean Square) agar imej sejajar dengan data rujukan.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd04-q1",
                "moduleTitle": "Modul 1: Pendigitan Topografi & Pengekstrakan Lapisan Data",
                "prompt": "Apakah tiga kategori data utama yang diekstrak semasa kerja pendigitan topografi dalam kursus ini?",
                "options": [
                    "Hydrography, Hypsography, dan Height.",
                    "Kewangan, Perolehan, dan Audit.",
                    "Teks, Audio, dan Video.",
                    "Emel, Slaid, dan Kalendar.",
                ],
                "correctIndex": 0,
                "explanation": "Kursus ini memfokuskan pengekstrakan data Hydrography, Hypsography, dan Height.",
            },
            {
                "id": "spd04-q2",
                "moduleTitle": "Modul 2: Registration Image TIFF / PDF dalam ArcGIS Pro",
                "prompt": "Mengapakah proses registration imej TIFF/PDF penting sebelum kerja pendigitan dimulakan?",
                "options": [
                    "Untuk menjajarkan imej pada sistem koordinat sebenar supaya pendigitan tepat.",
                    "Untuk mengecilkan saiz fail supaya boleh dihantar melalui SMS.",
                    "Untuk menukar imej menjadi dokumen Word.",
                    "Untuk memadamkan semua lapisan kontur.",
                ],
                "correctIndex": 0,
                "explanation": "Registration/georeferencing memastikan imej berada pada kedudukan koordinat yang tepat.",
            },
            {
                "id": "spd04-q3",
                "moduleTitle": "Modul 1: Pendigitan Topografi & Pengekstrakan Lapisan Data",
                "prompt": "Apakah matlamat utama pemantapan kemahiran ArcGIS Pro Tools kepada semua kakitangan?",
                "options": [
                    "Agar produk kerja dapat disiapkan dengan lebih cepat dan tepat.",
                    "Untuk mengurangkan bilangan komputer di seksyen.",
                    "Untuk menggantikan keperluan data lapangan sepenuhnya.",
                    "Untuk mengelakkan penggunaan pangkalan data jabatan.",
                ],
                "correctIndex": 0,
                "explanation": "Objektif kursus ialah memantapkan kemahiran ArcGIS Pro agar produk kerja lebih cepat disiapkan.",
            },
        ],
    },
    {
        "id": "spd-05",
        "code": "SPD-05",
        "title": "Kaedah Menggunakan ArcGIS Pro Tools: Setting Connection ke Database Server Jabatan",
        "category": "Latihan",
        "format": "Bersemuka",
        "date": "24.02.2027 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Pemproses dan penyemak data SPD, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Memberi pendedahan kepada pemproses dan penyemak cara membuat setting connection ke dalam "
            "Database Server Jabatan bagi mengakses data topo, geodesi, sempadan, dan data agensi luar."
        ),
        "objectives": [
            "Menetapkan sambungan pangkalan data (Database Connection) yang sah dalam ArcGIS Pro.",
            "Mengakses data topo, geodesi, data sempadan, dan data agensi luar daripada pelayan jabatan.",
            "Menyemak ketepatan data yang dihasilkan dengan lebih berkesan.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd05-m1",
                "order": 1,
                "title": "Modul 1: Tetapan Sambungan Database Server Jabatan",
                "estMinutes": 3,
                "content": (
                    "Pemproses dan penyemak memerlukan akses terus ke Database Server Jabatan melalui ArcGIS Pro "
                    "untuk membandingkan dan menyemak ketepatan data topo, data geodesi, data sempadan, serta "
                    "data agensi luar.\n\n"
                    "Pastikan alamat pelayan, nama pangkalan data, dan kelayakan akses yang diberikan oleh "
                    "pentadbir sistem digunakan dengan betul serta tidak dikongsi kepada pihak tidak berkaitan."
                ),
                "keyPoints": [
                    "Sambungan terus ke Database Server memudahkan semakan silang data topo, geodesi, dan sempadan.",
                    "Gunakan kelayakan akses rasmi bagi menjaga keselamatan pangkalan data jabatan.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd05-q1",
                "moduleTitle": "Modul 1: Tetapan Sambungan Database Server Jabatan",
                "prompt": "Apakah jenis data yang diakses daripada Database Server Jabatan dalam kursus ini?",
                "options": [
                    "Data topo, data geodesi, data sempadan, dan data agensi luar.",
                    "Data gaji kakitangan dan rekod perubatan sahaja.",
                    "Data trafik jalan raya luar negara.",
                    "Fail gambar peribadi kakitangan.",
                ],
                "correctIndex": 0,
                "explanation": "Sambungan Database Server membolehkan akses kepada data topo, geodesi, sempadan, dan agensi luar.",
            },
            {
                "id": "spd05-q2",
                "moduleTitle": "Modul 1: Tetapan Sambungan Database Server Jabatan",
                "prompt": "Siapakah yang paling memerlukan sambungan ke Database Server Jabatan ini?",
                "options": [
                    "Pemproses dan penyemak bagi menyemak ketepatan data yang dihasilkan.",
                    "Pelawat luar yang datang berurusan di kaunter.",
                    "Pihak pembekal makanan jabatan.",
                    "Tiada kaitan dengan kerja pemprosesan data.",
                ],
                "correctIndex": 0,
                "explanation": "Pemproses dan penyemak memerlukan akses tersebut untuk menyemak ketepatan data yang dihasilkan.",
            },
            {
                "id": "spd05-q3",
                "moduleTitle": "Modul 1: Tetapan Sambungan Database Server Jabatan",
                "prompt": "Apakah langkah keselamatan yang wajib dipatuhi semasa menetapkan Database Connection?",
                "options": [
                    "Menggunakan kelayakan akses rasmi dan tidak berkongsi kata laluan pelayan dengan pihak tidak berkaitan.",
                    "Menulis kata laluan pelayan pada nota pelekat di ruang awam.",
                    "Memuat naik fail sambungan (.sde) ke laman web awam.",
                    "Menggunakan rangkaian Wi-Fi awam tanpa pengesahan.",
                ],
                "correctIndex": 0,
                "explanation": "Kelayakan sambungan pelayan pangkalan data jabatan adalah maklumat sensitif yang mesti dilindungi.",
            },
        ],
    },
    {
        "id": "spd-06",
        "code": "SPD-06",
        "title": "Kaedah Membuat Mosaic daripada Foto Udara yang Telah Diimbas dalam Perisian ArcGIS Pro",
        "category": "Latihan",
        "format": "Bersemuka",
        "date": "05.04.2027 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Pegawai pemprosesan imej udara, BPT Sabah",
        "seatsTotal": 25,
        "seatsTaken": 0,
        "summary": (
            "Memberi pendedahan praktikal kepada pegawai mengenai kaedah membina dan menyelaras mosaic "
            "daripada foto udara yang telah diimbas menggunakan perisian ArcGIS Pro."
        ),
        "objectives": [
            "Memahami konsep Mosaic Dataset dalam ArcGIS Pro.",
            "Mengimport dan menggabungkan foto udara yang telah diimbas menjadi satu paparan berterusan.",
            "Menyelaras warna dan sempadan imej (seamlines) bagi menghasilkan mosaic yang kemas.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd06-m1",
                "order": 1,
                "title": "Modul 1: Pembinaan Mosaic Dataset Foto Udara",
                "estMinutes": 3,
                "content": (
                    "Foto udara yang telah diimbas terdiri daripada banyak kepingan bingkai berasingan. "
                    "Dalam ArcGIS Pro, alat Mosaic Dataset digunakan untuk menggabungkan semua bingkai "
                    "tersebut menjadi satu lapisan rujukan yang seragam dan pantas dipaparkan.\n\n"
                    "Penyelarasan seamline dan imbangan warna membantu mengurangkan perbezaan tona antara "
                    "satu foto dengan foto bersebelahan."
                ),
                "keyPoints": [
                    "Gunakan Mosaic Dataset untuk mengurus banyak kepingan foto udara imbasan.",
                    "Lakukan penyelarasan seamline dan warna bagi hasil gabungan yang seragam.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd06-q1",
                "moduleTitle": "Modul 1: Pembinaan Mosaic Dataset Foto Udara",
                "prompt": "Apakah fungsi utama pembinaan mosaic daripada foto udara yang telah diimbas?",
                "options": [
                    "Menggabungkan kepingan foto udara berasingan menjadi satu lapisan imej yang seragam.",
                    "Menghapuskan semua koordinat pada foto udara.",
                    "Menukar foto udara menjadi carta pai.",
                    "Mengira jumlah gaji kakitangan lapangan.",
                ],
                "correctIndex": 0,
                "explanation": "Mosaic menggabungkan kepingan foto udara imbasan menjadi satu paparan berterusan yang seragam.",
            },
            {
                "id": "spd06-q2",
                "moduleTitle": "Modul 1: Pembinaan Mosaic Dataset Foto Udara",
                "prompt": "Perisian manakah yang digunakan dalam kursus pembuatan mosaic ini?",
                "options": [
                    "ArcGIS Pro.",
                    "Microsoft Paint.",
                    "Notepad.",
                    "VLC Media Player.",
                ],
                "correctIndex": 0,
                "explanation": "Kursus ini menggunakan perisian ArcGIS Pro.",
            },
            {
                "id": "spd06-q3",
                "moduleTitle": "Modul 1: Pembinaan Mosaic Dataset Foto Udara",
                "prompt": "Berapakah kapasiti sasaran peserta bagi kursus pembuatan mosaic foto udara ini?",
                "options": [
                    "25 orang.",
                    "5 orang.",
                    "10 orang.",
                    "50 orang.",
                ],
                "correctIndex": 0,
                "explanation": "Seramai 25 orang peserta disasarkan mengikut perancangan kursus 2027.",
            },
        ],
    },
    {
        "id": "spd-07",
        "code": "SPD-07",
        "title": "Kaedah Menggunakan ArcGIS Pro Tools bagi Kerja Semakan Kualiti Data LiDAR dan Foto Udara",
        "category": "Latihan",
        "format": "Bersemuka",
        "date": "25.02.2027 (1 Hari)",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 7,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Kakitangan semakan kualiti data SPD, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Memberi latihan kepada semua kakitangan mengenai tatacara kerja semakan kualiti (QC) "
            "data LiDAR dan foto udara menggunakan alatan analisis dalam ArcGIS Pro."
        ),
        "objectives": [
            "Mengenal pasti kriteria kualiti data LiDAR (ketumpatan titik, klasifikasi, dan liputan).",
            "Menyemak kualiti foto udara termasuk resolusi, ketajaman, dan penjajaran georeferencing.",
            "Merekodkan penemuan semakan kualiti untuk tindakan pembetulan.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd07-m1",
                "order": 1,
                "title": "Modul 1: Semakan Kualiti Data LiDAR & Foto Udara",
                "estMinutes": 3,
                "content": (
                    "Semakan kualiti (QC) data LiDAR dalam ArcGIS Pro merangkumi pemeriksaan LAS Dataset "
                    "seperti jurang liputan (data gaps), ketumpatan titik (point density), dan ketepatan "
                    "klasifikasi tanah serta bangunan.\n\n"
                    "Bagi foto udara pula, penyemak perlu memastikan tiada litupan awan berlebihan, kabur "
                    "pergerakan, atau ralat penjajaran sebelum data disahkan untuk kegunaan pemetaan."
                ),
                "keyPoints": [
                    "Semak LAS Dataset bagi jurang liputan, ketumpatan titik, dan klasifikasi LiDAR.",
                    "Pastikan foto udara bebas daripada kabur, awan tebal, dan ralat penjajaran.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd07-q1",
                "moduleTitle": "Modul 1: Semakan Kualiti Data LiDAR & Foto Udara",
                "prompt": "Apakah antara aspek yang disemak semasa pemeriksaan kualiti data LiDAR dalam ArcGIS Pro?",
                "options": [
                    "Jurang liputan (data gaps), ketumpatan titik, dan ketepatan klasifikasi.",
                    "Warna kulit buku manual pengguna.",
                    "Bilangan klik tetikus oleh kakitangan.",
                    "Saiz skrin monitor pejabat.",
                ],
                "correctIndex": 0,
                "explanation": "Semakan kualiti LiDAR memeriksa jurang liputan, ketumpatan titik, dan ketepatan klasifikasi.",
            },
            {
                "id": "spd07-q2",
                "moduleTitle": "Modul 1: Semakan Kualiti Data LiDAR & Foto Udara",
                "prompt": "Apakah kecacatan yang perlu dikenal pasti semasa semakan kualiti foto udara?",
                "options": [
                    "Kabur pergerakan, litupan awan berlebihan, dan ralat penjajaran.",
                    "Jenis fon dalam borang kehadiran.",
                    "Kelajuan pencetak pejabat.",
                    "Jenama kamera telefon peribadi.",
                ],
                "correctIndex": 0,
                "explanation": "Foto udara mesti disemak agar bebas daripada kabur, litupan awan berlebihan, dan ralat penjajaran.",
            },
            {
                "id": "spd07-q3",
                "moduleTitle": "Modul 1: Semakan Kualiti Data LiDAR & Foto Udara",
                "prompt": "Mengapakah kerja semakan kualiti (QC) LiDAR dan foto udara wajib dijalankan sebelum pemprosesan lanjut?",
                "options": [
                    "Memastikan data memenuhi piawaian ketepatan sebelum digunakan untuk penghasilan peta.",
                    "Untuk melambatkan jadual projek jabatan.",
                    "Supaya fail dapat dipadam selepas dibuka.",
                    "Kerana ia hanya aktiviti pilihan tanpa kesan kepada produk akhir.",
                ],
                "correctIndex": 0,
                "explanation": "QC menjamin data asas tepat sebelum kerja pendigitan atau pemetaan dijalankan.",
            },
        ],
    },
    {
        "id": "spd-08",
        "code": "SPD-08",
        "title": "Tatacara Operasi Standard (SOP) Penggambaran Udara Menggunakan UAV: Permohonan Permit, Misi & Pemprosesan Data",
        "category": "Fungsian",
        "format": "Bersemuka",
        "date": "Anggaran Masa 3 Hari",
        "time": "8:30 pagi – 4:30 petang",
        "durationHours": 21,
        "location": "Seksyen Penawanan Data, BPT Sabah",
        "trainer": "Seksyen Penawanan Data (BPT Sabah)",
        "prerequisite": "Kakitangan operasi UAV Seksyen Penawanan Data, BPT Sabah",
        "seatsTotal": 21,
        "seatsTaken": 0,
        "summary": (
            "Latihan menyeluruh 3 hari mengenai Tatacara Operasi Standard (SOP) penggambaran udara "
            "menggunakan Unmanned Aerial Vehicle (UAV), merangkumi permohonan permit, misi penerbangan, dan pemprosesan data."
        ),
        "objectives": [
            "Mematuhi prosedur permohonan permit penerbangan UAV mengikut peraturan pihak berkuasa.",
            "Merancang dan melaksanakan misi penggambaran udara UAV dengan selamat.",
            "Memproses data imej UAV sehingga menghasilkan output pemetaan yang tepat.",
        ],
        "materials": [],
        "passScore": 70,
        "quizPickCount": 3,
        "modules": [
            {
                "id": "spd08-m1",
                "order": 1,
                "title": "Modul 1: Permohonan Permit & Persediaan Misi UAV",
                "estMinutes": 3,
                "content": (
                    "Sebelum sebarang misi penggambaran udara menggunakan Unmanned Aerial Vehicle (UAV) "
                    "dijalankan, permohonan permit dan kelulusan ruang udara daripada pihak berkuasa berkaitan "
                    "(seperti CAAM dan agensi keselamatan) wajib diperoleh terlebih dahulu.\n\n"
                    "Semak juga pelan penerbangan, zon larangan terbang (No-Fly Zone), keadaan cuaca, serta "
                    "keselamatan peralatan bateri dan sensor."
                ),
                "keyPoints": [
                    "Permohonan permit penerbangan UAV wajib diluluskan sebelum misi dijalankan.",
                    "Periksa zon larangan terbang, cuaca, dan senarai semak keselamatan peralatan.",
                ],
            },
            {
                "id": "spd08-m2",
                "order": 2,
                "title": "Modul 2: Pelaksanaan Misi & Pemprosesan Data UAV",
                "estMinutes": 3,
                "content": (
                    "Semasa misi penggambaran udara, pastikan pertindihan imej (overlap dan sidelap) mencukupi "
                    "serta titik kawalan bumi (GCP) direkodkan bagi ketepatan pemprosesan fotogrametri.\n\n"
                    "Selepas misi selesai, data imej disemak dan diproses untuk menghasilkan ortofoto atau "
                    "model permukaan digital mengikut SOP jabatan."
                ),
                "keyPoints": [
                    "Pastikan pertindihan imej (overlap/sidelap) dan GCP mencukupi semasa misi.",
                    "Proses data imej UAV mengikut SOP bagi menghasilkan output pemetaan yang tepat.",
                ],
            },
        ],
        "quiz": [
            {
                "id": "spd08-q1",
                "moduleTitle": "Modul 1: Permohonan Permit & Persediaan Misi UAV",
                "prompt": "Apakah perkara wajib yang perlu diperoleh sebelum melaksanakan misi penggambaran udara UAV?",
                "options": [
                    "Permohonan permit dan kelulusan ruang udara daripada pihak berkuasa berkaitan.",
                    "Sekadar makluman lisan tanpa sebarang dokumen.",
                    "Kelulusan selepas penerbangan selesai dijalankan.",
                    "Tiada permit diperlukan untuk semua kawasan.",
                ],
                "correctIndex": 0,
                "explanation": "SOP mewajibkan permohonan permit dan kelulusan ruang udara diperoleh sebelum misi UAV.",
            },
            {
                "id": "spd08-q2",
                "moduleTitle": "Modul 2: Pelaksanaan Misi & Pemprosesan Data UAV",
                "prompt": "Mengapakah pertindihan imej (overlap) dan titik kawalan bumi (GCP) penting semasa misi UAV?",
                "options": [
                    "Untuk menjamin ketepatan pemprosesan fotogrametri bagi menghasilkan ortofoto dan model permukaan.",
                    "Untuk menghabiskan kuasa bateri UAV dengan cepat.",
                    "Untuk mengelakkan penyimpanan data imej.",
                    "Untuk mengurangkan resolusi kamera.",
                ],
                "correctIndex": 0,
                "explanation": "Overlap yang mencukupi dan GCP memastikan ketepatan output pemetaan UAV.",
            },
            {
                "id": "spd08-q3",
                "moduleTitle": "Modul 1: Permohonan Permit & Persediaan Misi UAV",
                "prompt": "Berapakah anggaran tempoh pelaksanaan kursus SOP Penggambaran Udara UAV ini?",
                "options": [
                    "Anggaran masa 3 hari (21 jam latihan).",
                    "1 jam sahaja.",
                    "Setengah hari.",
                    "14 hari berturut-turut.",
                ],
                "correctIndex": 0,
                "explanation": "Mengikut jadual perancangan, kursus UAV ini dianggarkan selama 3 hari.",
            },
        ],
    },
]


def sanitize_filename(name: str) -> str:
    """Bersihkan nama fail bagi mengelakkan path traversal atau aksara tidak sah."""
    base = Path(name or "dokumen").name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]+", "_", base).strip(" .")
    return cleaned or "dokumen"


def default_data_payload() -> dict[str, Any]:
    return {
        "catalogVersion": CATALOG_VERSION,
        "courses": json.loads(json.dumps(DEFAULT_COURSES)),
        "staffDirectory": [],
        "registrations": [],
        "learningProgress": {},
        "certificates": [],
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }


def ensure_catalog_migration(data: dict[str, Any]) -> bool:
    """Kemas kini senarai kursus sekali sahaja kepada katalog rasmi Perancangan 2027 jika masih versi lama."""
    changed = False
    if data.get("catalogVersion") != CATALOG_VERSION:
        data["catalogVersion"] = CATALOG_VERSION
        data["courses"] = json.loads(json.dumps(DEFAULT_COURSES))
        changed = True
    if "staffDirectory" not in data:
        data["staffDirectory"] = []
        changed = True
    if "learningProgress" not in data:
        data["learningProgress"] = {}
        changed = True
    if "certificates" not in data:
        data["certificates"] = []
        changed = True
    return changed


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
        """Pastikan katalog & struktur data dikemas kini kepada versi semasa."""
        with self._lock:
            data = self._read_json_unlocked()
            if ensure_catalog_migration(data):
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
        else:
            existing = self._read_json_unlocked()
            if ensure_catalog_migration(existing):
                self._write_json_unlocked(existing)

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
