"""
成長股驗證掃描系統 - 報告生成器
產出每週 Markdown 報告
"""

from datetime import datetime
from typing import Dict, List
import os

class ReportGenerator:
    """生成每週報告"""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_markdown(self, analysis: Dict) -> str:
        """產生 Markdown 報告"""
        
        md = []
        md.append("# 🚀 成長股驗證掃描 - 每週報告")
        md.append("")
        md.append(f"**報告日期**: {analysis.get('report_date', datetime.now().strftime('%Y-%m-%d'))}")
        md.append("")
        md.append("---")
        md.append("")
        
        # 產業分析
        sectors = analysis.get("sectors", [])
        
        for sector in sectors:
            md.extend(self._format_sector(sector))
            md.append("")
        
        # 總結
        md.append("---")
        md.append("")
        md.append("## 📊 總結與建議")
        md.append("")
        
        # 統計
        stages = {}
        for s in sectors:
            stage = s.get("stage", "未知")
            stages[stage] = stages.get(stage, 0) + 1
        
        md.append("### 滲透率階段分布")
        md.append("")
        for stage, count in sorted(stages.items()):
            emoji = {"萌芽": "🌱", "成長": "🌿", "爆發": "🔥"}.get(stage, "⚪")
            md.append(f"- **{emoji} {stage}**: {count} 個產業")
        md.append("")
        
        # 值得關注股票清單
        md.append("### 值得關注的股票清單")
        md.append("")
        md.append("| 產業 | 股票代碼 | 名稱 | 原因 | 階段 |")
        md.append("|------|----------|------|------|------|")
        
        for sector in sectors:
            for stock in sector.get("stocks", [])[:3]:  # 每個產業最多3檔
                md.append(f"| {sector['sector']} | {stock.ticker} | {stock.name} | {stock.reason} | {stock.stage} |")
        
        md.append("")
        md.append("---")
        md.append("")
        md.append("*本報告由 Growth Scanner 自動生成*")
        
        return "\n".join(md)
    
    def _format_sector(self, sector: Dict) -> List[str]:
        """格式化單一產業報告"""
        md = []
        
        sector_name = sector.get("sector", "未知")
        stage = sector.get("stage", "未知")
        penetration = sector.get("penetration_estimate", 0)
        
        # 階段圖示
        stage_emoji = {"萌芽": "🌱", "成長": "🌿", "爆發": "🔥"}.get(stage, "⚪")
        
        md.append(f"## {stage_emoji} {sector_name}")
        md.append("")
        md.append(f"**滲透率階段**: {stage} (估計 {penetration}%)")
        md.append("")
        
        # 偵測到的變化
        signals = sector.get("signals", [])
        
        if signals:
            md.append("### 🔍 偵測到的微小變化")
            md.append("")
            
            for sig in signals[:5]:
                md.append(f"- **{sig.type}**: {sig.description}")
                if sig.data.get('title'):
                    md.append(f"  - 新聞: {sig.data['title']}")
            md.append("")
        else:
            md.append("### 🔍 偵測到的微小變化")
            md.append("")
            md.append("*暫無明顯變化訊號*")
            md.append("")
        
        # 股票清單
        md.append("### 📈 值得關注的股票")
        md.append("")
        
        for stock in sector.get("stocks", []):
            stage_icon = {"萌芽": "🌱", "成長": "🌿", "爆發": "🔥"}.get(stock.stage, "⚪")
            md.append(f"- **{stock.ticker} {stock.name}** {stage_icon}")
            md.append(f"  - {stock.reason}")
        
        return md
    
    def save_report(self, analysis: Dict, filename: str = None) -> str:
        """儲存報告"""
        if filename is None:
            date = datetime.now().strftime("%Y%m%d")
            filename = f"weekly_report_{date}.md"
        
        filepath = os.path.join(self.output_dir, filename)
        
        content = self.generate_markdown(analysis)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


# 測試報告生成
if __name__ == "__main__":
    from scanners.analyzer import generate_sample_data, GrowthAnalyzer
    
    # 生成範例分析
    sample = generate_sample_data()
    analyzer = GrowthAnalyzer()
    analysis = analyzer.analyze_all(sample)
    
    # 產生報告
    generator = ReportGenerator()
    md = generator.generate_markdown(analysis)
    
    print(md)
    print("\n" + "="*50)
    print("報告已儲存到:", generator.save_report(analysis))