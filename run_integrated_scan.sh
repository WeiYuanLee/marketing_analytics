#!/bin/bash
# 微小變化追蹤系統 - 自動化腳本
# 設定 crontab 每週執行: 0 9 * * 1 /home/node/.openclaw/workspace/run_integrated_scan.sh

cd /home/node/.openclaw/workspace

echo "=========================================="
echo "微小變化追蹤系統 - 自動化掃描"
echo "執行時間: $(date)"
echo "=========================================="

# 執行整合掃描
python3 integrated_scanner.py

# 取得最新報告
LATEST_REPORT=$(ls -t /home/node/.openclaw/workspace/integrated_reports/integrated_report_*.md | head -1)

if [ -n "$LATEST_REPORT" ]; then
    echo ""
    echo "=========================================="
    echo "最新報告: $LATEST_REPORT"
    echo "=========================================="
fi
