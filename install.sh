set -e 

# Name of the CLI command
CLI_NAME="cme"

# User install — goes to ~/.local/bin
# TARGET_DIR="$HOME/.local/bin"
# mkdir -p "$TARGET_DIR"

pipx install --user --editable .

echo "✅ Installed 'cme' CLI"
