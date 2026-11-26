#!/bin/bash
# 股神数据环境安装脚本。在能联网的机器上执行一次即可。
set -e
TOOLS_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$TOOLS_DIR/.venv"
PY=""
for c in python3.11 python3.12 python3.10; do command -v $c >/dev/null 2>&1 && { PY=$c; break; }; done
[ -z "$PY" ] && { echo "需要 python3.10~3.12"; exit 1; }
echo "用 $PY 建 venv: $VENV"
"$PY" -m venv "$VENV"
"$VENV/bin/pip" install --upgrade pip -q
"$VENV/bin/pip" install akshare pandas
"$VENV/bin/python" -c "import akshare; print('akshare', akshare.__version__)"
echo "完成。测试: $VENV/bin/python $TOOLS_DIR/stocksage_data.py quote 600519"