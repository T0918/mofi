from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse
import sxtwl
import logging
from pathlib import Path

router = APIRouter()
log = logging.getLogger(__name__)

# --- 天干地支對照表 ---
Gan = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
Zhi = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# --- 範本設定 ---
SRC_DIR = Path(__file__).resolve().parent.parent.parent
# 為了提供 HTML 頁面，我們需要設定模板引擎
# from fastapi.templating import Jinja2Templates
# templates = Jinja2Templates(directory=str(SRC_DIR / "static"))

@router.get("/api/qimen/calculate")
async def calculate_ganzhi(
    year: int = Query(..., description="陽曆年份"),
    month: int = Query(..., description="陽曆月份"),
    day: int = Query(..., description="陽曆日期")
):
    """
    根據陽曆日期計算天干地支。
    """
    try:
        day_info = sxtwl.fromSolar(year, month, day)

        # 年柱
        year_gz_info = day_info.getYearGZ()
        ygz = Gan[year_gz_info.tg] + Zhi[year_gz_info.dz]

        # 月柱
        month_gz_info = day_info.getMonthGZ()
        mgz = Gan[month_gz_info.tg] + Zhi[month_gz_info.dz]

        # 日柱
        day_gz_info = day_info.getDayGZ()
        dgz = Gan[day_gz_info.tg] + Zhi[day_gz_info.dz]

        # 農曆日期
        lunar_year = day_info.getLunarYear()
        lunar_month = day_info.getLunarMonth()
        lunar_day = day_info.getLunarDay()
        is_leap = "閏" if day_info.isLunarLeap() else ""
        lunar_date_str = f"農曆 {lunar_year}年{is_leap}{lunar_month}月{lunar_day}日"


        return JSONResponse(content={
            "success": True,
            "year_gz": ygz,
            "month_gz": mgz,
            "day_gz": dgz,
            "lunar_date": lunar_date_str,
            "original_query": f"{year}-{month}-{day}"
        })
    except Exception as e:
        log.error(f"日期計算失敗於 {year}-{month}-{day}: {e}", exc_info=True)
        return JSONResponse(status_code=400, content={
            "success": False,
            "error": "日期計算失敗，請檢查輸入的日期是否有效。",
            "details": str(e)
        })

# 我們可以在這裡為新的奇門遁甲系統新增 UI 路由。
# 修正靜態目錄路徑
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
STATIC_DIR = ROOT_DIR / "src" / "static"

@router.get("/qimen", response_class=HTMLResponse)
async def serve_qimen_page(request: Request):
    """提供奇門遁甲排盤的主頁面。"""
    html_file_path = STATIC_DIR / "qimen.html"
    if not html_file_path.is_file():
        return HTMLResponse(content="<h1>奇門遁甲頁面 (qimen.html) 找不到。</h1>", status_code=404)
    return HTMLResponse(content=html_file_path.read_text(encoding="utf-8"), status_code=200)
