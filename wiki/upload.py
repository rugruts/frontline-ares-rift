#!/usr/bin/env python3
"""Publish the generated wiki (wiki/out) to the FRONTLINE: Ares Rift Fandom wiki.

Needs a Fandom bot password in two environment variables:
    FANDOM_BOT_USER      e.g. EndearingOpossum504@claude
    FANDOM_BOT_PASSWORD  the bot password from Special:BotPasswords

    python3 wiki/build.py             # generate pages first
    python3 wiki/upload.py            # upload images, then pages
    python3 wiki/upload.py --pages    # pages only
    python3 wiki/upload.py --images   # images only
    python3 wiki/upload.py --only Vanta,Operators   # a few pages
    python3 wiki/upload.py --dry-run  # log in and report, change nothing

Safe to re-run: images that already exist are skipped and unchanged pages
produce no new revision. A log is written to wiki/out/upload-log.json.
"""
import argparse
import json
import os
import sys
import time

import requests

WIKI = os.environ.get("FANDOM_WIKI", "https://frontline-ares-rift.fandom.com")
API = WIKI.rstrip("/") + "/api.php"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
UA = "FrontlineWikiSync/1.0 (MediaWiki API bot for the FRONTLINE: Ares Rift wiki)"
SUMMARY = "Sync from the official FRONTLINE website data (wiki/build.py)"


class Wiki:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.csrf = None

    def call(self, method="GET", files=None, **params):
        params.setdefault("format", "json")
        params.setdefault("formatversion", "2")
        for attempt in range(8):
            try:
                if method == "GET":
                    r = self.s.get(API, params=params, timeout=90)
                else:
                    r = self.s.post(API, data=params, files=files, timeout=180)
            except requests.RequestException as e:
                wait = 2 ** attempt
                print(f"  network error ({e}); retrying in {wait}s", flush=True)
                time.sleep(wait)
                continue
            if r.status_code in (429, 502, 503, 504):
                wait = int(r.headers.get("Retry-After", 2 ** attempt))
                print(f"  HTTP {r.status_code}; retrying in {wait}s", flush=True)
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            code = (data.get("error") or {}).get("code")
            if code in ("ratelimited", "maxlag", "readonly"):
                wait = max(5, 2 ** attempt)
                print(f"  {code}; retrying in {wait}s", flush=True)
                time.sleep(wait)
                continue
            return data
        raise RuntimeError(f"giving up on {params.get('action')} after retries")

    def login(self, user, password):
        self.creds = (user, password)
        tok = self.call(action="query", meta="tokens", type="login")["query"]["tokens"]["logintoken"]
        res = self.call("POST", action="login", lgname=user, lgpassword=password, lgtoken=tok)
        if res.get("login", {}).get("result") != "Success":
            raise SystemExit(f"Login failed: {res.get('login', res)}")
        self.csrf = self.call(action="query", meta="tokens")["query"]["tokens"]["csrftoken"]
        info = self.call(action="query", meta="userinfo", uiprop="rights|groups")["query"]["userinfo"]
        return info

    def main_page(self):
        return self.call(action="query", meta="siteinfo", siprop="general")["query"]["general"]["mainpage"]

    def existing_files(self, names):
        have = set()
        names = list(names)
        for i in range(0, len(names), 50):
            batch = names[i:i + 50]
            res = self.call(action="query", titles="|".join("File:" + n for n in batch), prop="imageinfo")
            for p in res["query"].get("pages", []):
                if not p.get("missing") and p.get("imageinfo"):
                    have.add(p["title"].split(":", 1)[1])
        # MediaWiki normalises "_" and first-letter case; compare loosely
        norm = {h.replace("_", " ").lower() for h in have}
        return {n for n in names if n.replace("_", " ").lower() in norm}

    def edit(self, title, text):
        extra = {"contentmodel": "sanitized-css"} if title.endswith(".css") and title.startswith("Template:") else {}
        res = self.call("POST", action="edit", title=title, text=text, summary=SUMMARY, bot="1",
                        token=self.csrf, **extra)
        if (res.get("error") or {}).get("code") in ("badtoken", "assertuserfailed", "notloggedin"):
            self.login(*self.creds)  # session expired (e.g. bot password changed): log in again once
            res = self.call("POST", action="edit", title=title, text=text, summary=SUMMARY, bot="1",
                            token=self.csrf, **extra)
        return res

    def upload(self, name, content, comment):
        files = {"file": (name, content, "application/octet-stream")}
        return self.call("POST", files=files, action="upload", filename=name, comment=comment,
                         text=f"{comment}\n\n[[Category:Images from the official site]]",
                         ignorewarnings="1", token=self.csrf)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", action="store_true", help="upload pages only")
    ap.add_argument("--images", action="store_true", help="upload images only")
    ap.add_argument("--only", help="comma-separated page titles to upload")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--delay", type=float, default=0.4, help="seconds between writes")
    args = ap.parse_args()
    do_images = args.images or not args.pages
    do_pages = args.pages or not args.images

    user, pw = os.environ.get("FANDOM_BOT_USER"), os.environ.get("FANDOM_BOT_PASSWORD")
    if not user or not pw:
        raise SystemExit("Set FANDOM_BOT_USER and FANDOM_BOT_PASSWORD (see wiki/README.md).")
    with open(os.path.join(OUT, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)

    w = Wiki()
    info = w.login(user, pw)
    print(f"Logged in to {WIKI} as {info['name']} (groups: {', '.join(info.get('groups', []))})")
    can_interface = "editinterface" in info.get("rights", []) or "editsitejs" in info.get("rights", [])
    log = {"images": {}, "pages": {}}

    if do_images and not args.only:
        imgs = manifest["images"]
        have = w.existing_files(imgs)
        todo = [n for n in imgs if n not in have]
        print(f"Images: {len(imgs)} total, {len(have)} already on the wiki, {len(todo)} to upload")
        for i, name in enumerate(todo, 1):
            url = imgs[name]
            if args.dry_run:
                continue
            try:
                r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
                r.raise_for_status()
                res = w.upload(name, r.content, f"From the official FRONTLINE website: {url}")
                ok = res.get("upload", {}).get("result") == "Success"
                log["images"][name] = "ok" if ok else res.get("error", res)
                if not ok:
                    print(f"  ! {name}: {res.get('error', res)}")
            except Exception as e:  # keep going; report at the end
                log["images"][name] = str(e)
                print(f"  ! {name}: {e}")
            if i % 25 == 0:
                print(f"  {i}/{len(todo)} images", flush=True)
            time.sleep(args.delay)

    if do_pages:
        main_title = w.main_page()
        titles = list(manifest["pages"])
        if args.only:
            wanted = {t.strip() for t in args.only.split(",")}
            titles = [t for t in titles if t in wanted]
        # templates first so pages render right away
        titles.sort(key=lambda t: (not t.endswith(".css"), not t.startswith("Template:"), t == "Main Page", t))
        print(f"Pages: {len(titles)} to sync (main page is '{main_title}')")
        for title in titles:
            with open(os.path.join(OUT, "pages", manifest["pages"][title]), encoding="utf-8") as f:
                text = f.read()
            target = main_title if title == "Main Page" else title
            if target.startswith("MediaWiki:") and not can_interface:
                log["pages"][target] = "skipped: bot lacks 'Edit the MediaWiki namespace' right"
                print(f"  - {target}: skipped (bot password needs the 'Edit the MediaWiki namespace and sitewide/user JSON' grant)")
                continue
            if args.dry_run:
                continue
            res = w.edit(target, text)
            e = res.get("edit", {})
            if e.get("result") == "Success":
                state = "unchanged" if e.get("nochange") else ("created" if e.get("new") else "updated")
                log["pages"][target] = state
                print(f"  {state:9} {target}", flush=True)
            else:
                log["pages"][target] = res.get("error", res)
                print(f"  ! {target}: {res.get('error', res)}")
            time.sleep(args.delay)

    with open(os.path.join(OUT, "upload-log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1, ensure_ascii=False, default=str)
    failed = [k for sec in log.values() for k, v in sec.items() if v not in ("ok", "created", "updated", "unchanged")]
    print(f"Done. {len(failed)} problem(s). Log: wiki/out/upload-log.json")
    print(f"Wiki: {WIKI}/wiki/{w.main_page().replace(' ', '_')}")
    sys.exit(1 if failed and not all(str(log['pages'].get(k, '')).startswith('skipped') for k in failed) else 0)


if __name__ == "__main__":
    main()
