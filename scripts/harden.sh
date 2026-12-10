#!/usr/bin/env bash
# Run inside ghcr.io/librelane/librelane:3.0.17, or its matching Nix shell.
set -euo pipefail
cd "$(dirname "$0")/.."
export PDK=gf180mcuD STD_CELL_LIBRARY=gf180mcu_fd_sc_mcu7t5v0
: "${PDK_ROOT:=$PWD/.tools/pdks}"
export PDK_ROOT
if [[ ! -f tt/tt_tool.py ]]; then
    git clone https://github.com/TinyTapeout/tt-support-tools.git tt
    git -C tt checkout 76fd03a5b3f83f2dedb358d35bf6daa1874f5e4c
fi
python3 scripts/configure_asic.py
if [[ -e runs/wokwi ]]; then
    echo 'runs/wokwi already exists; move the previous run before rebuilding.' >&2
    exit 1
fi
mkdir -p runs/wokwi
python3 -m librelane --pdk-root "$PDK_ROOT" --pdk gf180mcuD --scl gf180mcu_fd_sc_mcu7t5v0 \
    --run-tag wokwi --force-run-dir runs/wokwi src/config_merged.json
