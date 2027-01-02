#!/usr/bin/env python3
"""Upload published kundlireports Reels to YouTube Shorts (YouTube Data API v3).

Offline metadata preview:
  python3 scripts/youtube_upload.py --dry-run
  python3 scripts/youtube_upload.py --slug hindi-365-day-015 deepdive-day-008 en-day-007 --dry-run
Daily:
  python3 scripts/youtube_upload.py --slug <marker-name> --video <mp4> --caption-file <txt> --daily --commit
Backfill:
  python3 scripts/youtube_upload.py --backfill --limit 3 [--dry-run] [--commit]

Slugs are the Instagram marker filenames, which are unique across all series.
"""
import argparse
import datetime as dt
import functools
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTED = ROOT / "posted"
YT_POSTED = POSTED / "youtube"
REPO = (os.environ.get("GITHUB_REPOSITORY") or "appygudu/kundlireports-ig-autoposter").strip()
DISCLAIMER = ("Astrology and numerology are traditional systems for guidance and self-reflection; "
              "they are not scientifically validated and no outcome is guaranteed.")
AI_DISCLOSURE = "This video is AI-generated."
PENDING_RELEASE = "youtube-pending"
DEFAULT_SAMPLES = ["hindi-365-day-015", "deepdive-day-008", "en-day-007"]
TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
CHUNK = 8 * 1024 * 1024
QUOTA_REASONS = {"quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded",
                 "rateLimitExceeded", "userRateLimitExceeded"}
SECRETS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "IG_ACCESS_TOKEN", "GH_TOKEN", "GITHUB_TOKEN")


class QuotaError(Exception):
    pass


class APIError(Exception):
    def __init__(self, status, body):
        self.status = status
        self.body = body
        self.reasons = set()
        try:
            err = json.loads(body).get("error", {})
            if isinstance(err, dict):
                for item in err.get("errors", []) + err.get("details", []):
                    if isinstance(item, dict) and item.get("reason"):
                        self.reasons.add(item["reason"])
                if err.get("status"):
                    self.reasons.add(err["status"])
        except (ValueError, AttributeError, TypeError):
            if isinstance(body, str):
                self.reasons.update(r for r in QUOTA_REASONS if r in body)
        super().__init__(f"HTTP {status}: {redact(body)[:600]}")


def redact(text):
    text = str(text)
    for key in SECRETS:
        value = os.environ.get(key, "").strip()
        if value:
            text = text.replace(value, "***")
    return text


def warn(text):
    print(f"::warning::{redact(text)}", file=sys.stderr, flush=True)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def normalize_slug(slug):
    slug = slug.strip()
    if slug.startswith("posted/"):
        slug = slug[len("posted/"):]
    if slug.endswith(".json"):
        slug = slug[:-5]
    slug = Path(slug).name
    if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
        raise ValueError(f"invalid slug: {slug!r}")
    return slug


def records():
    paths = list(POSTED.glob("*.json")) + list((POSTED / "deepdive").glob("*.json")) + list((POSTED / "english").glob("*.json"))
    result = []
    for path in paths:
        data = read_json(path)
        if data.get("media_id") or data.get("permalink") or data.get("posted_at_utc"):
            result.append((path, data))
    return sorted(result, key=lambda x: (x[1].get("posted_at_utc", ""), x[0].stem))


def get_record(slug):
    slug = normalize_slug(slug)
    for path, data in records():
        if path.stem == slug:
            return path, data
    raise ValueError(f"no published Instagram marker for {slug}")


def language(path, data):
    if path.parent.name == "english":
        return "en"
    if path.parent.name == "deepdive":
        return "hi"
    voice = data.get("voice", "")
    if voice.startswith("hi") or path.stem.startswith(("hindi-",)):
        return "hi"
    if voice.startswith("en") or re.fullmatch(r"day-\d+", path.stem):
        return "en"
    return "hi"


@functools.lru_cache(maxsize=None)
def dataset(name):
    return {ep["day"]: ep for ep in read_json(ROOT / "data" / name)}


def episode(path, data):
    if path.parent.name == "english":
        return dataset("deepdive_365_en.json").get(data.get("day"), {})
    if path.parent.name == "deepdive":
        return dataset("deepdive_365_hi.json").get(data.get("day"), {})
    if language(path, data) == "en":
        return dataset("reels_365.json").get(data.get("day"), {})
    return dataset("reels_365_hi.json").get(data.get("episode_id") or data.get("day"), {})


def fallback_caption(path, data):
    ep = episode(path, data)
    return data.get("caption") or ep.get("caption_ig") or ep.get("caption") or data.get("hook") or ""


def metadata(path, data, caption):
    lang = language(path, data)
    ep = episode(path, data)
    caption = (caption or fallback_caption(path, data)).replace("\r\n", "\n").strip()
    caption = re.sub(r"[<>]", "", caption)
    hook = next((line.strip() for line in caption.splitlines()
                 if line.strip() and not line.strip().startswith("#")), "")
    hook = re.sub(r"(?<!\S)#[^\s#]+", "", hook)
    hook = re.sub(r"\s+", " ", hook).strip()
    if not hook:
        hook = str(data.get("hook") or data.get("title_hi") or data.get("topic_hi") or data.get("topic_en")
                   or ep.get(f"hook_{lang}") or ep.get("hook") or "Kundli Reports")
        hook = re.sub(r"[<>]", "", hook).strip()
    suffix = " #Shorts"
    maximum = 100 - len(suffix)
    if len(hook) > maximum:
        cut = hook[:maximum - 1]
        if " " in cut and cut.rfind(" ") >= maximum // 2:
            cut = cut[:cut.rfind(" ")]
        hook = cut.rstrip(" ,;:-") + "…"
    title = hook + suffix

    description = caption
    description = re.sub(r"\s*\((?:link in bio|लिंक बायो में|बायो में लिंक)\)", "", description, flags=re.I)
    description = re.sub(r"\blink in bio\s*[·|:-]?\s*", "", description, flags=re.I)
    description = description.replace("(लिंक बायो में)", "").replace("लिंक बायो में", "")
    description = re.sub(r"(kundlireports\.com)/hi(?:/|(?=[^\w-]|$))", r"\1/", description, flags=re.I)
    description = re.sub(r"[ \t]+\n", "\n", description)
    description = re.sub(r"\n{3,}", "\n\n", description).strip()

    footer = []
    if "kundlireports.com" not in description:
        footer.append("https://kundlireports.com")
    if DISCLAIMER not in description.splitlines():
        footer.append(DISCLAIMER)
    if AI_DISCLOSURE not in description.splitlines():
        footer.append(AI_DISCLOSURE)
    if not re.search(r"(?i)(?<!\w)#shorts(?!\w)", description):
        footer.append("#Shorts")
    tail = "\n".join(footer)
    reserve = len(("\n\n" + tail).encode("utf-8")) if tail else 0
    if len(description.encode("utf-8")) + reserve > 5000:
        body = description.encode("utf-8")[:5000 - reserve].decode("utf-8", errors="ignore")
        description = body.rsplit("\n", 1)[0].rstrip() if "\n" in body else body.rstrip()
    description = description + ("\n\n" + tail if tail and description else tail)

    privacy = (os.environ.get("YT_PRIVACY") or "public").strip().lower() or "public"
    if privacy not in ("public", "private", "unlisted"):
        raise ValueError("YT_PRIVACY must be public, private or unlisted")
    return {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "27",
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
            "tags": ["Shorts", "KundliReports", "VedicAstrology", "Jyotish"],
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
        },
    }


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlparse(req.full_url).netloc != urllib.parse.urlparse(newurl).netloc:
            for key in list(new.headers):
                if key.lower() == "authorization":
                    del new.headers[key]
            for key in list(new.unredirected_hdrs):
                if key.lower() == "authorization":
                    del new.unredirected_hdrs[key]
        return new


OPENER = urllib.request.build_opener(SafeRedirect())


def request(method, url, data=None, headers=None, timeout=120):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with OPENER.open(req, timeout=timeout) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code == 308 and method == "PUT":
            return 308, e.headers, body.encode()
        raise APIError(e.code, body) from None


def download(url, dest, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with OPENER.open(req, timeout=120) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"download failed: HTTP {e.code} from {urllib.parse.urlparse(url).netloc}") from None


def gh(*args):
    p = subprocess.run(["gh", *args], cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(redact(p.stderr.strip() or p.stdout.strip() or "gh command failed"))
    return p.stdout


def gh_list(endpoint, key=None):
    expr = f".{key}[]" if key else ".[]"
    out = gh("api", "--paginate", endpoint, "--jq", expr)
    return [json.loads(line) for line in out.splitlines() if line.strip()]


def gh_headers(binary=False):
    token = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or "").strip()
    headers = {"Accept": "application/octet-stream" if binary else "application/vnd.github+json",
               "User-Agent": "kundlireports-youtube"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def parse_time(value):
    if not value:
        return None
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


class Sources:
    def __init__(self):
        self._releases = None
        self._artifacts = None
        self._auth_checked = False
        self._render_ready = False
        self._ig = {}

    def releases(self):
        if self._releases is None:
            self._releases = gh_list(f"repos/{REPO}/releases?per_page=100")
        return self._releases

    def artifacts(self):
        if self._artifacts is None:
            self._artifacts = gh_list(f"repos/{REPO}/actions/artifacts?per_page=100", "artifacts")
        return self._artifacts

    def auth(self):
        if not self._auth_checked:
            self._auth_checked = True
            if not (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")):
                try:
                    token = gh("auth", "token").strip()
                    if token:
                        os.environ["GH_TOKEN"] = token
                except Exception:
                    pass

    def instagram(self, data):
        mid = str(data.get("media_id") or "")
        token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
        if not mid or not token:
            return {}
        if mid not in self._ig:
            self._ig[mid] = {}
            base = (os.environ.get("IG_API_BASE") or "https://graph.facebook.com/v21.0").strip().rstrip("/")
            headers = {"Authorization": f"Bearer {token}"}
            for fields in ("media_url,caption", "caption"):
                try:
                    _, _, body = request("GET", f"{base}/{urllib.parse.quote(mid)}?fields={fields}", headers=headers, timeout=30)
                    self._ig[mid] = json.loads(body)
                    break
                except Exception as e:
                    warn(f"Instagram read for {mid} ({fields}) failed: {e}")
        return self._ig[mid]

    def candidates(self, path, data, online=True):
        slug = path.stem
        result = []
        for key in ("video_path", "video", "path"):
            value = data.get(key)
            if isinstance(value, str) and value.lower().endswith(".mp4"):
                local = Path(value)
                if not local.is_absolute():
                    local = ROOT / local
                if local.is_file():
                    result.append({"kind": "local", "label": f"local:{local.name}", "path": local})

        url = data.get("video_url") or data.get("video") or ""
        assets = {}
        for release in self.releases():
            for asset in release.get("assets", []):
                assets[(release["tag_name"], asset["name"])] = asset

        def add_asset(tag, name, label=None):
            asset = assets.get((tag, name))
            if not asset:
                return
            if any(c.get("asset", {}).get("id") == asset["id"] for c in result):
                return
            if name.endswith("-reel.mp4"):
                caption_name = name[:-len("-reel.mp4")] + "-caption.txt"
            elif name == "reel.mp4":
                caption_name = "caption.txt"
            else:
                caption_name = str(Path(name).with_suffix(".txt"))
            result.append({"kind": "release", "label": label or f"release:{tag}/{name}",
                           "asset": asset, "caption_asset": assets.get((tag, caption_name))})

        if isinstance(url, str) and url:
            m = re.search(r"/releases/download/([^/]+)/([^/?#]+)", url)
            if m:
                add_asset(urllib.parse.unquote(m.group(1)), urllib.parse.unquote(m.group(2)))
        add_asset(PENDING_RELEASE, f"{slug}-reel.mp4")
        add_asset(slug, f"{slug}.mp4")
        for tag, name in assets:
            if name in (f"{slug}.mp4", f"{slug}-reel.mp4"):
                add_asset(tag, name)

        day = data.get("day")
        if path.parent.name == "deepdive":
            artifact_name = f"deepdive-day-{day}"
        elif path.parent.name == "english":
            artifact_name = f"english-day-{day}"
        else:
            artifact_name = slug
        now = dt.datetime.now(dt.timezone.utc)
        posted = parse_time(data.get("posted_at_utc"))
        run_match = re.search(r"/tmp-[^/]+-(\d+)/", url) if isinstance(url, str) else None
        matching = []
        for art in self.artifacts():
            if art.get("name") != artifact_name or art.get("expired"):
                continue
            expires = parse_time(art.get("expires_at"))
            if expires and expires <= now:
                continue
            branch = (art.get("workflow_run") or {}).get("head_branch")
            if branch and branch != "main":
                continue
            created = parse_time(art.get("created_at"))
            exact = bool(run_match and str((art.get("workflow_run") or {}).get("id")) == run_match.group(1))
            if posted and created and created > posted + dt.timedelta(minutes=2) and not exact:
                continue
            matching.append((exact, art.get("created_at", ""), art))
        matching.sort(key=lambda x: (x[0], x[1]), reverse=True)
        for _, _, art in matching:
            result.append({"kind": "artifact", "label": f"artifact:{art['name']} (id {art['id']})", "artifact": art})

        if isinstance(url, str) and url.startswith("https://") and "/releases/download/" not in url:
            result.append({"kind": "url", "label": "marker video URL", "url": url})
        if data.get("media_id") and os.environ.get("IG_ACCESS_TOKEN", "").strip():
            result.append({"kind": "instagram", "label": "Instagram media (read-only fallback)"})
        if run_renderer_available(path, data):
            result.append({"kind": "render", "label": "re-render from saved episode (last fallback)"})
        return result

    def fetch(self, source, path, data, tmp):
        slug = path.stem
        video = tmp / "reel.mp4"
        caption = ""
        kind = source["kind"]
        if kind == "local":
            shutil.copyfile(source["path"], video)
            cap = source["path"].with_name("caption.txt")
            if cap.is_file():
                caption = cap.read_text(encoding="utf-8")
        elif kind == "release":
            self.auth()
            download(source["asset"]["url"], video, gh_headers(True))
            if source.get("caption_asset"):
                cap = tmp / "caption.txt"
                download(source["caption_asset"]["url"], cap, gh_headers(True))
                caption = cap.read_text(encoding="utf-8")
        elif kind == "artifact":
            self.auth()
            archive = tmp / "artifact.zip"
            download(f"https://api.github.com/repos/{REPO}/actions/artifacts/{source['artifact']['id']}/zip",
                     archive, gh_headers())
            with zipfile.ZipFile(archive) as z:
                names = z.namelist()
                vn = next((n for n in names if Path(n).name == "reel.mp4"), None)
                if not vn:
                    raise RuntimeError("artifact contains no reel.mp4")
                with z.open(vn) as src, open(video, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                cn = next((n for n in names if Path(n).name == "caption.txt"), None)
                if cn:
                    caption = z.read(cn).decode("utf-8")
            archive.unlink(missing_ok=True)
        elif kind == "url":
            download(source["url"], video)
        elif kind == "instagram":
            info = self.instagram(data)
            if not info.get("media_url"):
                raise RuntimeError("Instagram did not return a media URL")
            download(info["media_url"], video)
            caption = info.get("caption") or ""
        elif kind == "render":
            info = self.instagram(data)
            caption = info.get("caption") or fallback_caption(path, data)
            self.prepare_render()
            out = tmp / "render"
            day = int(data["day"])
            if path.parent.name == "english":
                cmd = ["scripts/render_english_reel.py", "--day", str(day)]
            elif path.parent.name == "deepdive":
                cmd = ["scripts/render_deepdive_hi.py", "--day", str(day)]
            elif language(path, data) == "en":
                cmd = ["scripts/render_reel.py", "--day", str(day)]
            else:
                cmd = ["scripts/render_reel_hi.py", "--day", str(day),
                       "--episode-id", str(data.get("episode_id") or day)]
                for key in ("hook_style", "visual_preset", "caption_style", "cta_variant", "hashtag_set"):
                    if data.get(key):
                        cmd += ["--" + key.replace("_", "-"), str(data[key])]
            warn(f"{slug}: original video unavailable; re-rendering the saved episode")
            env = dict(os.environ, X264_PRESET="veryfast")
            for key in SECRETS:
                env.pop(key, None)
            subprocess.run([sys.executable, *cmd, "--out", str(out)], cwd=ROOT, env=env, check=True, timeout=1800)
            shutil.copyfile(out / "reel.mp4", video)
            if not caption and (out / "caption.txt").is_file():
                caption = (out / "caption.txt").read_text(encoding="utf-8")
        validate_video(video)
        if not caption.strip() and kind != "render":
            if kind != "instagram":
                # Prefer the original Instagram caption when the archive has no caption.
                caption = self.instagram(data).get("caption") or ""
        return video, caption.strip() or fallback_caption(path, data)

    def prepare_render(self):
        if self._render_ready:
            return
        if os.environ.get("GITHUB_ACTIONS") == "true":
            if not shutil.which("ffmpeg"):
                subprocess.run(["sudo", "apt-get", "update", "-qq"], check=True)
                subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "ffmpeg", "libraqm0", "libfribidi0"], check=True)
            else:
                subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "libraqm0", "libfribidi0"], check=False)
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"], cwd=ROOT, check=True)
        self._render_ready = True


def run_renderer_available(path, data):
    if not isinstance(data.get("day"), int):
        return False
    if path.parent.name in ("english", "deepdive"):
        return bool(episode(path, data))
    if language(path, data) == "en":
        return bool(episode(path, data))
    return data.get("source") == "render_hi" and bool(episode(path, data))


def validate_video(video):
    video = Path(video)
    with open(video, "rb") as f:
        header = f.read(12)
    if header[4:8] != b"ftyp":
        raise RuntimeError(f"{video.name} is not an MP4")
    if shutil.which("ffprobe"):
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height:format=duration", "-of", "json", str(video)],
                           capture_output=True, text=True, check=True)
        info = json.loads(p.stdout)
        stream = (info.get("streams") or [{}])[0]
        duration = float((info.get("format") or {}).get("duration") or 0)
        width, height = stream.get("width", 0), stream.get("height", 0)
        if not duration or duration > 180 or not width or height < width:
            raise RuntimeError(f"video is not eligible as a vertical Short ({width}x{height}, {duration:.1f}s)")


class YouTube:
    def __init__(self):
        self.token = None

    def authenticate(self):
        missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k, "").strip()]
        if missing:
            raise RuntimeError("missing environment variables: " + ", ".join(missing))
        payload = urllib.parse.urlencode({
            "client_id": os.environ["YT_CLIENT_ID"].strip(),
            "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
            "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(),
            "grant_type": "refresh_token",
        }).encode()
        _, _, body = request("POST", TOKEN_URL, payload, {"Content-Type": "application/x-www-form-urlencoded"})
        self.token = json.loads(body)["access_token"]

    def call(self, method, url, data=None, headers=None):
        refreshed = False
        while True:
            if not self.token:
                self.authenticate()
            h = dict(headers or {})
            h["Authorization"] = f"Bearer {self.token}"
            try:
                return request(method, url, data, h)
            except APIError as e:
                if e.reasons & QUOTA_REASONS or e.status == 429:
                    raise QuotaError(str(e)) from None
                if e.status == 401 and not refreshed:
                    self.token = None
                    refreshed = True
                    continue
                raise

    def upload(self, video, meta):
        size = Path(video).stat().st_size
        body = json.loads(json.dumps(meta))
        headers = {
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(size),
            "X-Upload-Content-Type": "video/mp4",
        }
        try:
            _, response_headers, _ = self.call("POST", UPLOAD_URL, json.dumps(body, ensure_ascii=False).encode(), headers)
        except APIError as e:
            if e.status == 400 and "containsSyntheticMedia" in e.body:
                warn("YouTube API does not accept containsSyntheticMedia; retrying without that field")
                body["status"].pop("containsSyntheticMedia", None)
                _, response_headers, _ = self.call("POST", UPLOAD_URL, json.dumps(body, ensure_ascii=False).encode(), headers)
            else:
                raise
        session = response_headers.get("Location")
        if not session:
            raise RuntimeError("YouTube did not return a resumable upload URL")

        offset = 0
        failures = 0
        check_status = False
        with open(video, "rb") as f:
            while True:
                try:
                    if check_status:
                        status, h, content = self.call("PUT", session, b"", {
                            "Content-Length": "0", "Content-Range": f"bytes */{size}"})
                    else:
                        f.seek(offset)
                        chunk = f.read(CHUNK)
                        end = offset + len(chunk) - 1
                        status, h, content = self.call("PUT", session, chunk, {
                            "Content-Type": "video/mp4",
                            "Content-Length": str(len(chunk)),
                            "Content-Range": f"bytes {offset}-{end}/{size}",
                        })
                except APIError as e:
                    if e.status not in (500, 502, 503, 504):
                        raise
                    failures += 1
                    if failures > 5:
                        raise
                    time.sleep(min(32, 2 ** failures))
                    check_status = True
                    continue
                except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                    failures += 1
                    if failures > 5:
                        raise
                    time.sleep(min(32, 2 ** failures))
                    check_status = True
                    continue

                if status in (200, 201):
                    result = json.loads(content)
                    if not result.get("id"):
                        raise RuntimeError("YouTube response contained no video id")
                    return result
                if status != 308:
                    raise RuntimeError(f"unexpected YouTube upload status {status}")
                received = h.get("Range")
                new_offset = int(received.rsplit("-", 1)[1]) + 1 if received else 0
                if new_offset > offset:
                    failures = 0
                elif not check_status:
                    failures += 1
                    if failures > 5:
                        raise RuntimeError("YouTube upload made no progress")
                offset = new_offset
                check_status = offset >= size
                if check_status:
                    failures += 1
                    if failures > 5:
                        raise RuntimeError("YouTube did not finalize the upload")
                    time.sleep(min(32, 2 ** failures))


def git(*args, check=True):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError(redact(f"git {' '.join(args)} failed: {p.stderr.strip()}"))
    return p


def already_posted(slug, remote=False):
    marker = YT_POSTED / f"{slug}.json"
    if marker.exists():
        return True
    if remote:
        git("fetch", "-q", "origin", "main")
        return git("cat-file", "-e", f"origin/main:posted/youtube/{slug}.json", check=False).returncode == 0
    return False


def write_marker(path, data, meta, result, source):
    YT_POSTED.mkdir(parents=True, exist_ok=True)
    vid = result["id"]
    marker = YT_POSTED / f"{path.stem}.json"
    info = {
        "slug": path.stem,
        "instagram_marker": str(path.relative_to(ROOT)),
        "video_id": vid,
        "url": f"https://www.youtube.com/shorts/{vid}",
        "title": meta["snippet"]["title"],
        "language": meta["snippet"]["defaultLanguage"],
        "privacy": (result.get("status") or {}).get("privacyStatus", meta["status"]["privacyStatus"]),
        "source": source,
        "uploaded_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    marker.write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Uploaded {path.stem}: {info['url']}", flush=True)
    return marker


def commit_markers():
    if not YT_POSTED.exists():
        return
    git("config", "user.name", "kundlireports-bot")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    git("add", "posted/youtube")
    changed = git("diff", "--cached", "--quiet", "--", "posted/youtube", check=False).returncode != 0
    if changed:
        changed_files = git("diff", "--cached", "--name-only", "--", "posted/youtube").stdout.splitlines()
        names = [Path(p).stem for p in changed_files]
        message = "Posted YouTube " + ", ".join(names)
        if len(changed_files) == 1 and (ROOT / changed_files[0]).exists():
            message += ": " + read_json(ROOT / changed_files[0]).get("url", "")
        git("commit", "-m", message, "--", "posted/youtube")
    last = None
    for attempt in range(4):
        try:
            git("pull", "--rebase", "-q", "origin", "main")
            ahead = int(git("rev-list", "--count", "origin/main..HEAD").stdout.strip())
            if ahead:
                git("push", "origin", "HEAD:main")
            return
        except RuntimeError as e:
            last = e
            git("rebase", "--abort", check=False)
            time.sleep(2 ** (attempt + 1))
    raise last


def save_pending(slug, video, caption):
    """Keep a failed daily upload available after the seven-day Actions artifact expires."""
    try:
        with tempfile.TemporaryDirectory(prefix="yt-pending-") as t:
            v = Path(t) / f"{slug}-reel.mp4"
            c = Path(t) / f"{slug}-caption.txt"
            shutil.copyfile(video, v)
            c.write_text(caption.strip() + "\n", encoding="utf-8")
            exists = subprocess.run(["gh", "release", "view", PENDING_RELEASE, "--repo", REPO],
                                    cwd=ROOT, capture_output=True).returncode == 0
            if not exists:
                gh("release", "create", PENDING_RELEASE, "--repo", REPO, "--prerelease",
                   "--title", "Videos pending YouTube upload",
                   "--notes", "Saved for retry by the YouTube backfill workflow.")
            gh("release", "upload", PENDING_RELEASE, str(v), str(c), "--repo", REPO, "--clobber")
        print(f"Saved {slug} to {PENDING_RELEASE} for a later backfill.", flush=True)
    except Exception as e:
        warn(f"could not save {slug} for YouTube retry: {e}")


def remove_pending(slug, source):
    asset = source.get("asset") if source else None
    if not asset or not source.get("label", "").startswith(f"release:{PENDING_RELEASE}/"):
        return
    try:
        assets = [asset, source.get("caption_asset")]
        for item in assets:
            if item:
                gh("api", "-X", "DELETE", f"repos/{REPO}/releases/assets/{item['id']}")
    except Exception as e:
        warn(f"could not remove pending YouTube assets for {slug}: {e}")


class CommitError(RuntimeError):
    pass


def preview(path, data, caption=None):
    meta = metadata(path, data, caption or fallback_caption(path, data))
    print(f"--- {path.stem} ({meta['snippet']['defaultLanguage']}) ---")
    print(f"Title: {meta['snippet']['title']}")
    print("Description:")
    print(meta["snippet"]["description"])
    print()
    return meta


def process(path, data, sources, youtube, args):
    slug = path.stem
    if already_posted(slug, remote=args.commit):
        print(f"Skipping {slug}: YouTube marker already exists.")
        return "skipped"
    with tempfile.TemporaryDirectory(prefix="yt-upload-") as t:
        tmp = Path(t)
        selected = None
        if args.video:
            video = Path(args.video)
            caption = Path(args.caption_file).read_text(encoding="utf-8") if args.caption_file else ""
            caption = caption.strip() or fallback_caption(path, data)
            validate_video(video)
            label = "daily workflow"
        else:
            video = None
            caption = ""
            candidates = sources.candidates(path, data)
            if args.no_rerender:
                candidates = [c for c in candidates if c["kind"] != "render"]
            for candidate in candidates:
                try:
                    video, caption = sources.fetch(candidate, path, data, tmp)
                    selected = candidate
                    break
                except Exception as e:
                    warn(f"{slug}: {candidate['label']} unavailable: {e}")
            if video is None:
                raise RuntimeError(f"no video available for {slug}")
            label = selected["label"]
            if args.caption_file:
                caption = Path(args.caption_file).read_text(encoding="utf-8")
        meta = metadata(path, data, caption)
        result = youtube.upload(video, meta)
        write_marker(path, data, meta, result, label)
        if args.commit:
            try:
                commit_markers()
            except Exception as e:
                raise CommitError(str(e)) from e
        remove_pending(slug, selected)
        return "uploaded"


def preserve_expiring(pending, sources):
    now = dt.datetime.now(dt.timezone.utc)
    changed = False
    for path, data in pending:
        try:
            candidates = sources.candidates(path, data)
            if not candidates or candidates[0]["kind"] != "artifact":
                continue
            source = candidates[0]
            expires = parse_time(source["artifact"].get("expires_at"))
            if expires and expires <= now + dt.timedelta(days=2):
                with tempfile.TemporaryDirectory(prefix="yt-preserve-") as t:
                    video, caption = sources.fetch(source, path, data, Path(t))
                    save_pending(path.stem, video, caption)
                    changed = True
        except Exception as e:
            warn(f"{path.stem}: could not preserve expiring artifact: {e}")
    if changed:
        sources._releases = None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", "--marker", nargs="+", help="Instagram marker name(s)")
    ap.add_argument("--video", help="video file for a single slug")
    ap.add_argument("--caption-file", help="caption file for a single slug")
    ap.add_argument("--backfill", action="store_true", help="upload all published Reels without a YouTube marker, oldest first")
    ap.add_argument("--limit", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true", help="print metadata without contacting YouTube")
    ap.add_argument("--offline", action="store_true", help="with --dry-run, use only local repository data")
    ap.add_argument("--commit", action="store_true", help="commit and push each YouTube marker immediately")
    ap.add_argument("--daily", action="store_true", help="save the video for backfill if this daily upload fails")
    ap.add_argument("--no-rerender", action="store_true", help="do not re-render videos when originals are unavailable")
    args = ap.parse_args()

    if args.limit < 0:
        ap.error("--limit must be zero or greater")
    if (args.video or args.caption_file) and (args.backfill or not args.slug or len(args.slug) != 1):
        ap.error("--video and --caption-file require exactly one --slug")
    if not args.backfill and not args.slug:
        if args.dry_run:
            existing = [s for s in DEFAULT_SAMPLES if any(p.stem == s for p, _ in records())]
            if len(existing) < 3:
                existing = list(dict.fromkeys(existing + [p.stem for p, _ in reversed(records())]))[:3]
            args.slug = existing
        else:
            ap.error("provide --slug or --backfill")

    sources = Sources()
    youtube = YouTube()

    if args.dry_run:
        if args.backfill:
            pending = [(p, d) for p, d in records() if not already_posted(p.stem)]
            print(f"DRY RUN: {len(pending)} published Reels have no YouTube marker.")
            selected = pending[:args.limit]
            if args.offline:
                args.offline = True
            else:
                for p, d in pending:
                    cs = sources.candidates(p, d)
                    if args.no_rerender:
                        cs = [c for c in cs if c["kind"] != "render"]
                    print(f"{p.stem}: {cs[0]['label'] if cs else 'no video source'}")
            print(f"\nNext {len(selected)} (limit {args.limit}):")
            for p, d in selected:
                preview(p, d)
        else:
            for slug in args.slug:
                p, d = get_record(slug)
                caption = Path(args.caption_file).read_text(encoding="utf-8") if args.caption_file else None
                preview(p, d, caption)
        return 0

    if not args.backfill:
        p, d = get_record(args.slug[0]) if len(args.slug) == 1 else (None, None)
        items = [get_record(s) for s in args.slug]
        failed = False
        for p, d in items:
            try:
                process(p, d, sources, youtube, args)
            except QuotaError as e:
                warn(f"YouTube quota reached: {e}")
                if args.daily and args.video and not already_posted(p.stem):
                    cap = Path(args.caption_file).read_text(encoding="utf-8") if args.caption_file else fallback_caption(p, d)
                    save_pending(p.stem, Path(args.video), cap)
                return 0
            except Exception as e:
                warn(f"{p.stem}: YouTube upload failed: {e}")
                if isinstance(e, CommitError):
                    return 1
                if args.daily and args.video and not already_posted(p.stem):
                    cap = Path(args.caption_file).read_text(encoding="utf-8") if args.caption_file else fallback_caption(p, d)
                    save_pending(p.stem, Path(args.video), cap)
                failed = True
        return 1 if failed else 0

    uploaded = 0
    failed = 0
    pending = [(p, d) for p, d in records() if not already_posted(p.stem)]
    print(f"{len(pending)} published Reels have no YouTube marker; limit {args.limit}.", flush=True)

    # Preserve original videos that would expire before this oldest-first drip reaches them.
    if args.limit > 0:
        preserve_expiring(pending, sources)
    for p, d in pending:
        if uploaded >= args.limit:
            break
        try:
            if process(p, d, sources, youtube, args) == "uploaded":
                uploaded += 1
        except QuotaError as e:
            warn(f"YouTube quota reached; stopping cleanly. Remaining Reels will be retried later. {e}")
            break
        except CommitError as e:
            warn(f"Stopping because the YouTube marker could not be committed: {e}")
            return 1
        except Exception as e:
            failed += 1
            warn(f"{p.stem}: {e}")
            if not youtube.token and any(not os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
                return 1
            if isinstance(e, APIError) and ("invalid_grant" in e.body or "invalid_client" in e.body or e.status == 401):
                return 1
            if e.args and str(e).startswith("missing environment variables"):
                return 1
    print(f"Backfill finished: {uploaded} uploaded, {failed} failed.")
    return 1 if failed and not uploaded else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, RuntimeError) as e:
        sys.exit(redact(e))
