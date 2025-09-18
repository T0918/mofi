from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter()

# 我們可以在這裡為新的奇門遁甲系統新增 UI 路由。
# 例如:
# from fastapi.templating import Jinja2Templates
# from pathlib import Path
#
# SRC_DIR = Path(__file__).resolve().parent.parent.parent
# templates = Jinja2Templates(directory=str(SRC_DIR / "static"))
#
# @router.get("/qimen", response_class=HTMLResponse)
# async def serve_qimen_pan(request: Request):
#     return templates.TemplateResponse("qimen.html", {"request": request})
