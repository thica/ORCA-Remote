# -NoShell: run only the build and return its exit code (for PyCharm external tools / non interactive consoles)
param([switch]$NoShell)

$WSL_NAME = "Ubuntu-26.04_Android_Build"

# Close a running session of this distribution (harmless if it is not running)
& wsl.exe -t $WSL_NAME 2>&1 | Out-Null

if ($NoShell) {
    # Run the build script in the WSL home directory and pass its exit code back
    & wsl.exe -d $WSL_NAME --cd ~ -- bash -c "./compile_ORCA_4android.sh"
    exit $LASTEXITCODE
}

# Start a new interactive session in the WSL home directory.
# The window stays open until you type "exit".
# Run the build script in the WSL home directory, then stay in an interactive shell
& wsl.exe -d $WSL_NAME --cd ~ -- bash -c "./compile_ORCA_4android.sh; exec bash"
