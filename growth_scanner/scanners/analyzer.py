"""
成長股驗證掃描系統 - 分析引擎
分析產業數據並偵測「微小變化」
"""

from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import json

@dataclass
class Signal:
    """偵測到的訊號"""
    type: str           # 信號類型
    description: str    # 描述
    data: Dict          # 佐證數據
    confidence: float   # 信心度 0-1
    stage: str          # 滲透率階段

@dataclass  
class StockWatch:
    """值得關注的股票"""
    ticker: str
    name: str
    reason: str
    stage: str

class GrowthAnalyzer:
    """分析產業數據，偵測微小變化"""
    
    def __init__(self):
        self.stages = {
            "萌芽": (0, 5),
            "成長": (5, 20),
            "爆發": (20, 100)
        }
    
    def determine_stage(self, penetration: float) -> str:
        """判斷滲透率階段"""
        for stage, (low, high) in self.stages.items():
            if low <= penetration < high:
                return stage
        return "萌芽" if penetration < 5 else "爆發"
    
    def analyze_liquid_cooling(self, news: List[Dict]) -> Dict:
        """分析 AI 散熱/液冷"""
        signals = []
        
        # 關鍵詞分析
        keywords_positive = ["滲透率", "出貨", "成長", "擴產", "訂單", "爆發", "需求"]
        keywords_negative = ["庫存", "衰退", "砍單", "放缓"]
        
        for item in news:
            title = item.get('title', '').lower()
            snippet = item.get('snippet', '').lower()
            text = title + snippet
            
            for kw in keywords_positive:
                if kw in text:
                    signals.append(Signal(
                        type="產品滲透",
                        description=f"偵測到「{kw}」關鍵字",
                        data=item,
                        confidence=0.7,
                        stage="成長"
                    ))
        
        return {
            "sector": "AI散熱_液冷",
            "signals": signals,
            "stage": "成長" if len(signals) > 0 else "萌芽",
            "penetration_estimate": 8.0,  # 估計滲透率
            "stocks": self._get_liquid_cooling_stocks()
        }
    
    def _get_liquid_cooling_stocks(self) -> List[StockWatch]:
        """液冷散熱相關股票"""
        return [
            StockWatch("3324.TW", "雙鴻", "液冷散熱龍頭，AI伺服器散熱", "成長"),
            StockWatch("3017.TW", "奇鋐", "散熱模組，佈局液冷", "成長"),
            StockWatch("6133.TW", "健策", "均熱片，散熱解決方案", "萌芽"),
            StockWatch("6703.TW", "力致", "散熱風扇，液冷應用", "萌芽"),
            StockWatch("2308.TW", "台達電", "資料中心供電散熱", "成長")
        ]
    
    def analyze_cpo(self, news: List[Dict]) -> Dict:
        """分析矽光子/CPO"""
        signals = []
        
        cpo_keywords = ["CPO", "共封裝", "光學封裝", "矽光子", "800G", "光模組"]
        
        for item in news:
            text = (item.get('title', '') + item.get('snippet', '')).lower()
            
            for kw in cpo_keywords:
                if kw in text:
                    signals.append(Signal(
                        type="新技術採用",
                        description=f"CPO/{kw}有新進展",
                        data=item,
                        confidence=0.6,
                        stage="萌芽"
                    ))
        
        return {
            "sector": "矽光子_CPO",
            "signals": signals,
            "stage": "萌芽",
            "penetration_estimate": 2.0,
            "stocks": [
                StockWatch("3081.TW", "聯亞", "矽光子公司，VCSEL", "萌芽"),
                StockWatch("2455.TW", "全新", "光耦合器，布局光學", "萌芽"),
                StockWatch("3234.TW", "光環", "光纖產品", "萌芽"),
                StockWatch("3313.TW", "波若威", "光學元件", "萌芽")
            ]
        }
    
    def analyze_ai_pc(self, news: List[Dict]) -> Dict:
        """分析 AI PC/手機"""
        signals = []
        
        keywords = ["AI PC", "Copilot", "NPU", "Arm PC", "AI手機", "Edge AI"]
        
        for item in news:
            text = (item.get('title', '') + item.get('snippet', '')).lower()
            
            for kw in keywords:
                if kw in text:
                    signals.append(Signal(
                        type="新產品採用",
                        description=f"{kw}趨勢持續",
                        data=item,
                        confidence=0.7,
                        stage="成長"
                    ))
        
        return {
            "sector": "AI_PC手機",
            "signals": signals,
            "stage": "成長",
            "penetration_estimate": 12.0,
            "stocks": [
                StockWatch("2454.TW", "聯發科", "AI手機晶片，Edge AI", "成長"),
                StockWatch("2382.TW", "廣達", "AI PC代工", "成長"),
                StockWatch("2357.TW", "華碩", "AI PC品牌", "成長"),
                StockWatch("2353.TW", "宏碁", "AI PC", "成長")
            ]
        }
    
    def analyze_datacenter_power(self, news: List[Dict]) -> Dict:
        """分析資料中心供電"""
        signals = []
        
        keywords = ["資料中心", "供電", "UPS", "配電", "擴產", "訂單"]
        
        for item in news:
            text = (item.get('title', '') + item.get('snippet', '')).lower()
            
            for kw in keywords:
                if kw in text:
                    signals.append(Signal(
                        type="資本支出",
                        description=f"資料中心{kw}動能",
                        data=item,
                        confidence=0.8,
                        stage="成長"
                    ))
        
        return {
            "sector": "資料中心供電",
            "signals": signals,
            "stage": "成長",
            "penetration_estimate": 15.0,
            "stocks": [
                StockWatch("2308.TW", "台達電", "資料中心供電散熱", "爆發"),
                StockWatch("3231.TW", "光寶科", "電源供應器", "成長"),
                StockWatch("6287.TW", "元山", "散熱風扇", "萌芽"),
                StockWatch("1516.TW", "伸興", "馬達，散熱", "萌芽")
            ]
        }
    
    def analyze_satellite(self, news: List[Dict]) -> Dict:
        """分析低軌衛星"""
        signals = []
        
        keywords = ["低軌衛星", "Starlink", "OneWeb", "衛星", "LEO"]
        
        for item in news:
            text = (item.get('title', '') + item.get('snippet', '')).lower()
            
            for kw in keywords:
                if kw in text:
                    signals.append(Signal(
                        type="新興市場",
                        description=f"低軌衛星{kw}",
                        data=item,
                        confidence=0.5,
                        stage="萌芽"
                    ))
        
        return {
            "sector": "低軌衛星",
            "signals": signals,
            "stage": "萌芽",
            "penetration_estimate": 3.0,
            "stocks": [
                StockWatch("2347.TW", "聯強", "Starlink代理商", "萌芽"),
                StockWatch("3138.TW", "耀登", "天線，衛星通訊", "萌芽"),
                StockWatch("2340.TW", "台揚", "衛星設備", "萌芽"),
                StockWatch("2313.TW", "華通", "PCB，衛星", "萌芽")
            ]
        }
    
    def analyze_all(self, sector_data: Dict) -> Dict:
        """分析所有產業"""
        results = {
            "report_date": datetime.now().strftime("%Y-%m-%d"),
            "sectors": []
        }
        
        # 對每個產業進行分析
        analyzers = {
            "AI散熱_液冷": self.analyze_liquid_cooling,
            "矽光子_CPO": self.analyze_cpo,
            "AI_PC手機": self.analyze_ai_pc,
            "資料中心供電": self.analyze_datacenter_power,
            "低軌衛星": self.analyze_satellite
        }
        
        for sector_name, analyzer in analyzers.items():
            news = sector_data.get("sectors", {}).get(sector_name, {}).get("news", [])
            result = analyzer(news)
            results["sectors"].append(result)
        
        return results


def generate_sample_data() -> Dict:
    """生成範例數據（當無法取得真實新聞時）"""
    return {
        "sectors": {
            "AI散熱_液冷": {
                "news": [
                    {"title": "雙鴻Q3營收創新高 液冷散熱出貨增", "snippet": "AI伺服器液冷滲透率提升到10%", "url": "https://example.com/1"},
                    {"title": "奇鋐斥資20億擴建液冷產線", "snippet": "看好2025年AI散熱需求", "url": "https://example.com/2"}
                ]
            },
            "矽光子_CPO": {
                "news": [
                    {"title": "聯亞CPO產品開始小量出貨", "snippet": "800G光模組需求增加", "url": "https://example.com/3"}
                ]
            },
            "AI_PC手機": {
                "news": [
                    {"title": "AI PC滲透率明年上看20%", "snippet": "Copilot+認證機種增加", "url": "https://example.com/4"},
                    {"title": "聯發科AI手機晶片市佔提升", "snippet": "Edge AI應用普及", "url": "https://example.com/5"}
                ]
            },
            "資料中心供電": {
                "news": [
                    {"title": "台達電AI資料中心訂單滿載", "snippet": "營收連3季創高", "url": "https://example.com/6"},
                    {"title": "光寶科擴增AI伺服器供電產能", "snippet": "訂單能見度看到2026", "url": "https://example.com/7"}
                ]
            },
            "低軌衛星": {
                "news": [
                    {"title": "Starlink持續布局台灣市場", "snippet": "地面設備訂單增", "url": "https://example.com/8"}
                ]
            }
        }
    }


if __name__ == "__main__":
    # 測試分析引擎
    sample_data = generate_sample_data()
    analyzer = GrowthAnalyzer()
    result = analyzer.analyze_all(sample_data)
    print(json.dumps(result, ensure_ascii=False, indent=2))