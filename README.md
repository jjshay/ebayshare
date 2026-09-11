# ebayshare

<!-- portfolio-navigation:start -->
[Project brief](docs/PROJECT_BRIEF.md) · [Structured project record](project.json) · [Portfolio](https://github.com/jjshay)

<!-- portfolio-navigation:end -->

> Snap a photo of an artwork on your phone and get a fully drafted, SEO-optimized eBay listing — image filed in Google Drive, row appended to the inventory sheet, in one tap.

## Overview

Listing art on eBay by hand means retyping artist, title, edition, and condition details for every piece, then juggling image files and an inventory spreadsheet. ebayshare collapses that into a single mobile upload: a FastAPI web app sends the photo (or a text blurb) to Claude vision, which returns a canonical artist name, a ≤79-character SEO title, semantic-HTML description, category, and keywords. The app then assigns a sequential SKU, renames and uploads the image to a public Google Drive folder, and appends a thumbnail-formula row to the **EBAY SHARE** tab of the inventory sheet.

Part of the **Gauntlet Gallery** portfolio pillar (authenticated art & collectibles commerce — eBay + Shopify).

## Key Features

- **Mobile-first upload UI** — single-page Jinja2 template designed for phone-in-hand photo capture; accepts an image, a text blurb, or both
- **Claude vision listing generation** — `claude-sonnet-4-5` produces artist, title, HTML description, category, and 8–15 SEO keywords from a strict JSON-only system prompt
- **79-character title enforcement** — titles are truncated server-side to eBay's limit after generation
- **Anti-fabrication guardrail** — the system prompt forbids inventing edition numbers or signatures; missing details are inferred from context or left blank
- **Deterministic SKU + filename scheme** — `{seq}_{code}_{title}` SKUs (≤50 chars) with category codes (FR/PR/DL/OR/LP) and slugified `{seq}_{artist}_{title}.ext` filenames, ported from the original Apps Script automation
- **Google Drive publishing** — image uploaded to a configured folder, made public (`anyone: reader`), with a direct-view URL returned
- **Self-healing Sheets integration** — the target tab is created with headers on first use if missing; sequence numbers derive from existing row count
- **Thumbnail-in-sheet rows** — appended rows use an `=IMAGE(url)` formula so the sheet renders a live thumbnail next to each listing

## How It Works

| Stage | What happens |
|-------|--------------|
| 1. Upload | `POST /api/generate` receives an image and/or text from the mobile UI |
| 2. Generate | `claude_gen.generate()` sends base64 image + prompt to Claude; JSON is extracted by regex and validated with defaults |
| 3. Sequence | `google_services.next_seq()` ensures the sheet tab exists and counts rows to assign the next sequence number |
| 4. SKU | `sku.build_sku()` / `build_filename()` produce the reference SKU and renamed image file |
| 5. Drive | Image uploaded to the configured folder, permissioned public, direct URL built |
| 6. Sheets | Row appended: `Ref | =IMAGE() thumbnail | Title | HTML description | Drive URL` |

Every external call (Claude, Drive, Sheets) is wrapped separately so failures surface as distinct HTTP 500s naming the failing stage.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Framework | FastAPI + Uvicorn, Jinja2 templates |
| AI | Anthropic SDK (`claude-sonnet-4-5` vision) |
| Integrations | Google Drive API v3, Google Sheets API v4 (service account) |
| Deployment | Railway (Nixpacks, `railway.json`) |

## Getting Started

### Prerequisites

- Python 3.11+
- An Anthropic API key
- A Google Cloud service account with Drive + Sheets scopes, shared as **Editor** on the target Drive folder and spreadsheet

### Installation

```bash
git clone https://github.com/jjshay/ebayshare.git
cd ebayshare
pip install -r requirements.txt
```

### Configuration

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic API key (required) |
| `GOOGLE_SA_JSON` | Full service-account JSON pasted as a single env var (used on Railway) |
| `GOOGLE_SA_FILE` | Local-dev fallback: path to a `service_account.json` file (gitignored) |
| `SPREADSHEET_ID` | Target Google Sheets spreadsheet ID |
| `SHEET_TAB` | Tab name to append rows to (default `EBAY SHARE`) |
| `DRIVE_FOLDER_ID` | Drive folder ID that receives renamed images |
| `PORT` | Server port (default 8000; set by Railway in production) |

See `.env.example` for the variable names. Never commit real keys or the service-account file.

## Usage

Run locally:

```bash
export ANTHROPIC_API_KEY=...           # your key
export GOOGLE_SA_FILE=./service_account.json
uvicorn main:app --reload
```

Endpoints:

- `GET /` — mobile upload UI
- `GET /health` — health check (`{"ok": true}`)
- `POST /api/generate` — multipart form with `image` (file) and/or `text` (string); returns the generated ref SKU, title, category, HTML description, Drive links, and row number

Deploy on Railway: create a project from this repo, set `ANTHROPIC_API_KEY` and `GOOGLE_SA_JSON`; `railway.json` configures Nixpacks and the `uvicorn` start command with on-failure restarts.

## Project Structure

```
ebayshare/
├── main.py               # FastAPI app: routes, orchestration, error handling
├── claude_gen.py         # Claude vision call, system prompt, JSON extraction
├── google_services.py    # Drive upload + Sheets append (service account)
├── sku.py                # SKU/filename generation, category codes
├── templates/index.html  # Mobile upload UI
├── requirements.txt      # Pinned dependencies
├── railway.json          # Railway deploy config (Nixpacks + uvicorn)
└── .env.example          # Env var names (no secrets)
```

## Related Projects

- [music-videos-app](https://github.com/jjshay/music-videos-app) — AI music-video rendering pipeline for Gauntlet Gallery art listings
- [gauntlet-coa](https://github.com/jjshay/gauntlet-coa) — Web3 certificate-of-authenticity verification on Polygon
- [truecoa](https://github.com/jjshay/truecoa) — TrueCOA blockchain COA platform
- [gauntlet-shopify-seed](https://github.com/jjshay/gauntlet-shopify-seed) — Shopify store content seeder for Gauntlet Gallery
