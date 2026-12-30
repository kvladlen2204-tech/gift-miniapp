import os
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from telegram_init_data import validate, parse
from dotenv import load_dotenv

from bot import bot, dp
from storage import get_gift

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

app = FastAPI()


@app.post("/webhook")
async def webhook(request: Request):
    update = await request.json()
    await dp.feed_raw_update(bot, update)
    return {"ok": True}


@app.get("/api/gift")
async def api_gift(
    init_data: str = Query(...),
    recipient: str = Query(...),
):
    try:
        validate(init_data, BOT_TOKEN)
        parsed = parse(init_data)
        user_id = str(parsed["user"]["id"])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid initData")

    gift = get_gift(recipient)
    if not gift:
        raise HTTPException(status_code=404, detail="No gift")

    viewer_id = gift.get("viewer_id")
    if viewer_id and viewer_id != user_id:
        raise HTTPException(status_code=403, detail="Not for you")

    items_out = []
    for item in gift.get("items", []):
        try:
            f = await bot.get_file(item["file_id"])
            url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{f.file_path}"
        except Exception:
            url = ""
        items_out.append(
            {
                "type": item.get("type", "photo"),
                "url": url,
                "caption": item.get("caption", ""),
            }
        )

    return {"items": items_out, "viewer_id": user_id}


@app.get("/")
async def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")
