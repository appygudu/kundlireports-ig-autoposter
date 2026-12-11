# kundlireports.com: 365-day Instagram Reels autoposter

This repo posts one original 9:16 Reel to Instagram every day at **7:00 PM IST**. It promotes [kundlireports.com](https://kundlireports.com): the free instant Kundli tool and the detailed Vedic PDF reports.

It runs entirely on **GitHub Actions**, using only free tools:
- `edge-tts` for the voice
- Pillow and NumPy for the motion graphics
- ffmpeg for encoding
- the official Instagram Graph API for publishing

There are no paid APIs. Once the secrets below are set, it needs no person, bot or other service.

| | |
|---|---|
| Schedule | `30 13 * * *` UTC = 7:00 PM IST, daily |
| Calendar | `data/reels_365.json` holds Days 1–365. The automation starts with **Day 1 on 12 Dec 2026**. Days 1–3 (12, 13 and 14 Dec 2026) are the pre-rendered flagship Reels, published straight from the permanent [`flagship-days-1-3` release](https://github.com/appygudu/kundlireports-ig-autoposter/releases/tag/flagship-days-1-3) without re-rendering. Days 4–365 are rendered and posted from **15 Dec 2026**, and the automation stops by itself after **Day 365** (11 Dec 2027). **Do not delete the `flagship-days-1-3` release.** |
| Video | 1080×1920 at 30 fps, H.264 High (yuv420p, faststart), AAC 48 kHz stereo, normalised to −14 LUFS. 24–31 s long, with burned-in captions in the safe zones, a `kundlireports.com` watermark, an `AI-GENERATED` label and a custom 1080×1920 cover |
| Voice | `en-US-AndrewNeural`, rate −8 %, pitch −3 Hz (calm male voice). It retries with backoff if the speech service fails briefly. |
| Cost | ₹0. Actions minutes are free on a public repo, and each render takes about 2–4 minutes. |

## Required GitHub Secrets
Add these under **Settings → Secrets and variables → Actions → New repository secret**:

| Secret | Required | What it is |
|---|---|---|
| `IG_USER_ID` | yes | The Instagram professional account ID of @kundlireports (a number like `17841400000000000`) |
| `IG_ACCESS_TOKEN` | yes | A long-lived token with `instagram_content_publish` (plus `instagram_basic`, or `instagram_business_basic` for Instagram Login) |
| `IG_API_BASE` | optional | Default: `https://graph.facebook.com/v21.0` (Facebook Login / Page-linked account). Use `https://graph.instagram.com/v21.0` with an *Instagram API with Instagram Login* token. |
| `GH_SECRETS_PAT` | optional | A fine-grained GitHub token for this repo with *Secrets: read & write*. It lets `refresh-token.yml` save the refreshed token back into `IG_ACCESS_TOKEN` every 2 weeks. |
| `META_APP_ID`, `META_APP_SECRET` | optional | Only needed to refresh Facebook-Login user tokens. Page tokens and System User tokens don't expire. |

Optional repository **Variables**:
- `START_DATE` (default `2026-12-12`): the IST date that posts `START_DAY`.
- `START_DAY` (default `1`).

**Never commit tokens.** They live only in GitHub Secrets. The scripts never print them, and the refreshed token is masked in the logs.

## How a daily run works (`.github/workflows/daily-reel.yml`)
1. `scripts/compute_day.py` works out today's day as `START_DAY + (today_IST − START_DATE)`. It skips the run before the start date and after Day 365.
2. If `posted/day-XXX.json` already exists, the run does nothing. This prevents double posts.
3. **Days 4–365:** `scripts/render_reel.py --day N` renders `reel.mp4`, `cover.jpg`, `caption.txt` and `info.json`. **Days 1–3:** nothing is rendered; the pre-rendered `day-00N-reel.mp4`, `day-00N-cover.jpg` and `day-00N-caption.txt` are downloaded from the permanent `flagship-days-1-3` release. Either way the files are kept as a run artifact for 7 days.
4. **Days 4–365:** the MP4 and cover are uploaded as a **temporary GitHub Release asset**, so Instagram can fetch them from a public HTTPS URL. **Days 1–3:** the permanent release URLs (`.../releases/download/flagship-days-1-3/day-00N-reel.mp4` and `day-00N-cover.jpg`) are used directly.
5. `scripts/publish_ig.py` publishes the Reel:
   - It creates the Reels container (`media_type=REELS`, `video_url`, `cover_url`, `caption`, `share_to_feed=true`).
   - It polls `status_code` until the container is `FINISHED`, backing off while it is `IN_PROGRESS`.
   - It calls `media_publish` and prints the permalink.
6. The temporary release and its tag are deleted, whether or not publishing succeeded. The permanent `flagship-days-1-3` release is never deleted.
7. The permalink is committed to `posted/day-XXX.json`. This daily commit also keeps the repo "active", so GitHub never pauses the schedule.

**Manual runs:** go to *Actions → Daily Reel → Run workflow*.
- `day_number` (optional): which day to render.
- `dry_run`: `true` only renders (download the result from the run's artifacts). `false` renders and posts.

## Run it locally
```bash
sudo apt-get install -y ffmpeg
pip install -r requirements.txt
python3 scripts/validate_data.py                 # 365 unique, complete entries
python3 scripts/render_reel.py --day 4 --out out/day-004
```

## What's in the 365-day calendar
Each series is spread evenly across the year, so the feed keeps changing:

| Series | Reels |
|---|---|
| Flagship Reels (Days 1-3, pre-rendered, posted 12-14 Dec) | 3 |
| 27 Nakshatras | 27 |
| Nakshatra birth dasha (27) | 27 |
| Lagna profiles (12) | 12 |
| Lagna lucky planets / yogakaraka / career house (12) | 12 |
| Vedic (sidereal) Sun signs (12) | 12 |
| Moon signs / Rashi (12) | 12 |
| Sade Sati map per Moon sign (12) | 12 |
| Lo Shu grid: how-to, missing numbers 1-9, planes | 14 |
| Myth-busting | 16 |
| Vehicle number numerology | 10 |
| PDF report showcases | 16 |
| Vimshottari dasha explainers | 14 |
| 12 Houses | 12 |
| Mulank 1-9 | 9 |
| House categories & karakas (12) | 12 |
| Bhagyank 1-9 | 9 |
| Free Kundli tool showcases | 14 |
| Classical yogas (incl. Pancha Mahapurusha) | 12 |
| Divisional charts D9 / D10 / D7 / D60 | 12 |
| Gemstones (9 Navaratna) | 9 |
| Planet friendships & special aspects | 10 |
| 9 Grahas | 9 |
| 9 Mahadashas | 9 |
| Number compatibility (love / marriage / business) | 7 |
| Name & business-name numerology (Chaldean) | 7 |
| Calm myth-busting: Manglik, Kaal Sarp, Pitra, Sade Sati phases | 7 |
| Lucky days, colours, directions, practical Jyotish | 5 |
| Panchang | 5 |
| Mobile number numerology | 4 |
| House / flat number numerology | 4 |
| Gemstone safety guides | 4 |
| Wealth yogas: Dhana, Lakshmi, Gajakesari, Raja | 4 |
| Career-switch / promotion / marriage timing | 4 |
| Transits (gochar) | 4 |
| Foreign settlement / abroad career | 3 |
| Late bloomer charts | 2 |
| Mulank vs Bhagyank how-to | 1 |

**Every Reel has:**
- a 0–2 s hook card that is also spoken;
- 5–7 quick scenes;
- a save, share or comment prompt;
- an honest product tie-in: the free tool, or a named PDF report with its real price.

**Every caption has:**
- a keyword-rich opening line for Instagram search;
- the body;
- the link-in-bio call to action;
- a share line;
- a disclaimer and an AI-disclosure line;
- 5–8 targeted hashtags;
- a closing comment question.

## Honesty rules (please keep them)
- Site facts come only from kundlireports.com:
  - The free tool gives Lagna, Moon sign, nakshatra and pada, sidereal (Lahiri) positions, Vimshottari dasha and a North Indian chart. It needs no sign-up and calculates in your browser.
  - There are 54 PDF reports from ₹199 to ₹1,499, emailed within 24 hours. Prices are totals and payment goes through Razorpay.
  - The Complete Life Kundli is 122–126 pages for ₹999. It covers 16 divisional charts, 12 houses and yogas, and includes a Manglik check with the traditional exceptions and a lifetime dasha timeline. A sample PDF is on the site.
  - Focused reports: Career & Money ₹549, Love & Marriage Timing ₹549, Mahadasha ₹399, Lagna ₹299, Moon Sign ₹249.
- There are no fake metrics, testimonials, ratings, countdowns or discounts.
- Astrology and numerology are presented as traditional systems for guidance, never as guaranteed outcomes. Gemstone Reels say there's no scientific evidence, and we don't sell gems.
- Screens shown in the Reels are real screenshots of the live site, using its sample birth data. The report pages come from the public sample PDF, made for a fictional person.
- Turn on Instagram's AI label where the app offers it. The API path relies on the burned-in `AI-GENERATED` tag plus the caption disclosure.

## Editing the calendar
The script content is generated from `tools/kb.py` and `tools/gen_part*.py`.

To change it:
1. Edit those files.
2. Run `python3 tools/build_dataset.py`.
3. Run `python3 scripts/validate_data.py`.

**Warning:** rebuilding re-interleaves the order, so already-posted days can change. After launch, edit `data/reels_365.json` in place for days that haven't been posted yet.

## Troubleshooting
- **`edge-tts` fails all retries:** the run fails and nothing is posted that day. Re-run that day by hand with `day_number` and `dry_run=false`.
- **`ERROR` status from Instagram:** download the artifact and check the video plays. Then confirm the account is a Professional account and that the token has `instagram_content_publish`.
- **Token expired (error 190):** generate a new long-lived token and update `IG_ACCESS_TOKEN`, or set `GH_SECRETS_PAT` so it refreshes itself.
- **Publishing limit:** the API allows 100 posts per 24 hours. One post a day is far below that.
