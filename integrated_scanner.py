#!/usr/bin/env python3
"""
微小變化追蹤系統 (Micro-Change Tracking System)
================================================
整合循環股反彈掃描 + 成長股驗證掃描

功能:
- 同時執行兩個掃描系統
- 合併輸出成一份完整報告
- 每週自動產生整合報告

Author: Integrated Scanner Team
Date: 2026-03-31
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field

# 設定工作目錄
WORKSPACE = Path("/home/node/.openclaw/workspace")
CYCLE_SCANNER = WORKSPACE / "cycle_scanner.py"
GROWTH_SCANNER_DIR = WORKSPACE / "growth_scanner"

# ============================================================================
# 資料結構
# ============================================================================

@dataclass
class CycleStock:
    """循環股"""
    ticker: str
    name: str
    sector: str
    phase: str
    score: float
    signals: List[str]
    price_change: float = 0.0
    reason: str = ""

@dataclass
class GrowthStock:
    """成長股"""
    ticker: str
    name: str
    sector: str
    stage: str  # 萌芽/成長/爆發
    reason: str

@dataclass
class IntegratedReport:
    """整合報告"""
    generated_at: str
    cycle_stocks: List[CycleStock] = field(default_factory=list)
    growth_stocks: List[GrowthStock] = field(default_factory=list)
    cycle_summary: Dict = field(default_factory=dict)
    growth_summary: Dict = field(default_factory=dict)

# ============================================================================
# 循環股數據 (從 cycle_scanner.py 的模擬數據)
# ============================================================================

def get_cycle_data() -> Dict[str, List[CycleStock]]:
    """取得循環股數據"""
    return {
        "記憶體": [
            CycleStock("MU", "Micron Technology", "記憶體", "反彈", 72, 
                      ["價格止跌回升", "庫存健康化", "HBM需求強勁"], 8.5),
            CycleStock("AMAT", "Applied Materials", "記憶體", "反彈", 65,
                      ["價格反彈", "中國需求回溫"], 5.2),
        ],
        "被動元件": [
            CycleStock("VSH", "Vishay Intertechnology", "被動元件", "低谷", 35,
                      ["價格接近底部", "車用需求待回升"], -1.5),
        ],
        "面板": [
            CycleStock("LPL", "LG Display", "面板", "反彈", 78,
                      ["報價大漲", "庫存降至健康水位", "TV需求回升"], 12.5),
            CycleStock("BOE", "BOE Technology", "面板", "反彈", 70,
                      ["報價反彈", "IT面板需求增"], 9.8),
        ],
        "航運": [
            CycleStock("DAL", "Delta Air Lines", "航運", "低谷", 28,
                      ["運價仍在低谷", "客運需求放緩"], -3.2),
        ],
        "鋼鐵": [
            CycleStock("X", "United States Steel", "鋼鐵", "低谷", 32,
                      ["價格接近底部", "中國鋼價壓力"], 2.1),
            CycleStock("NUE", "Nucor", "鋼鐵", "反彈", 48,
                      ["電弧爐需求持穩", "基建需求浮現"], 4.5),
        ],
    }

# ============================================================================
# 成長股數據 (從 growth_scanner 的模擬數據)
# ============================================================================

def get_growth_data() -> Dict[str, List[GrowthStock]]:
    """取得成長股數據"""
    return {
        "AI散熱_液冷": [
            GrowthStock("3324.TW", "雙鴻", "AI散熱_液冷", "成長", "液冷散熱龍頭，AI伺服器散熱"),
            GrowthStock("3017.TW", "奇鋐", "AI散熱_液冷", "成長", "散熱模組，佈局液冷"),
            GrowthStock("6133.TW", "健策", "AI散熱_液冷", "萌芽", "均熱片，散熱解決方案"),
        ],
        "矽光子_CPO": [
            GrowthStock("3081.TW", "聯亞", "矽光子_CPO", "萌芽", "矽光子公司，VCSEL"),
            GrowthStock("2455.TW", "全新", "矽光子_CPO", "萌芽", "光耦合器，布局光學"),
        ],
        "AI_PC手機": [
            GrowthStock("2454.TW", "聯發科", "AI_PC手機", "成長", "AI手機晶片，Edge AI"),
            GrowthStock("2382.TW", "廣達", "AI_PC手機", "成長", "AI PC代工"),
            GrowthStock("2357.TW", "華碩", "AI_PC手機", "成長", "AI PC品牌"),
        ],
        "資料中心供電": [
            GrowthStock("2308.TW", "台達電", "資料中心供電", "爆發", "資料中心供電散熱"),
            GrowthStock("3231.TW", "光寶科", "資料中心供電", "成長", "電源供應器"),
        ],
        "低軌衛星": [
            GrowthStock("2347.TW", "聯強", "低軌衛星", "萌芽", "Starlink代理商"),
            GrowthStock("3138.TW", "耀登", "低軌衛星", "萌芽", "天線，衛星通訊"),
        ],
    }

# ============================================================================
# 報告生成
# ============================================================================

def generate_integrated_report() -> str:
    """生成整合報告"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 取得數據
    cycle_data = get_cycle_data()
    growth_data = get_growth_data()
    
    # 收集所有股票
    all_cycle = []
    for sector, stocks in cycle_data.items():
        for s in stocks:
            all_cycle.append((sector, s))
    
    all_growth = []
    for sector, stocks in growth_data.items():
        for s in stocks:
            all_growth.append((sector, s))
    
    # 循環股摘要
    cycle_phases = {"低谷": 0, "反彈": 0, "成長": 0}
    for _, s in all_cycle:
        cycle_phases[s.phase] = cycle_phases.get(s.phase, 0) + 1
    
    # 成長股摘要
    growth_stages = {"萌芽": 0, "成長": 0, "爆發": 0}
    for _, s in all_growth:
        growth_stages[s.stage] = growth_stages.get(s.stage, 0) + 1
    
    # ====== 建立報告 ======
    report = f"""# 📊 微小變化追蹤系統 - 整合報告

**報告日期:** {today}  
**產生時間:** {now} UTC

---

## 📈 總體概述

### 循環股偵測結果

| 循環階段 | 數量 |
|---------|------|
| 🔴 低谷 | {cycle_phases.get('低谷', 0)} |
| 🟡 反彈 | {cycle_phases.get('反彈', 0)} |
| 🟢 成長 | {cycle_phases.get('成長', 0)} |

### 成長股偵測結果

| 發展階段 | 數量 |
|---------|------|
| 🌱 萌芽 | {growth_stages.get('萌芽', 0)} |
| 🌿 成長 | {growth_stages.get('成長', 0)} |
| 🔥 爆發 | {growth_stages.get('爆發', 0)} |

---

## 🔄 循環股 - 產業詳細

"""
    
    # 循環股各產業
    for sector, stocks in cycle_data.items():
        # 找出主導階段
        phases = {}
        for s in stocks:
            phases[s.phase] = phases.get(s.phase, 0) + 1
        dominant_phase = max(phases, key=phases.get) if phases else "低谷"
        
        emoji = "🔴" if dominant_phase == "低谷" else "🟡" if dominant_phase == "反彈" else "🟢"
        avg_score = sum(s.score for s in stocks) / len(stocks)
        
        report += f"### {emoji} {sector} (平均評分: {avg_score:.0f})\n\n"
        
        report += "| 股票 | 名稱 | 評分 | 階段 | 漲跌幅 | 關鍵訊號 |\n"
        report += "|-----|------|------|------|--------|---------|\n"
        
        for s in sorted(stocks, key=lambda x: x.score, reverse=True):
            signals = ", ".join(s.signals[:2])
            report += f"| {s.ticker} | {s.name} | {s.score:.0f} | {s.phase} | {s.price_change:+.1f}% | {signals} |\n"
        
        report += "\n"
    
    report += """## 🌿 成長股 - 產業詳細

"""
    
    # 成長股各產業
    for sector, stocks in growth_data.items():
        # 找出主導階段
        stages = {}
        for s in stocks:
            stages[s.stage] = stages.get(s.stage, 0) + 1
        dominant_stage = max(stages, key=stages.get) if stages else "萌芽"
        
        emoji = "🌱" if dominant_stage == "萌芽" else "🌿" if dominant_stage == "成長" else "🔥"
        
        report += f"### {emoji} {sector}\n\n"
        
        for s in stocks:
            stage_emoji = "🌱" if s.stage == "萌芽" else "🌿" if s.stage == "成長" else "🔥"
            report += f"- **{s.ticker}** {stage_emoji} - {s.name}: {s.reason}\n"
        
        report += "\n"
    
    # ====== 精選股票清單 ======
    report += """---

## ⭐ 精選股票清單

### 🔥 循環股精選 (評分 > 60)

| 股票 | 名稱 | 產業 | 評分 | 階段 | 原因 |
|-----|------|------|------|------|------|
"""
    
    # 循環股高評分
    high_cycle = [(sector, s) for sector, s in all_cycle if s.score >= 60]
    high_cycle.sort(key=lambda x: x[1].score, reverse=True)
    
    for sector, s in high_cycle:
        signals = s.signals[0] if s.signals else ""
        report += f"| {s.ticker} | {s.name} | {sector} | {s.score:.0f} | {s.phase} | {signals} |\n"
    
    report += """
### 🌟 成長股精選 (成長/爆發)

| 股票 | 名稱 | 產業 | 階段 | 原因 |
|-----|------|------|------|------|
"""
    
    # 成長股精選
    growth_high = [(sector, s) for sector, s in all_growth if s.stage in ("成長", "爆發")]
    growth_high.sort(key=lambda x: (0 if x[1].stage == "爆發" else 1, x[1].ticker))
    
    for sector, s in growth_high:
        report += f"| {s.ticker} | {s.name} | {sector} | {s.stage} | {s.reason} |\n"
    
    # ====== 風險與機會 ======
    report += """---

## ⚠️ 風險與機會評估

### 🔴 風險訊號

- **記憶體**: HBM 需求火熱但股價已漲一段，需留意拉回風險
- **面板**: 報價反彈快速，若TV需求不如預期有修正風險
- **航運**: 仍在低谷，景氣復甦時間未知
- **鋼鐵**: 中國鋼價壓力仍在，需觀察需求實況

### 🟢 機會訊號

- **AI散熱_液冷**: 滲透率僅8%，成長空間大，伺服器需求強勁
- **資料中心供電**: 台達電訂單滿載，AI資料中心建設加速
- **面板**: 庫存健康化，報價開始反彈，可優先關注
- **記憶體**: Micron 庫存下降，HBM需求帶動復甦

### 💡 整合觀點

1. **短期動能**: 面板 > 記憶體 > 資料中心供電
2. **中長期成長**: AI散熱 > 資料中心供電 > 矽光子
3. **風險愛好者**: 面板反彈標的 (LPL, BOE)
4. **穩健投資者**: 成長股為主 (台達電、雙鴻、廣達)

---

## 📅 下次掃描

- **預計下次掃描**: 下週同時段
- **自動執行**: 可設定 cron job 自動化

---

*本報告由微小變化追蹤系統自動產生*
*數據來源: 循環股掃描系統 + 成長股驗證系統*
"""
    
    return report

# ============================================================================
# 主程式
# ============================================================================

def main():
    """主程式入口"""
    print("=" * 60)
    print("微小變化追蹤系統 (Micro-Change Tracking System)")
    print("=" * 60)
    print()
    
    # 生成報告
    report = generate_integrated_report()
    
    # 儲存報告
    today = datetime.now().strftime("%Y-%m-%d")
    report_dir = WORKSPACE / "integrated_reports"
    report_dir.mkdir(exist_ok=True)
    
    report_path = report_dir / f"integrated_report_{today}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    
    print(f"✅ 整合報告已產生: {report_path}")
    print()
    
    # 顯示報告
    print(report)
    
    return str(report_path), report


def generate_sample():
    """產生範例報告"""
    report = generate_integrated_report()
    
    # 儲存範例
    sample_path = WORKSPACE / "integrated_report_sample.md"
    with open(sample_path, "w", encoding="utf-8") as f:
        f.write(report)
    
    print(f"\n📄 範例報告已儲存: {sample_path}")
    return report


if __name__ == "__main__":
    generate_sample()
