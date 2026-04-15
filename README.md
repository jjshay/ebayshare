# ebayshare

Mobile-friendly web app that turns a phone photo (or a text blurb) of an artwork into an SEO-optimized eBay listing. Drops the renamed image into a Google Drive folder and appends a row to the **EBAY SHARE** tab of the Shepard Fairey inventory sheet.

## Flow

1. Upload image (or text) from mobile browser
2. Claude vision generates: artist, title (≤79 chars), HTML description, category, keywords
3. Image renamed `{seq}_{artist}_{title}.ext` → uploaded to Drive folder, made public
4. Row appended to sheet: `A=Ref SKU | B=IMAGE(url) thumbnail | C=Title | D=HTML desc | E=Drive URL`

## Env vars

| Var | Notes |
|---|---|
| `ANTHROPIC_API_KEY` | required |
| `GOOGLE_SA_JSON` | full service account JSON (Railway: paste into var) |
| `GOOGLE_SA_FILE` | local dev fallback — path to `service_account.json` |
| `SPREADSHEET_ID` | default `16Kya2WQD0tbXTdsug9zSuoP03XmWXsZRTIykbEbBJBU` |
| `SHEET_TAB` | default `EBAY SHARE` |
| `DRIVE_FOLDER_ID` | default `1mAjiNMpmya5dCqOtuR78PVpxuknbb3_e` |

## Setup

Share the target Drive folder and Sheet with the service account as **Editor**:

```
sheets-integration@chat-416416.iam.gserviceaccount.com
```

## Run locally

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
export GOOGLE_SA_FILE=./service_account.json   # place your SA json here (gitignored)
uvicorn main:app --reload
```

## Deploy on Railway

1. Push to GitHub.
2. Railway → New Project → Deploy from GitHub → pick `jjshay/ebayshare`.
3. Variables: set `ANTHROPIC_API_KEY`, and paste the full service account JSON into `GOOGLE_SA_JSON`.
4. Railway auto-detects `railway.json` (Nixpacks, `uvicorn main:app`).
