# Ollama Assistant

A clean, efficient desktop interface for [Ollama](https://ollama.com/), featuring chat history, web search capabilities, and a distraction-free UI. Built with Python and Tkinter.

## Features

*   **Local AI**: Connects to your local Ollama instance (default: `http://localhost:11434`).
*   **Chat History**: Saves and manages multiple conversation threads.
*   **Web Search**: Integrate real-time web results into your chat (powered by DuckDuckGo).
*   **Context Management**: Maintains conversation context (configurable limit).
*   **Modes**: 
    *   *Normal*: Full context and history.
    *   *Ultra-fast*: One-shot queries without history overhead.
*   **Pin to Top**: Keep the window floating above others.

## Prerequisites

1.  **Ollama**: You must have Ollama installed and running.
    *   Install: [ollama.com](https://ollama.com)
    *   Pull a model (default is `qwen2.5:3b`, customizable in `settings.json`):
        ```bash
        ollama pull qwen2.5:3b
        ```
2.  **Python 3**: Ensure Python 3.8+ is installed.
3.  **Tkinter**: The GUI requires Tkinter.
    *   Ubuntu/Debian: `sudo apt install python3-tk`
    *   Fedora: `sudo dnf install python3-tkinter`
    *   Arch: `sudo pacman -S tk`

## Quick Installation

We provide an automated installer script that sets up the virtual environment and creates a desktop shortcut.

1.  Clone or download this repository.
2.  Open a terminal in the folder.
3.  Run the installer:
    ```bash
    chmod +x install.sh
    ./install.sh
    ```

## Manual Installation

If you prefer setting it up manually:

1.  **Create a Virtual Environment**:
    ```bash
    python3 -m venv venv
    ```
2.  **Activate it**:
    ```bash
    source venv/bin/activate
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Run**:
    ```bash
    ./scripts/ollama_launcher.sh
    ```

## Desktop Shortcut

The `install.sh` script creates a file named `OllamaAssistant.desktop` in the root directory.

To make it appear in your system's application menu:

```bash
mv OllamaAssistant.desktop ~/.local/share/applications/
```

Then look for "Ollama Assistant" in your launcher.

## Keyboard Shortcut (Ctrl+Alt+Space)

To launch the assistant instantly with `Ctrl+Alt+Space`, follow these steps (for GNOME/Ubuntu):

1.  Open **Settings** > **Keyboard** > **View and Customize Shortcuts**.
2.  Scroll down and click **Custom Shortcuts**.
3.  Click **Add Shortcut**.
4.  Fill in the details:
    *   **Name**: Ollama Assistant
    *   **Command**: Browse to the `scripts/ollama_launcher.sh` file inside this repository folder.
        *   *Example*: `/home/username/Documents/ollama-assistant-repo/scripts/ollama_launcher.sh`
    *   **Shortcut**: Press `Ctrl` + `Alt` + `Space`.
5.  Click **Add**.

Now you can toggle the assistant from anywhere!

## Configuration

Settings are stored in `~/.local/share/ollama-assistant/settings.json`.
The file is created automatically on first run.

Key settings:
*   `"model"`: Change the AI model (e.g., "llama3", "mistral").
*   `"context_limit"`: How many previous exchanges to remember.
*   `"web_search_default"`: Enable/Disable web search by default.

## Project Structure

*   `src/`: Main Python source code.
*   `scripts/`: Launcher scripts.
*   `install.sh`: Setup helper.
*   `requirements.txt`: Python dependencies.

## License

MIT License. Feel free to modify and distribute.
