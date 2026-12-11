#!/usr/bin/env python3
"""Refresh a long-lived Instagram access token and print ONLY the new token to stdout
(the workflow masks it and stores it straight back into the IG_ACCESS_TOKEN secret).

Modes (auto-selected from IG_API_BASE):
  * graph.instagram.com  (Instagram API with Instagram Login):
      GET https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=...
      Long-lived tokens last 60 days; they can be refreshed once they are at least 24 hours old.
  * graph.facebook.com   (Instagram API with Facebook Login):
      GET /oauth/access_token?grant_type=fb_exchange_token&client_id=META_APP_ID&client_secret=META_APP_SECRET&fb_exchange_token=...
      Needs META_APP_ID and META_APP_SECRET secrets. (Tip: a Page token or a System User token
      generated from a long-lived user token does not expire, so refresh is optional.)
"""
import json, os, sys, urllib.parse, urllib.request

base = os.environ.get('IG_API_BASE', '').strip() or 'https://graph.facebook.com/v21.0'
tok = os.environ.get('IG_ACCESS_TOKEN', '').strip()
if not tok: sys.exit('IG_ACCESS_TOKEN not set')
if 'graph.instagram.com' in base:
    url = 'https://graph.instagram.com/refresh_access_token?' + urllib.parse.urlencode(dict(grant_type='ig_refresh_token', access_token=tok))
else:
    app, sec = os.environ.get('META_APP_ID', '').strip(), os.environ.get('META_APP_SECRET', '').strip()
    if not app or not sec: sys.exit('META_APP_ID / META_APP_SECRET not set; nothing to refresh for Facebook Login tokens')
    url = base.rstrip('/') + '/oauth/access_token?' + urllib.parse.urlencode(dict(grant_type='fb_exchange_token', client_id=app, client_secret=sec, fb_exchange_token=tok))
try:
    with urllib.request.urlopen(url, timeout=60) as r:
        js = json.loads(r.read().decode())
except Exception as e:
    msg = str(e).replace(tok, '***')
    sys.exit(f'refresh failed: {msg}')
new = js.get('access_token')
if not new: sys.exit('refresh failed: no access_token in response')
print(new)
print(f"token refreshed; expires_in={js.get('expires_in', 'n/a')}s", file=sys.stderr)
