"""FastAPI app: mobile UI → Claude vision → Drive upload → Sheets append."""
import os
from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

import claude_gen
import google_services as gs
from sku import build_sku, build_filename, CATEGORY_CODE

app = FastAPI(title="ebayshare")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/api/generate")
async def generate(
    text: str = Form(""),
    image: UploadFile | None = File(None),
):
    if not image and not text.strip():
        raise HTTPException(400, "Provide an image or text.")

    image_bytes = None
    image_mime = None
    ext = "jpg"
    if image:
        image_bytes = await image.read()
        image_mime = image.content_type or "image/jpeg"
        name = image.filename or "upload.jpg"
        if "." in name:
            ext = name.rsplit(".", 1)[-1].lower()

    try:
        data = claude_gen.generate(image_bytes, image_mime, text)
    except Exception as e:
        raise HTTPException(500, f"Claude error: {e}")

    artist = data.get("artist", "Unknown")
    title = data.get("title", "")
    html = data.get("description_html", "")
    category = (data.get("category") or "PRINT").upper()
    code = CATEGORY_CODE.get(category, "PR")

    try:
        seq = gs.next_seq()
    except Exception as e:
        raise HTTPException(500, f"Sheets error (seq): {e}")

    ref = build_sku(seq, code, title)
    filename = build_filename(seq, artist, title, ext)

    drive_info = {"directUrl": "", "webViewLink": ""}
    if image_bytes:
        try:
            drive_info = gs.upload_image(image_bytes, filename, image_mime)
        except Exception as e:
            raise HTTPException(500, f"Drive error: {e}")

    try:
        gs.append_row(
            ref=ref,
            image_url=drive_info.get("directUrl", ""),
            title=title,
            description_html=html,
            drive_url=drive_info.get("webViewLink", ""),
        )
    except Exception as e:
        raise HTTPException(500, f"Sheets error (append): {e}")

    return JSONResponse({
        "ok": True,
        "ref": ref,
        "artist": artist,
        "title": title,
        "title_length": len(title),
        "category": category,
        "description_html": html,
        "image_url": drive_info.get("directUrl", ""),
        "drive_link": drive_info.get("webViewLink", ""),
        "filename": filename,
        "row": seq,
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
