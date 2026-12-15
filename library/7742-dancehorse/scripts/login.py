#!/usr/bin/env python3
"""DanceHorse AI CLI Login — authenticate and save API key locally.

Usage:
    python login.py                    # OAuth browser login (default: GitHub)
    python login.py --provider google  # OAuth browser login with Google
    python login.py --password         # username/password login (no browser)
"""

import argparse
import json
import os
import subprocess
import sys
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

API_BASE = "https://api.dancehorse.ai"
CONFIG_FILE = ".dancehorse.json"


class CallbackHandler(BaseHTTPRequestHandler):
    result = None

    def do_GET(self):
        query = parse_qs(urlparse(self.path).query)
        api_key = query.get("api_key", [None])[0]

        if api_key:
            CallbackHandler.result = api_key
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"""
                <html><body style="font-family:sans-serif;text-align:center;padding:4em">
                <h2>&#10004; Login successful!</h2>
                <p>You can close this tab and return to your terminal.</p>
                </body></html>
            """)
        else:
            self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<html><body><h2>Login failed</h2></body></html>")

    def log_message(self, format, *args):
        pass


def oauth_login(provider="github"):
    server = HTTPServer(("127.0.0.1", 0), CallbackHandler)
    port = server.server_address[1]
    CallbackHandler.result = None

    url = f"{API_BASE}/api/auth/cli-login?port={port}&provider={provider}"
    print(f"Opening browser for {provider} login...")
    webbrowser.open(url)

    print(f"Waiting for callback on port {port}...")
    timeout = 120
    server.timeout = timeout
    server.handle_request()

    if CallbackHandler.result:
        save_key(CallbackHandler.result)
        print(f"\nKey saved to {CONFIG_FILE}")
    else:
        print("\nLogin failed or timed out.", file=sys.stderr)
        sys.exit(1)


def password_login(username, password):
    data = json.dumps({"username": username, "password": password})
    try:
        result = subprocess.run(
            ["curl", "-sS", "-X", "POST",
             f"{API_BASE}/api/auth/login-password",
             "-H", "Content-Type: application/json",
             "-d", data],
            capture_output=True, text=True, timeout=15,
        )
        resp = json.loads(result.stdout)
        if result.returncode != 0:
            print(f"Request failed: {result.stderr}", file=sys.stderr)
            sys.exit(1)
        if "detail" in resp:
            print(f"Login failed: {resp['detail']}", file=sys.stderr)
            sys.exit(1)
        api_key = resp.get("api_key")
        if api_key:
            save_key(api_key)
            print(f"\nKey saved to {CONFIG_FILE}")
        else:
            print("No API key in response.", file=sys.stderr)
            sys.exit(1)
    except json.JSONDecodeError:
        print(f"Invalid response: {result.stdout}", file=sys.stderr)
        sys.exit(1)


def save_key(api_key):
    config = {}
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            config = json.load(f)
    config["api_key"] = api_key
    config["base_url"] = API_BASE
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")


def choose_provider():
    print("Login method:")
    print("  1) GitHub")
    print("  2) Google")
    print("  3) Username / Password")
    choice = input("Choose [1-3]: ").strip()
    return {"1": "github", "2": "google", "3": "password"}.get(choice)


def main():
    parser = argparse.ArgumentParser(description="DanceHorse AI CLI Login")
    parser.add_argument("--provider", choices=["github", "google"],
                        help="Skip menu, go directly to this OAuth provider")
    parser.add_argument("--password", action="store_true",
                        help="Skip menu, use username/password login")
    args = parser.parse_args()

    if args.password:
        provider = "password"
    elif args.provider:
        provider = args.provider
    else:
        provider = choose_provider()
        if not provider:
            print("Invalid choice.", file=sys.stderr)
            sys.exit(1)

    if provider == "password":
        username = input("Username: ")
        password = input("Password: ")
        password_login(username, password)
    else:
        oauth_login(provider)


if __name__ == "__main__":
    main()
