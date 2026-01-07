#!/bin/bash

echo "========================================"
echo "   Ollama Assistant Installer"
echo "========================================"

# Determine project root
PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$PROJECT_ROOT"

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install it."
    exit 1
fi

# Check for Ollama
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama is not found in PATH. Make sure it's installed and running."
    echo "   Install from: https://ollama.com"
fi

# Create Virtual Environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists."
fi

# Install Dependencies
echo "⬇️  Installing Python dependencies..."
./venv/bin/pip install -r requirements.txt

# Check for Tkinter
if ! ./venv/bin/python -c "import tkinter" &> /dev/null; then
    echo "❌ Tkinter is missing."
    echo "   On Debian/Ubuntu: sudo apt install python3-tk"
    echo "   On Fedora: sudo dnf install python3-tkinter"
    echo "   On Arch: sudo pacman -S tk"
    # Don't exit, user might fix it later
fi

# Make scripts executable
chmod +x src/ollama_assistant.py
chmod +x scripts/ollama_launcher.sh

# Create Desktop Entry
echo "🖥️  Creating Desktop Shortcut..."
LAUNCHER_PATH="$PROJECT_ROOT/scripts/ollama_launcher.sh"

cat > OllamaAssistant.desktop <<EOL
[Desktop Entry]
Name=Ollama Assistant
Comment=Local AI Chat with Ollama
Exec=$LAUNCHER_PATH
Icon=utilities-terminal
Terminal=false
Type=Application
Categories=Utility;
EOL

chmod +x OllamaAssistant.desktop

echo "========================================"
echo "✅ Installation Complete!"
echo "========================================"
echo "1. Run directly: ./scripts/ollama_launcher.sh"
echo "2. Desktop Shortcut: Move 'OllamaAssistant.desktop' to ~/.local/share/applications/"
echo "   Command: mv OllamaAssistant.desktop ~/.local/share/applications/"
echo ""
