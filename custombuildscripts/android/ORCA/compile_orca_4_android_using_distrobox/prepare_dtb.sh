#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd ~
cp "$SCRIPT_DIR/..//compile_ORCA_4android.sh" ~
chmod +x "compile_ORCA_4android.sh"
./compile_ORCA_4android.sh

