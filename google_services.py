"""Google Drive upload + Sheets append. Service account auth."""
import io
import json
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]

SPREADSHEET_ID = os.environ.get("SPREADSHEET_ID", "16Kya2WQD0tbXTdsug9zSuoP03XmWXsZRTIykbEbBJBU")
SHEET_TAB = os.environ.get("SHEET_TAB", "EBAY SHARE")
DRIVE_FOLDER_ID = os.environ.get("DRIVE_FOLDER_ID", "1mAjiNMpmya5dCqOtuR78PVpxuknbb3_e")

HEADER = ["Ref", "Thumbnail", "Title", "Description (HTML)", "Image URL"]


def _creds():
    raw = os.environ.get("GOOGLE_SA_JSON")
    if raw:
        info = json.loads(raw)
        return service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    path = os.environ.get("GOOGLE_SA_FILE", "service_account.json")
    return service_account.Credentials.from_service_account_file(path, scopes=SCOPES)


def drive():
    return build("drive", "v3", credentials=_creds(), cache_discovery=False)


def sheets():
    return build("sheets", "v4", credentials=_creds(), cache_discovery=False)


def upload_image(file_bytes: bytes, filename: str, mime: str = "image/jpeg") -> dict:
    """Upload to Drive folder, make public, return {id, webViewLink, directUrl, thumbnailLink}."""
    svc = drive()
    media = MediaIoBaseUpload(io.BytesIO(file_bytes), mimetype=mime, resumable=False)
    meta = {"name": filename, "parents": [DRIVE_FOLDER_ID]}
    f = svc.files().create(
        body=meta, media_body=media,
        fields="id,webViewLink,thumbnailLink",
        supportsAllDrives=True,
    ).execute()
    fid = f["id"]
    svc.permissions().create(
        fileId=fid, body={"type": "anyone", "role": "reader"},
        supportsAllDrives=True,
    ).execute()
    direct = f"https://drive.google.com/uc?export=view&id={fid}"
    return {
        "id": fid,
        "webViewLink": f.get("webViewLink"),
        "directUrl": direct,
        "thumbnailLink": f.get("thumbnailLink") or direct,
    }


def ensure_tab() -> int:
    """Ensure EBAY SHARE tab exists with header. Returns sheetId."""
    svc = sheets()
    meta = svc.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
    for s in meta.get("sheets", []):
        if s["properties"]["title"] == SHEET_TAB:
            return s["properties"]["sheetId"]
    resp = svc.spreadsheets().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body={"requests": [{"addSheet": {"properties": {"title": SHEET_TAB}}}]},
    ).execute()
    new_id = resp["replies"][0]["addSheet"]["properties"]["sheetId"]
    svc.spreadsheets().values().update(
        spreadsheetId=SPREADSHEET_ID,
        range=f"'{SHEET_TAB}'!A1:E1",
        valueInputOption="RAW",
        body={"values": [HEADER]},
    ).execute()
    return new_id


def next_seq() -> int:
    """Count existing data rows in EBAY SHARE, return next sequence number."""
    ensure_tab()
    svc = sheets()
    resp = svc.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=f"'{SHEET_TAB}'!A:A",
    ).execute()
    values = resp.get("values", [])
    return max(1, len(values))  # excludes header


def append_row(ref: str, image_url: str, title: str, description_html: str, drive_url: str):
    ensure_tab()
    svc = sheets()
    thumb_formula = f'=IMAGE("{image_url}")'
    row = [ref, thumb_formula, title, description_html, drive_url]
    svc.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=f"'{SHEET_TAB}'!A:E",
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body={"values": [row]},
    ).execute()
