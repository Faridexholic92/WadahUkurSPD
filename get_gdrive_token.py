"""
Skrip sekali sahaja untuk mendapatkan GOOGLE_OAUTH_REFRESH_TOKEN bagi akaun Google Drive peribadi.
Jalankan di PowerShell komputer anda:
    python get_gdrive_token.py
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

REDIRECT_PORT = 8899
REDIRECT_URI = f"http://localhost:{REDIRECT_PORT}/callback"
SCOPE = "https://www.googleapis.com/auth/drive"


def main() -> None:
    print("=== Penjana Refresh Token Google Drive (Untuk Akaun Gmail Peribadi) ===\n")
    client_id = input("Masukkan GOOGLE_OAUTH_CLIENT_ID: ").strip()
    client_secret = input("Masukkan GOOGLE_OAUTH_CLIENT_SECRET: ").strip()
    if not client_id or not client_secret:
        print("Client ID dan Client Secret diperlukan.")
        return

    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": SCOPE,
            "access_type": "offline",
            "prompt": "consent",
        }
    )

    code_holder = {"code": None, "error": None}

    class CallbackHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return
            qs = urllib.parse.parse_qs(parsed.query)
            code_holder["code"] = (qs.get("code") or [None])[0]
            code_holder["error"] = (qs.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(
                b"<h2>Berjaya!</h2><p>Anda boleh tutup tab ini dan kembali ke terminal PowerShell.</p>"
            )

    server = HTTPServer(("127.0.0.1", REDIRECT_PORT), CallbackHandler)
    print("\nMembuka pelayar untuk log masuk Google...")
    webbrowser.open(auth_url)
    server.handle_request()
    server.server_close()

    if code_holder["error"] or not code_holder["code"]:
        print(f"Gagal mendapatkan kebenaran: {code_holder['error']}")
        return

    token_data = urllib.parse.urlencode(
        {
            "code": code_holder["code"],
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": REDIRECT_URI,
            "grant_type": "authorization_code",
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=token_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    refresh_token = payload.get("refresh_token")
    if not refresh_token:
        print("Refresh token tidak dipulangkan. Cuba lagi dan pastikan anda klik Allow/Benarkan.")
        return

    print("\n=== BERJAYA! Tampal 3 nilai ini ke Render -> Environment ===\n")
    print(f"GOOGLE_OAUTH_CLIENT_ID={client_id}")
    print(f"GOOGLE_OAUTH_CLIENT_SECRET={client_secret}")
    print(f"GOOGLE_OAUTH_REFRESH_TOKEN={refresh_token}")
    print("\n(Nota: Anda boleh buang GOOGLE_SERVICE_ACCOUNT_JSON di Render selepas ini.)")


if __name__ == "__main__":
    main()
