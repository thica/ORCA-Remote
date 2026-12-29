$WSL_NAME = "Ubuntu-26.04_Android_Build"

# Close a running session of this distribution (harmless if it is not running)
& wsl.exe -t $WSL_NAME 2>&1 | Out-Null

# Start a new interactive session in the WSL home directory.
# The window stays open until you type "exit".
& wsl.exe -d $WSL_NAME --cd ~
