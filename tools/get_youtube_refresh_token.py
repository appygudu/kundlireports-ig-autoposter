#!/usr/bin/env python3
"""Get a YouTube upload refresh token locally using a Google OAuth Desktop app client.

  python3 tools/get_youtube_refresh_token.py --client-secrets client_secret.json
or set YT_CLIENT_ID and YT_CLIENT_SECRET in the environment.

Enable YouTube Data API v3 first. Store the printed refresh token as the GitHub
Actions secret YT_REFRESH_TOKEN. Uses only the standard library.
"""
import argparse
import base64
import hashlib
import json
import os
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

SCOPE = "https://www.googleapis.com/auth/youtube.upload"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--client-secrets", help="OAuth Desktop app client JSON downloaded from Google Cloud")
    ap.add_argument("--port", type=int, default=0, help="local callback port (default: any free port)")
    ap.add_argument("--manual", action="store_true", help="paste the redirected URL instead of using a local callback")
    ap.add_argument("--no-browser", action="store_true", help="print the authorization URL without opening a browser")
    args = ap.parse_args()

    client_id = os.environ.get("YT_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YT_CLIENT_SECRET", "").strip()
    if args.client_secrets:
        with open(args.client_secrets, encoding="utf-8") as f:
            config = json.load(f)
        client = config.get("installed")
        if not client:
            ap.error("client secrets file must contain a Desktop app ('installed') OAuth client")
        client_id = client.get("client_id", "")
        client_secret = client.get("client_secret", "")
    if not client_id or not client_secret:
        ap.error("provide --client-secrets or set YT_CLIENT_ID and YT_CLIENT_SECRET")

    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    result = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/":
                self.send_error(404)
                return
            query = {k: v[0] for k, v in urllib.parse.parse_qs(parsed.query).items()}
            if query.get("state") != state:
                self.send_error(400, "Invalid OAuth state")
                return
            result.update(query)
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Authorization received. You can close this window and return to the terminal.")

        def log_message(self, *args):
            pass

    server = None
    try:
        if args.manual:
            port = args.port or 8765
        else:
            server = HTTPServer(("127.0.0.1", args.port), Handler)
            port = server.server_address[1]
        redirect_uri = f"http://127.0.0.1:{port}/"
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": SCOPE,
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)
        print("Open this URL and choose the kundlireports YouTube channel:\n" + url, file=sys.stderr)
        if not args.no_browser and not args.manual:
            webbrowser.open(url)

        if args.manual:
            print("After consent, paste the full URL from the browser address bar:", file=sys.stderr)
            callback = urllib.parse.urlparse(input().strip())
            result.update({k: v[0] for k, v in urllib.parse.parse_qs(callback.query).items()})
            if result.get("state") != state:
                raise SystemExit("Invalid OAuth state.")
        else:
            server.timeout = 300
            server.handle_request()
    finally:
        if server:
            server.server_close()

    if result.get("error"):
        raise SystemExit(f"Authorization failed: {result['error']}")
    if not result.get("code"):
        raise SystemExit("No authorization code received.")

    payload = urllib.parse.urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "code": result["code"],
        "code_verifier": verifier,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri,
    }).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(
                "https://oauth2.googleapis.com/token", data=payload,
                headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60) as r:
            tokens = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Token exchange failed: HTTP {e.code} {e.read().decode(errors='replace')}") from None
    refresh = tokens.get("refresh_token")
    if not refresh:
        raise SystemExit("Google did not return a refresh token. Revoke the app's access and run this helper again.")
    print("Save this value as the GitHub Actions secret YT_REFRESH_TOKEN:", file=sys.stderr)
    print(refresh)


if __name__ == "__main__":
    main()
