#!/bin/bash

# Determine the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Path to the python script
PYTHON_SCRIPT="$PROJECT_ROOT/src/ollama_assistant.py"

# Check if a virtual environment exists in the project root
if [ -d "$PROJECT_ROOT/venv" ]; then
    PYTHON_EXEC="$PROJECT_ROOT/venv/bin/python"
elif [ -d "$HOME/.local/share/ollama-assistant/venv" ]; then
    # Fallback to default install location venv
    PYTHON_EXEC="$HOME/.local/share/ollama-assistant/venv/bin/python"
else
    # Fallback to system python
    PYTHON_EXEC="python3"
fi

# Execute
exec "$PYTHON_EXEC" "$PYTHON_SCRIPT" "$@"
