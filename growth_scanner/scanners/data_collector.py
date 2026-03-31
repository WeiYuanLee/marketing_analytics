"""
成長股驗證掃描系統 - 資料收集模組
使用公開資料來源追蹤產業動態
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any
import asyncio

# 嘗試導入 web search 工具
try:
    from tools import web_search, web_fetch
    HAS_WEB_TOOLS = True
except ImportError:
    HAS_WEB_TOOLS = False
    print("警告: 無法導入 web 工具，將使用模擬數據")

class DataCollector:
    """收集產業資訊"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    async def search_news(self, query: str, count: int = 5) -> List[Dict]:
        """搜尋相關新聞"""
        if not HAS_WEB_TOOLS:
            return []
        
        try:
            results = web_search(
                query=query,
                count=count,
                freshness="pw"  # 過去一週
            )
            return results if results else []
        except Exception as e:
            print(f"搜尋錯誤: {e}")
            return []
    
    async def fetch_article(self, url: str) -> str:
        """擷取文章內容"""
        if not HAS_WEB_TOOLS:
            return ""
        
        try:
            result = web_fetch(url=url, maxChars=3000)
            return result if result else ""
        except Exception as e:
            print(f"擷取錯誤: {e}")
            return ""
    
    def save_data(self, filename: str, data: Any):
        """儲存資料到 JSON"""
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_data(self, filename: str) -> Any:
        """載入資料"""
        filepath = os.path.join(self.data_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None


# 產業別搜尋關鍵字
SECTOR_QUERIES = {
    "AI散熱_液冷": [
        "液冷散熱 AI伺服器 滲透率 2024 2025",
        "浸沒式冷卻 供應鏈 出貨",
        "雙鴻 奇鋐 散熱營收 法說",
        "AI資料中心 散熱解決方案"
    ],
    "矽光子_CPO": [
        "矽光子 CPO 共封裝 光學",
        "聯亞 全新 光甜甜圈 出貨",
        "台積電 CoWoS 光學封裝",
        "400G 800G 光模組 需求"
    ],
    "AI_PC手機": [
        "AI PC 滲透率 Copilot+",
        "Arm PC 高通 聯發科 AI手機",
        "NPU 神經網路處理器 出貨",
        "AI Edge 終端裝置 趨勢"
    ],
    "資料中心供電": [
        "AI伺服器 供電 配電 訂單",
        "台達電 資料中心 營收",
        "UPS 變壓器 擴產 AI",
        "資料中心電力需求 成長"
    ],
    "低軌衛星": [
        "低軌衛星 Starlink 台灣供應鏈",
        "衛星通訊 訂單 出貨",
        "OneWeb Starlink 地面站",
        "台灣 衛星廠 營收"
    ]
}


async def collect_sector_data(collector: DataCollector, sector_name: str) -> Dict:
    """收集特定產業的資料"""
    queries = SECTOR_QUERIES.get(sector_name, [])
    results = {
        "sector": sector_name,
        "timestamp": datetime.now().isoformat(),
        "news": [],
        "insights": []
    }
    
    for query in queries:
        news = await collector.search_news(query)
        if news:
            results["news"].extend(news)
    
    # 去除重複
    seen = set()
    unique_news = []
    for item in results["news"]:
        if item.get('url') not in seen:
            seen.add(item.get('url'))
            unique_news.append(item)
    
    results["news"] = unique_news[:10]  # 最多10則
    
    return results


async def run_full_collection():
    """執行完整資料收集"""
    collector = DataCollector()
    
    all_data = {
        "last_updated": datetime.now().isoformat(),
        "sectors": {}
    }
    
    for sector in SECTOR_QUERIES.keys():
        print(f"收集 {sector} 資料...")
        data = await collect_sector_data(collector, sector)
        all_data["sectors"][sector] = data
    
    collector.save_data("sector_news.json", all_data)
    print("資料收集完成!")
    return all_data


if __name__ == "__main__":
    # 測試
    result = asyncio.run(run_full_collection())
    print(json.dumps(result, ensure_ascii=False, indent=2)[:500])