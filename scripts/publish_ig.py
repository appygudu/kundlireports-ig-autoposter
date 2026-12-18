#!/usr/bin/env python3
"""Publish a Reel to Instagram with the official Instagram Graph API (Content Publishing).

Env:
  IG_USER_ID       Instagram professional account ID (required)
  IG_ACCESS_TOKEN  access token with instagram_content_publish (required; never printed)
  IG_API_BASE      default https://graph.facebook.com/v21.0
                   use https://graph.instagram.com/v21.0 for "Instagram API with Instagram Login" tokens
Usage:
  python3 scripts/publish_ig.py --video-url https://.../reel.mp4 --caption-file out/caption.txt [--cover-url https://.../cover.jpg]
Prints the permalink and writes it to $GITHUB_OUTPUT (permalink, media_id) when available.
Only the Python standard library is used.
"""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request

BASE = os.environ.get('IG_API_BASE', '').strip() or 'https://graph.facebook.com/v21.0'
TOKEN = os.environ.get('IG_ACCESS_TOKEN', '').strip()
USER = os.environ.get('IG_USER_ID', '').strip()

def _redact(s):
    return s.replace(TOKEN, '***') if TOKEN else s

def call(method, path, params, tries=5):
    params = dict(params); params['access_token'] = TOKEN
    url = f'{BASE.rstrip("/")}/{path.lstrip("/")}'
    data = None
    if method == 'GET':
        url += '?' + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    for a in range(tries):
        try:
            req = urllib.request.Request(url, data=data, method=method)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body = _redact(e.read().decode(errors='replace'))
            transient = e.code >= 500 or e.code == 429 or '"is_transient":true' in body
            print(f'HTTP {e.code} on {method} {path}: {body[:600]}', file=sys.stderr)
            if not transient or a == tries - 1:
                raise SystemExit(f'Instagram API error {e.code}')
        except urllib.error.URLError as e:
            print(f'network error on {method} {path}: {_redact(str(e))}', file=sys.stderr)
            if a == tries - 1: raise SystemExit('network error')
        time.sleep(min(60, 5 * 2 ** a))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video-url', required=True)
    ap.add_argument('--caption-file', required=True)
    ap.add_argument('--cover-url', default=os.environ.get('COVER_URL', '').strip(), help='optional cover image URL (or COVER_URL env var)')
    ap.add_argument('--no-feed', action='store_true', help='do not share the Reel to the main feed grid')
    ap.add_argument('--timeout', type=int, default=900, help='seconds to wait for Instagram to process the video')
    a = ap.parse_args()
    if not TOKEN or not USER:
        raise SystemExit('IG_USER_ID and IG_ACCESS_TOKEN must be set')
    caption = open(a.caption_file, encoding='utf-8').read().strip()
    if len(caption) > 2200: raise SystemExit(f'caption too long ({len(caption)} > 2200 chars)')
    if caption.count('#') > 30: raise SystemExit('too many hashtags (max 30)')
    params = dict(media_type='REELS', video_url=a.video_url, caption=caption, share_to_feed='false' if a.no_feed else 'true')
    if a.cover_url: params['cover_url'] = a.cover_url
    c = call('POST', f'{USER}/media', params)
    cid = c.get('id')
    if not cid: raise SystemExit(f'no container id in response: {c}')
    print(f'container {cid} created; waiting for processing...', flush=True)
    t0 = time.time(); wait = 10
    while True:
        st = call('GET', cid, dict(fields='status_code,status'))
        code = st.get('status_code')
        print(f'  status: {code} ({int(time.time()-t0)}s)', flush=True)
        if code == 'FINISHED': break
        if code in ('ERROR', 'EXPIRED'):
            raise SystemExit(f'container {code}: {st.get("status")}')
        if time.time() - t0 > a.timeout:
            raise SystemExit('timed out waiting for Instagram to process the video')
        time.sleep(wait); wait = min(30, wait + 5)
    pub = call('POST', f'{USER}/media_publish', dict(creation_id=cid))
    mid = pub.get('id')
    if not mid: raise SystemExit(f'publish failed: {pub}')
    link = ''
    try:
        link = call('GET', mid, dict(fields='permalink')).get('permalink', '')
    except SystemExit:
        pass
    print(f'PUBLISHED media_id={mid} permalink={link}', flush=True)
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a') as f: f.write(f'media_id={mid}\npermalink={link}\n')

if __name__ == '__main__':
    main()
