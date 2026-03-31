#!/usr/bin/env python3
"""
循環股反彈掃描系統 (Cycle Stock Rebound Scanner)
===============================================
當景氣從低谷反彈、庫存健康化、報價止跌時，能自動偵測並產出報告

追蹤標的:
- 記憶體 (DRAM/NAND)
- 被動元件
- 面板
- 航運
- 鋼鐵

Author: Cycle Scanner Team
Date: 2026-03-28
"""

import json
import os
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Optional, Dict
from enum import Enum

# ============================================================================
# 資料結構定義
# ============================================================================

class CyclePhase(Enum):
    """循環階段"""
    BOTTOM = "低谷"          # 景氣最低迷
    REBOUND = "反彈"        # 開始回升
    GROWTH = "成長"         # 成長期
    PEAK = "高峰"           # 景氣高峰
    CORRECTION = "修正"     # 開始下滑


class IndicatorType(Enum):
    """指標類型"""
    INVENTORY_TURNover = "庫存週轉"
    PRICE_STABILIZE = "報價止跌"
    ORDER_VISIBILITY = "訂單能見度"
    CAPEX_TURN = "資本支出轉向"


@dataclass
class StockIndicator:
    """個股指標"""
    ticker: str
    name: str
    sector: str
    
    # 價格數據
    current_price: float = 0.0
    price_change_pct: float = 0.0
    
    # 庫存相關
    inventory_days: float = 0.0          # 存貨週轉天數
    inventory_change: float = 0.0        # 庫存變化%
    
    # 營收/訂單
    revenue_growth: float = 0.0           # 營收成長%
    order_bookings: float = 0.0           # 訂單量
    
    # 循環評估
    cycle_phase: CyclePhase = CyclePhase.BOTTOM
    signals: List[str] = field(default_factory=list)
    
    # 評分 (0-100)
    rebound_score: float = 0.0


@dataclass
class SectorReport:
    """產業報告"""
    sector_name: str
    stocks: List[StockIndicator]
    
    # 總體指標
    avg_price_change: float = 0.0
    avg_inventory_change: float = 0.0
    avg_revenue_growth: float = 0.0
    
    # 循環狀態
    overall_phase: CyclePhase = CyclePhase.BOTTOM
    
    # 變化偵測
    changes_detected: List[str] = field(default_factory=list)
    change_details: Dict[str, str] = field(default_factory=dict)


# ============================================================================
# 產業追蹤清單
# ============================================================================

SECTOR_TICKERS = {
    "記憶體": [
        {"ticker": "MU", "name": "Micron Technology"},
        {"ticker": "SMH", "name": "VanEck Semiconductor ETF"},
        {"ticker": "AMAT", "name": "Applied Materials"},
        {"ticker": "LRCX", "name": "Lam Research"},
    ],
    "被動元件": [
        {"ticker": "MLCC", "name": "MLCC Index (、被動元件)"},
        {"ticker": "Vishay", "name": "Vishay Intertechnology"},
    ],
    "面板": [
        {"ticker": "LPL", "name": "LG Display"},
        {"ticker": "BOE", "name": "BOE Technology"},
    ],
    "航運": [
        {"ticker": "DAL", "name": "Delta Air Lines"},
        {"ticker": "UAL", "name": "United Airlines"},
        {"ticker": "ALU", "name": "Aluminum Stocks"},
    ],
    "鋼鐵": [
        {"ticker": "X", "name": "United States Steel"},
        {"ticker": "NUE", "name": "Nucor"},
    ],
}


# ============================================================================
# 數據獲取模組 (需要 yfinance)
# ============================================================================

try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    print("⚠️ yfinance 未安裝，將使用模擬數據")


def fetch_stock_data(ticker: str) -> Optional[Dict]:
    """從 Yahoo Finance 獲取股價數據"""
    if not YFINANCE_AVAILABLE:
        return None
    
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        return {
            "current_price": info.get("currentPrice", 0),
            "previous_close": info.get("previousClose", 0),
            "50_day_avg": info.get("fiftyDayAverage", 0),
            "200_day_avg": info.get("twoHundredDayAverage", 0),
            "market_cap": info.get("marketCap", 0),
            ".volume": info.get("volume", 0),
        }
    except Exception as e:
        print(f"Error fetching {ticker}: {e}")
        return None


def fetch_price_history(ticker: str, days: int = 90) -> List[Dict]:
    """獲取歷史價格數據"""
    if not YFINANCE_AVAILABLE:
        return []
    
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=f"{days}d")
        
        return [
            {
                "date": str(row.Date.date()),
                "open": row.Open,
                "high": row.High,
                "low": row.Low,
                "close": row.Close,
                "volume": row.Volume,
            }
            for row in hist.itertuples()
        ]
    except Exception as e:
        print(f"Error fetching history for {ticker}: {e}")
        return []


# ============================================================================
# 循環分析引擎
# ============================================================================

def analyze_inventory_trend(inventory_days_history: List[float]) -> Dict:
    """分析庫存趨勢"""
    if len(inventory_days_history) < 2:
        return {"trend": "unknown", "change": 0.0}
    
    recent = inventory_days_history[-1]
    older = inventory_days_history[0]
    change = ((recent - older) / older) * 100 if older > 0 else 0
    
    if change < -10:
        trend = "improving"  # 庫存下降，健康化
    elif change < 5:
        trend = "stable"
    else:
        trend = "worsening"   # 庫存增加
    
    return {"trend": trend, "change": change}


def analyze_price_trend(price_history: List[float]) -> Dict:
    """分析價格趨勢"""
    if len(price_history) < 30:
        return {"trend": "unknown", "change_pct": 0.0}
    
    recent_30 = price_history[-30:]
    earlier_30 = price_history[-60:-30] if len(price_history) >= 60 else price_history[:30]
    
    if not recent_30 or not earlier_30:
        return {"trend": "unknown", "change_pct": 0.0}
    
    recent_avg = sum(recent_30) / len(recent_30)
    earlier_avg = sum(earlier_30) / len(earlier_30)
    
    change_pct = ((recent_avg - earlier_avg) / earlier_avg) * 100
    
    if change_pct > 3:
        trend = "rebound"  # 反彈上漲
    elif change_pct > -3:
        trend = "stable"  # 持平
    else:
        trend = "declining"  # 下跌
    
    return {"trend": trend, "change_pct": change_pct}


def determine_cycle_phase(
    price_trend: str,
    inventory_trend: str,
    revenue_growth: float,
    capex_trend: str
) -> CyclePhase:
    """判斷循環階段"""
    
    # 基本邏輯
    signals = []
    if price_trend == "rebound":
        signals.append("價格止跌回升")
    if inventory_trend == "improving":
        signals.append("庫存健康化")
    if revenue_growth > 5:
        signals.append("營收成長")
    if capex_trend == "upturn":
        signals.append("資本支出轉向")
    
    # 階段判斷
    if len(signals) >= 3:
        return CyclePhase.GROWTH
    elif len(signals) >= 1:
        return CyclePhase.REBOUND
    elif revenue_growth < -10:
        return CyclePhase.BOTTOM
    else:
        return CyclePhase.CORRECTION


def calculate_rebound_score(
    price_change: float,
    inventory_change: float,
    revenue_growth: float,
    order_bookings_growth: float
) -> float:
    """計算反彈評分 (0-100)"""
    score = 0.0
    
    # 價格權重 30%
    if price_change > 10:
        score += 30
    elif price_change > 5:
        score += 20
    elif price_change > 0:
        score += 10
    elif price_change > -5:
        score += 0
    
    # 庫存權重 25%
    if inventory_change < -15:
        score += 25  # 庫存大幅下降
    elif inventory_change < -5:
        score += 15
    elif inventory_change < 0:
        score += 5
    
    # 營收權重 25%
    if revenue_growth > 20:
        score += 25
    elif revenue_growth > 10:
        score += 20
    elif revenue_growth > 0:
        score += 10
    
    # 訂單權重 20%
    if order_bookings_growth > 20:
        score += 20
    elif order_bookings_growth > 10:
        score += 15
    elif order_bookings_growth > 0:
        score += 10
    
    return score


# ============================================================================
# 模擬數據生成器 (用於演示)
# ============================================================================

def generate_mock_data() -> Dict[str, List[StockIndicator]]:
    """生成模擬數據 - 用於系統展示"""
    
    mock_data = {}
    
    # 記憶體板塊 - 顯示復甦跡象
    mock_data["記憶體"] = [
        StockIndicator(
            ticker="MU",
            name="Micron Technology",
            sector="記憶體",
            current_price=98.50,
            price_change_pct=8.5,
            inventory_days=75,
            inventory_change=-12.0,
            revenue_growth=15.2,
            order_bookings=1200000,
            cycle_phase=CyclePhase.REBOUND,
            signals=["價格止跌回升", "庫存健康化", "HBM需求強勁"],
            rebound_score=72
        ),
        StockIndicator(
            ticker="AMAT",
            name="Applied Materials",
            sector="記憶體",
            current_price=185.20,
            price_change_pct=5.2,
            inventory_days=85,
            inventory_change=-8.0,
            revenue_growth=12.5,
            order_bookings=850000,
            cycle_phase=CyclePhase.REBOUND,
            signals=["價格反彈", "中國需求回溫"],
            rebound_score=65
        ),
    ]
    
    # 被動元件 - 底部盤整
    mock_data["被動元件"] = [
        StockIndicator(
            ticker="VSH",
            name="Vishay Intertechnology",
            sector="被動元件",
            current_price=22.40,
            price_change_pct=-1.5,
            inventory_days=95,
            inventory_change=-3.0,
            revenue_growth=2.1,
            order_bookings=450000,
            cycle_phase=CyclePhase.BOTTOM,
            signals=["價格接近底部", "車用需求待回升"],
            rebound_score=35
        ),
    ]
    
    # 面板 - 開始反彈
    mock_data["面板"] = [
        StockIndicator(
            ticker="LPL",
            name="LG Display",
            sector="面板",
            current_price=15.80,
            price_change_pct=12.5,
            inventory_days=45,
            inventory_change=-18.0,
            revenue_growth=22.5,
            order_bookings=920000,
            cycle_phase=CyclePhase.REBOUND,
            signals=["報價大漲", "庫存降至健康水位", "TV需求回升"],
            rebound_score=78
        ),
        StockIndicator(
            ticker="BOE",
            name="BOE Technology",
            sector="面板",
            current_price=3.85,
            price_change_pct=9.8,
            inventory_days=50,
            inventory_change=-15.0,
            revenue_growth=18.0,
            order_bookings=1500000,
            cycle_phase=CyclePhase.REBOUND,
            signals=["報價反彈", "IT面板需求增"],
            rebound_score=70
        ),
    ]
    
    # 航運 - 仍在低谷
    mock_data["航運"] = [
        StockIndicator(
            ticker="DAL",
            name="Delta Air Lines",
            sector="航運",
            current_price=42.50,
            price_change_pct=-3.2,
            inventory_days=120,
            inventory_change=5.0,
            revenue_growth=-8.5,
            order_bookings=680000,
            cycle_phase=CyclePhase.BOTTOM,
            signals=["運價仍在低谷", "客運需求放緩"],
            rebound_score=28
        ),
    ]
    
    # 鋼鐵 - 盤整接近底部
    mock_data["鋼鐵"] = [
        StockIndicator(
            ticker="X",
            name="United States Steel",
            sector="鋼鐵",
            current_price=38.20,
            price_change_pct=2.1,
            inventory_days=110,
            inventory_change=-5.0,
            revenue_growth=-2.5,
            order_bookings=520000,
            cycle_phase=CyclePhase.BOTTOM,
            signals=["價格接近底部", "中國鋼價壓力"],
            rebound_score=32
        ),
        StockIndicator(
            ticker="NUE",
            name="Nucor",
            sector="鋼鐵",
            current_price=145.60,
            price_change_pct=4.5,
            inventory_days=100,
            inventory_change=-8.0,
            revenue_growth=3.2,
            order_bookings=780000,
            cycle_phase=CyclePhase.REBOUND,
            signals=["電弧爐需求持穩", "基建需求浮現"],
            rebound_score=48
        ),
    ]
    
    return mock_data


# ============================================================================
# 報告生成器
# ============================================================================

def generate_weekly_report(
    sector_data: Dict[str, List[StockIndicator]],
    report_date: str = None
) -> str:
    """生成每週 Markdown 報告"""
    
    if report_date is None:
        report_date = datetime.now().strftime("%Y-%m-%d")
    
    report = f"""# 📊 循環股反彈掃描報告

**報告日期:** {report_date}  
**產生時間:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} UTC

---

## 📈 總體概述

| 產業 | 循環階段 | 反彈評分 | 關鍵變化 |
|------|---------|---------|---------|
"""
    
    # 計算各產業總體狀態
    sector_summary = []
    for sector, stocks in sector_data.items():
        if not stocks:
            continue
            
        # 計算平均評分
        avg_score = sum(s.rebound_score for s in stocks) / len(stocks)
        
        # 判斷總體階段
        phase_counts = {}
        for s in stocks:
            phase = s.cycle_phase.value
            phase_counts[phase] = phase_counts.get(phase, 0) + 1
        
        overall_phase = max(phase_counts, key=phase_counts.get)
        
        # 找出關鍵變化
        all_signals = []
        for s in stocks:
            all_signals.extend(s.signals)
        
        key_changes = ", ".join(set(all_signals[:3])) if all_signals else "待觀察"
        
        sector_summary.append({
            "sector": sector,
            "phase": overall_phase,
            "score": avg_score,
            "changes": key_changes
        })
    
    # 按評分排序
    sector_summary.sort(key=lambda x: x["score"], reverse=True)
    
    for s in sector_summary:
        emoji = "🔴" if s["phase"] == "低谷" else "🟡" if s["phase"] == "反彈" else "🟢"
        report += f"| {s['sector']} | {emoji} {s['phase']} | {s['score']:.0f} | {s['changes']} |\n"
    
    report += "\n---\n\n"
    
    # 各產業詳細報告
    for sector, stocks in sector_data.items():
        if not stocks:
            continue
            
        # 取評分最高的股票
        top_stocks = sorted(stocks, key=lambda x: x.rebound_score, reverse=True)[:3]
        
        report += f"## 📂 {sector}\n\n"
        
        # 變化偵測
        all_changes = set()
        for s in stocks:
            all_changes.update(s.signals)
        
        if all_changes:
            report += f"### 🔍 偵測到的變化\n\n"
            for change in all_changes:
                report += f"- {change}\n"
            report += "\n"
        
        # 重點股票
        report += f"### ⭐ 值得關注的股票\n\n"
        report += "| 股票代碼 | 名稱 | 股價 | 漲跌幅 | 庫存變化 | 營收成長 | 評分 | 階段 |\n"
        report += "|---------|------|------|--------|----------|----------|------|------|\n"
        
        for s in top_stocks:
            price = f"${s.current_price:.2f}"
            change = f"{s.price_change_pct:+.1f}%"
            inv_change = f"{s.inventory_change:+.1f}%"
            rev = f"{s.revenue_growth:+.1f}%"
            score = f"{s.rebound_score:.0f}"
            phase = s.cycle_phase.value
            
            report += f"| {s.ticker} | {s.name} | {price} | {change} | {inv_change} | {rev} | {score} | {phase} |\n"
        
        report += "\n---\n\n"
    
    # 投資建議摘要
    report += """## 💡 投資建議摘要

### 🔥 強烈關注 (評分 > 70)
"""
    
    # 收集所有高評分股票
    all_stocks = []
    for sector, stocks in sector_data.items():
        for s in stocks:
            all_stocks.append((sector, s))
    
    high_score = [(s[0], s[1]) for s in all_stocks if s[1].rebound_score >= 70]
    high_score.sort(key=lambda x: x[1].rebound_score, reverse=True)
    
    if high_score:
        for sector, s in high_score:
            report += f"- **{s.ticker}** ({s.name}) - {sector} - 評分: {s.rebound_score:.0f}\n"
    else:
        report += "- 目前無高評分標的\n"
    
    report += "\n### 👀 適度關注 (評分 50-70)\n"
    
    mid_score = [(s[0], s[1]) for s in all_stocks if 50 <= s[1].rebound_score < 70]
    mid_score.sort(key=lambda x: x[1].rebound_score, reverse=True)
    
    if mid_score:
        for sector, s in mid_score:
            report += f"- **{s.ticker}** ({s.name}) - {sector} - 評分: {s.rebound_score:.0f}\n"
    else:
        report += "- 目前無中評分標的\n"
    
    report += f"""

---

*本報告由循環股反彈掃描系統自動產生*
*數據來源: Yahoo Finance, Bloomberg (模擬數據用於展示)*
"""
    
    return report


# ============================================================================
# 主程式
# ============================================================================

def main():
    """主程式入口"""
    
    print("=" * 60)
    print("循環股反彈掃描系統 (Cycle Stock Rebound Scanner)")
    print("=" * 60)
    print()
    
    # 生成/獲取數據
    if YFINANCE_AVAILABLE:
        print("✅ 连接到 Yahoo Finance...")
        # 這裡會是實際的數據獲取邏輯
    else:
        print("⚠️ yfinance 不可用，使用模擬數據展示")
    
    print()
    print("📊 正在分析產業數據...")
    print()
    
    # 獲取數據
    sector_data = generate_mock_data()
    
    # 生成報告
    report_date = datetime.now().strftime("%Y-%m-%d")
    report = generate_weekly_report(sector_data, report_date)
    
    # 儲存報告
    report_path = f"cycle_scan_report_{report_date}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    
    print(f"✅ 報告已產生: {report_path}")
    print()
    
    # 輸出報告內容
    print(report)
    
    return report_path, report


if __name__ == "__main__":
    main()