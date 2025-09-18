# api_server.py
import sys
import logging
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# --- 修正模組匯入路徑 ---
SRC_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SRC_DIR))

# --- 路徑設定 ---
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
STATIC_DIR = ROOT_DIR / "src" / "static"

# --- 主日誌設定 ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S%z',
    handlers=[logging.StreamHandler()]
)
log = logging.getLogger('api_server')

# --- FastAPI 應用實例 ---
app = FastAPI(title="奇門遁甲 API", version="1.0")

# --- 中介軟體 (Middleware) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 整合模組化路由 ---
# 我們保留 ui.py 以便未來擴充，但目前它可能是空的
from api.routes import ui
app.include_router(ui.router, tags=["UI"])

# --- 靜態檔案 ---
if not STATIC_DIR.exists():
    log.warning(f"靜態檔案目錄 {STATIC_DIR} 不存在。")
else:
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# --- API 端點 ---
@app.get("/", response_class=HTMLResponse)
async def serve_main_page(request: Request):
    """根端點，提供專案的中心主頁 (main.html)。"""
    html_file_path = STATIC_DIR / "main.html"
    if not html_file_path.is_file():
        return HTMLResponse(content="<h1>主頁檔案 (main.html) 找不到。</h1>", status_code=404)
    return HTMLResponse(content=html_file_path.read_text(encoding="utf-8"), status_code=200)

@app.get("/api/health")
async def health_check():
    """提供一個簡單的健康檢查端點。"""
    return {"status": "ok", "message": "API Server is running."}

# --- 主程式啟動 ---
if __name__ == "__main__":
    import uvicorn
    import argparse

    parser = argparse.ArgumentParser(description="奇門遁甲 API 伺服器")
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="伺服器監聽的埠號"
    )
    args, _ = parser.parse_known_args()

    log.info("🚀 啟動 API 伺服器...")
    log.info(f"請在瀏覽器中開啟 http://127.0.0.1:{args.port}")
    uvicorn.run(app, host="0.0.0.0", port=args.port)
