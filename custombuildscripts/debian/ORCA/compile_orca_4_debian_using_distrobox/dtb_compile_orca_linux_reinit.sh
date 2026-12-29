#!/usr/bin/env bash

SCRIPT="${BASH_SOURCE[0]}"
echo "[ Info ] $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"


# distrobox-linux-build.sh - One-click Distrobox environment (Linux build, PyInstaller)
#
# ============================ CONFIGURATION ================================
NAME="dtb_compile_orca_linux"
IMAGE="ubuntu:22.04"                       # oldest glibc you want to support
HOME_BASE="$HOME/distrobox-homes"          # separate home directories live here
SETUP_SCRIPT="$SCRIPT_DIR/prepare_dtb.sh"
CONTAINER_PASSWORD=""                      # empty = do not set a password
CONTAINER_HOME="$HOME_BASE/$NAME"
CHOICE=""
PROMPT_COLOR="1;33"                        # ANSI color for the container prompt (1;33 = bold yellow)
# ==========================================================================

set -euo pipefail

trap 'echo; echo "ERROR in line $LINENO (command: $BASH_COMMAND)"; pause' ERR

function pause()
{
    if [[ -t 0 ]]; then
        read -r -p "Press Enter to close ..." _ || true
    fi
}

# Returns 0 if a container with the configured name already exists
function exists()
{
    distrobox list --no-color 2>/dev/null | awk -F'|' 'NR>1 {gsub(/ /,"",$2); print $2}' | grep -qx "$NAME"
}

function seed_history()
{
    local hist="$CONTAINER_HOME/.bash_history"
    local cmd="./compile_ORCA_4debian.sh"

    touch "$hist"
    grep -qxF "$cmd" "$hist" || echo "$cmd" >> "$hist"
}

# Removes an existing container and its home, then creates a fresh one
function create_container()
{
    echo "[ Info ] Removing old environment"
    if exists; then
        distrobox stop --yes "$NAME" 2>/dev/null || true
        distrobox rm --force --yes "$NAME"
    fi
    rm -rf -- "$CONTAINER_HOME"

    echo "[ Info ] Creating new environment (separate home: $CONTAINER_HOME)"
    mkdir -p "$CONTAINER_HOME"
    distrobox create --yes --pull --name "$NAME" --image "$IMAGE" --home "$CONTAINER_HOME"

    echo "== Initializing container (takes a while on first run)"
    distrobox enter "$NAME" -- true

    # The user inside the container is automatically your host user (sudo without password)
    if [[ -n "$CONTAINER_PASSWORD" ]]; then
        echo "[ Info ] Setting password"
        printf '%s:%s\n' "$USER" "$CONTAINER_PASSWORD" | distrobox enter --no-tty "$NAME" -- sudo chpasswd
    fi
}

# Writes a colored prompt block into the container's .bashrc (replaces an older block)
function install_prompt()
{
    local rc="$CONTAINER_HOME/.bashrc"
    local begin="# >>> distrobox prompt >>>"
    local end="# <<< distrobox prompt <<<"

    touch "$rc"
    sed -i "/$begin/,/$end/d" "$rc"

    {
        echo "$begin"
        printf "DBX_PROMPT_COLOR='%s'\n" "$PROMPT_COLOR"
        cat <<'EOF'
if [ -n "$CONTAINER_ID" ]; then
    PS1='\[\e[${DBX_PROMPT_COLOR}m\][$CONTAINER_ID] \u@\h\[\e[0m\]:\[\e[1;34m\]\w\[\e[0m\]\$ '
fi
EOF
        echo "$end"
    } >> "$rc"
}

# Runs the setup script inside the container
function run_setup_script()
{
    echo "[ Info ] Running setup script: $SETUP_SCRIPT"

    # distrobox-enter evaluates the command via eval and would resolve $ variables
    # in it too early. Therefore the logic lives in a small file in the container
    # home, and only its path is passed.
    cat > "$CONTAINER_HOME/run-setup.sh" <<EOF
#!/usr/bin/env bash
set -euo pipefail
S='$SETUP_SCRIPT'
# If the host path is not visible inside the container, reach it via /run/host
[ -f "\$S" ] || S="/run/host\$S"
# Start in the home directory like under WSL (your script uses ~ and ./)
cd "\$HOME"
exec bash "\$S"
EOF
    chmod +x "$CONTAINER_HOME/run-setup.sh"
    distrobox enter "$NAME" -- bash "$CONTAINER_HOME/run-setup.sh"
}

# Safety check: never operate on an empty path, "/" or the real home directory
case "$CONTAINER_HOME" in ""|"/"|"$HOME"|"$HOME/")
        echo "[Error] Unsafe home path: $CONTAINER_HOME"
        exit 1
        ;;
esac

if ! command -v distrobox >/dev/null 2>&1; then
    echo "[Error] distrobox is missing:  sudo apt install distrobox podman"
    pause
    exit 1
fi


if [[ ! -f "$SETUP_SCRIPT" ]]; then
	echo "[Error] Setup script not found: $SETUP_SCRIPT"
    pause
    exit 1
fi
create_container
run_setup_script
install_prompt
seed_history

echo
echo "[ Info ] Opening shell in '$NAME' (leave with 'exit')."
distrobox enter "$NAME"
