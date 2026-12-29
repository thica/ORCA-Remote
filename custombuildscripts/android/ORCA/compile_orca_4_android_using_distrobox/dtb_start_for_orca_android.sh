#!/usr/bin/env bash

SCRIPT="${BASH_SOURCE[0]}"
echo "[ Info ] $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')"

# ============================ CONFIGURATION ================================
NAME="dtb_compile_orca_android"
distrobox enter "$NAME"
