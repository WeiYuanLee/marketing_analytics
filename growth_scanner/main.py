#!/usr/bin/env python3
"""
成長股驗證掃描系統 - 主程式
每週自動執行掃描並產出報告
"""

import asyncio
import json
import sys
import os
from datetime import datetime
from pathlib import Path
from typing import Dict

# 添加路徑
sys.path.insert(0, str(Path(__file__).parent))

from scanners.data_collector import DataCollector, SECTOR_QUERIES, collect_sector_data
from scanners.analyzer import GrowthAnalyzer, generate_sample_data
from scanners.report_generator import ReportGenerator


class GrowthScanner:
    """成長股掃描系統主控"""
    
    def __init__(self, use_mock: bool = True):
        self.use_mock = use_mock
        self.collector = DataCollector()
        self.analyzer = GrowthAnalyzer()
        self.generator = ReportGenerator()
    
    async def run(self):
        """執行完整掃描流程"""
        print("🚀 開始成長股驗證掃描...")
        print("="*50)
        
        # Step 1: 資料收集
        print("\n📥 Step 1: 收集產業資料...")
        
        if self.use_mock:
            print("⚠️ 使用模擬數據 (use_mock=True)")
            sector_data = generate_sample_data()
        else:
            try:
                sector_data = await self._collect_real_data()
            except Exception as e:
                print(f"⚠️ 資料收集失敗: {e}")
                print("切換到模擬數據...")
                sector_data = generate_sample_data()
        
        # Step 2: 分析數據
        print("\n📊 Step 2: 分析產業資料...")
        analysis = self.analyzer.analyze_all(sector_data)
        
        # Step 3: 產生報告
        print("\n📝 Step 3: 產生每週報告...")
        report_path = self.generator.save_report(analysis)
        
        # 顯示報告
        print("\n" + "="*50)
        print("✅ 掃描完成!")
        print(f"📁 報告儲存: {report_path}")
        print("="*50)
        
        return analysis, report_path
    
    async def _collect_real_data(self) -> Dict:
        """收集真實資料"""
        all_data = {
            "last_updated": datetime.now().isoformat(),
            "sectors": {}
        }
        
        for sector in SECTOR_QUERIES.keys():
            data = await collect_sector_data(self.collector, sector)
            all_data["sectors"][sector] = data
        
        return all_data
    
    def generate_sample_report(self) -> str:
        """產生範例報告"""
        sample = generate_sample_data()
        analysis = self.analyzer.analyze_all(sample)
        return self.generator.generate_markdown(analysis)


async def main():
    """主程式入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="成長股驗證掃描系統")
    parser.add_argument("--mock", action="store_true", default=True, 
                        help="使用模擬數據")
    parser.add_argument("--real", action="store_true", 
                        help="嘗試取得真實資料")
    parser.add_argument("--sample", action="store_true",
                        help="僅顯示範例報告")
    
    args = parser.parse_args()
    
    scanner = GrowthScanner(use_mock=not args.real)
    
    if args.sample:
        print(scanner.generate_sample_report())
    else:
        analysis, path = await scanner.run.run()
        print("\n📄 報告內容:")
        print("-"*50)
        print(scanner.generate_sample_report())


if __name__ == "__main__":
    # 預設執行：顯示範例報告
    scanner = GrowthScanner(use_mock=True)
    report = scanner.generate_sample_report()
    
    # 儲存範例報告
    with open("reports/sample_report.md", "w", encoding="utf-8") as f:
        f.write(report)
    
    print(report)
    print("\n" + "="*50)
    print("📁 範例報告已儲存: reports/sample_report.md")