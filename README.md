# WadahUkur Seksyen Penawanan Data — Portal Latihan & Bahan Kursus Dalaman

Portal web interaktif untuk kakitangan meneroka kursus dalaman, membaca modul berjejak masa (60 saat/modul), menjawab kuiz rawak berbeza susunan, memuat turun sijil penyertaan (berserta semakan QR/ID), serta Panel Admin dengan penjana kursus automatik daripada nota (`.pdf`, `.docx`, `.txt`, `.md`) dan storan **Google Drive**.

---

## 1. Menjalankan Secara Tempatan (Local)

Pastikan Python 3.10+ dipasang, kemudian jalankan:

```powershell
pip install -r requirements.txt
python server.py
```

Buka pelayar dan lawati: `http://localhost:8765`

- **Log Masuk Admin (Lalai):** `admin` / `admin123` (tukar melalui `.env` sebelum digunakan secara rasmi).
- **Log Masuk Kakitangan:** Masukkan Nama Penuh dan ID Kakitangan.

---

## 2. Panduan Deploy: GitHub → Cloud Hosting → Cloudflare (Domain DigitalPlat) → Google Drive

### Langkah A: Sediakan Google Drive
1. Di [Google Cloud Console](https://console.cloud.google.com/), aktifkan **Google Drive API**, cipta satu **Service Account**, dan muat turun fail kunci JSON (`service-account.json`).
2. Cipta satu folder dalam Google Drive anda (cth: `Portal-Latihan-WadahUkur`) dan **Share** folder tersebut kepada alamat e-mel Service Account (`...@...iam.gserviceaccount.com`) sebagai **Editor**.
3. Salin **ID Folder** daripada URL Google Drive (`https://drive.google.com/drive/folders/<ID_FOLDER>`).

### Langkah B: Push Kod ke GitHub
Fail `.gitignore` sudah dikonfigurasi supaya `.env`, `service-account.json`, dan `data/` tidak dihantar ke GitHub.

```powershell
git init
git add .
git commit -m "Portal Latihan WadahUkur Seksyen Penawanan Data"
git branch -M main
git remote add origin https://github.com/<USERNAME>/<REPO>.git
git push -u origin main
```

### Langkah C: Deploy ke Cloud Hosting (cth: Render / Railway)
1. Cipta **Web Service** baharu dan sambungkan ke repo GitHub anda (fail `render.yaml`, `Procfile`, dan `Dockerfile` sudah tersedia).
2. Masukkan **Environment Variables** berikut dalam tetapan hosting:
   - `HOST` = `0.0.0.0`
   - `ADMIN_USERNAME` = `admin`
   - `ADMIN_PASSWORD` = *(kata laluan kukuh pilihan anda)*
   - `GOOGLE_DRIVE_FOLDER_ID` = *(ID folder Google Drive anda)*
   - `GOOGLE_SERVICE_ACCOUNT_JSON` = *(tampal keseluruhan kandungan teks JSON daripada `service-account.json`)*
3. Sahkan laluan kesihatan `/health` memulangkan `{"status": "ok", "storage": "gdrive"}`.

### Langkah D: Sambung Domain DigitalPlat melalui Cloudflare
1. Pastikan domain DigitalPlat anda menggunakan nameserver **Cloudflare**.
2. Dalam dashboard **Cloudflare → DNS**, tambah rekod **CNAME**:
   - **Name:** `@` atau subdomain seperti `latihan`
   - **Target:** URL aplikasi daripada Render/Railway (cth: `wadahukur-portal-latihan.onrender.com`)
   - **Proxy status:** **Proxied** (awan oren) untuk HTTPS automatik.
3. Tambah domain tersebut dalam tetapan **Custom Domains** di Render/Railway supaya sijil SSL disahkan.
