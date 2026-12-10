#!/usr/bin/env bash
# Simulation/precheck dependencies inside hpretl/iic-osic-tools:2026.07.
# Physical implementation uses the official LibreLane container (harden.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
unset PYTHONPATH
mkdir -p .tools
if [[ ! -f tt/tt_tool.py ]]; then
    git clone https://github.com/TinyTapeout/tt-support-tools.git tt
    git -C tt checkout 76fd03a5b3f83f2dedb358d35bf6daa1874f5e4c
fi
python3 -m venv .tools/verify
.tools/verify/bin/python -m pip install -r tt/precheck/requirements.txt 'cocotb==2.1.0'
