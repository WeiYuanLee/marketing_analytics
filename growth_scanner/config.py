# Growth Stock Scanner - Configuration
# 追蹤標的產業

TRACKED_SECTORS = {
    "AI散熱_液冷": {
        "keywords": ["液冷", "浸沒式", "散熱", "冷卻", "thermal", "cooling", "liquid"],
        "companies": ["雙鴻", "奇鋐", "健策", "力致", "台達電", "高力", "ADATA"],
        "indicators": ["滲透率", "出貨", "營收成長", "毛利率"]
    },
    "矽光子_CPO": {
        "keywords": ["矽光子", "CPO", "共封裝", "光學", " photonic", "co-packaged"],
        "companies": ["聯亞", "全新", "光環", "波若威", "聯鈞", "台積電", "日月光"],
        "indicators": ["CPO出貨", "光學元件", "營收"]
    },
    "AI_PC手機": {
        "keywords": ["AI PC", "AI手機", "Arm PC", "Copilot", "NPU", "Edge AI"],
        "companies": ["高通", "聯發科", "英特爾", "AMD", "華碩", "宏碁", "仁寶", "和碩"],
        "indicators": ["AI PC滲透率", "NPU出貨", "AI手機"]
    },
    "資料中心供電": {
        "keywords": ["資料中心", "供電", "UPS", "變壓器", "配電", "datacenter", "power"],
        "companies": ["台達電", "光寶科", "康舒", "東元", "大同", "華城", "士電"],
        "indicators": ["訂單能見度", "AI伺服器供電", "擴產"]
    },
    "低軌衛星": {
        "keywords": ["低軌衛星", "Starlink", "OneWeb", "衛星", "LEO", "satellite"],
        "companies": ["聯強", "耀登", "同協", "盟立", "台揚", "升達科", "華通", "嘉基"],
        "indicators": ["訂單", "出貨", "認證"]
    }
}

# 滲透率階段閾值
PENETRATION_STAGES = {
    "萌芽": (0, 5),      # 0-5%
    "成長": (5, 20),     # 5-20%
    "爆發": (20, 100)    # 20%+
}

# 報告輸出路徑
OUTPUT_DIR = "reports"
DATA_DIR = "data"