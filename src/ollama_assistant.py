#!/usr/bin/env python3

import tkinter as tk
from tkinter import messagebox
import os, json, datetime, threading, requests
import fcntl
from ddgs import DDGS
from bs4 import BeautifulSoup
import sys

# ================= CONFIG =================
BASE_DIR = os.path.expanduser("~/.local/share/ollama-assistant")
LOCK_FILE = os.path.join(BASE_DIR, "app.lock")

# Single Instance Check
try:
    lock_file = open(LOCK_FILE, "w")
    fcntl.lockf(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError:
    # App is already running
    sys.exit(0)
CHATS_DIR = os.path.join(BASE_DIR, "chats")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

# Defaults
DEFAULT_SETTINGS = {
    "model": "qwen2.5:3b",
    "ollama_url": "http://localhost:11434/api/chat",
    "default_mode": "normal",
    "context_limit": 5,
    "web_search_default": True,
    "max_links": 5,
    "text_limit": 1800
}

os.makedirs(CHATS_DIR, exist_ok=True)

# Load settings
if os.path.exists(SETTINGS_FILE):
    try:
        with open(SETTINGS_FILE) as f:
            file_settings = json.load(f)
        settings = DEFAULT_SETTINGS.copy()
        settings.update(file_settings)
    except json.JSONDecodeError:
        settings = DEFAULT_SETTINGS
else:
    settings = DEFAULT_SETTINGS

# Save settings if needed (to ensure new keys are present)
try:
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=2)
except Exception as e:
    print(f"Warning: Could not save settings: {e}", file=sys.stderr)

MODEL = settings["model"]
OLLAMA_URL = settings["ollama_url"]
CONTEXT_LIMIT = settings["context_limit"]
MAX_LINKS = settings["max_links"]
TEXT_LIMIT = settings["text_limit"]

# ================= CHAT STORAGE =================
def list_chats():
    return sorted([f for f in os.listdir(CHATS_DIR) if f.endswith(".json")])

def new_chat(name):
    ts = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
    fname = f"{ts}_{name}.json"
    with open(os.path.join(CHATS_DIR, fname), "w") as f:
        json.dump({"name": name, "messages": []}, f, indent=2)
    return fname

def load_chat(fname):
    path = os.path.join(CHATS_DIR, fname)
    if not os.path.exists(path):
        return {"name": "Deleted", "messages": []}
    with open(path) as f:
        return json.load(f)

def save_chat(fname, data):
    with open(os.path.join(CHATS_DIR, fname), "w") as f:
        json.dump(data, f, indent=2)

def last_context(msgs):
    # Filter out system messages if they shouldn't be repeated or keep them?
    # Usually we want the last N exchanges.
    return msgs[-CONTEXT_LIMIT * 2:]

# ================= WEB SEARCH =================
def search_and_crawl(query):
    results = []
    try:
        ddgs = DDGS()
        search_results = list(ddgs.text(query, max_results=MAX_LINKS))
        for r in search_results:
            try:
                html = requests.get(
                    r["href"],
                    timeout=10,
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}
                ).text
                soup = BeautifulSoup(html, "html.parser")
                for t in soup(["script", "style", "noscript", "nav", "footer", "header"]):
                    t.decompose()
                text = soup.get_text(" ", strip=True)[:TEXT_LIMIT]
                if text:
                    results.append(f"Source: {r['href']}\nContent: {text}")
            except Exception as e:
                print(f"Error crawling {r.get('href')}: {e}")
    except Exception as e:
        return f"Error performing search: {str(e)}"
    
    return "\n\n".join(results) if results else "No relevant web results found."

# ================= OLLAMA =================
def ask_ollama(messages):
    try:
        r = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": messages, "stream": False},
            timeout=300
        )
        r.raise_for_status()
        return r.json()["message"]["content"].strip()
    except requests.exceptions.ConnectionError:
        raise Exception("Could not connect to Ollama. Is it running?")
    except Exception as e:
        raise Exception(f"Ollama Error: {str(e)}")

# ================= UI =================
root = tk.Tk()
root.title("Ollama Assistant")
root.geometry("800x600")

mode = tk.StringVar(value=settings["default_mode"])
web_enabled = tk.BooleanVar(value=settings["web_search_default"])
show_chats = tk.BooleanVar(value=True)

# ---------- CHAT LIST ----------
left = tk.Frame(root)
left.pack(side="left", fill="y")

chat_list = tk.Listbox(left, width=34)
scroll = tk.Scrollbar(left, command=chat_list.yview)
chat_list.config(yscrollcommand=scroll.set)

chat_list.pack(side="left", fill="y")
scroll.pack(side="right", fill="y")

def refresh_chats():
    chat_list.delete(0, tk.END)
    chats = list_chats()
    for c in chats:
        chat_list.insert(tk.END, c)
    return chats

chats = refresh_chats()
if not chats:
    current_chat = new_chat("default")
    refresh_chats()
else:
    current_chat = chats[-1]

chat_list.selection_set(tk.END)

def select_chat(_=None):
    global current_chat
    if chat_list.curselection():
        selected = chat_list.get(chat_list.curselection()[0])
        current_chat = selected
        # Load chat history into output
        chat = load_chat(current_chat)
        output.delete("1.0", tk.END)
        for msg in chat["messages"]:
            role = msg["role"].upper()
            content = msg["content"]
            output.insert(tk.END, f"{role}: {content}\n\n")

chat_list.bind("<<ListboxSelect>>", select_chat)

# ---------- TOGGLE CHAT PANEL ----------
def toggle_chats():
    if show_chats.get():
        left.pack_forget()
    else:
        left.pack(side="left", fill="y", before=right)
    show_chats.set(not show_chats.get())

# ---------- RIGHT PANEL ----------
right = tk.Frame(root)
right.pack(side="right", fill="both", expand=True)

top = tk.Frame(right)
top.pack(fill="x", pady=5)

tk.Button(top, text="☰ Chats", command=toggle_chats).pack(side="left", padx=5)
tk.Button(top, text="＋ New Chat", command=lambda: create_new_chat()).pack(side="left", padx=5)

tk.Radiobutton(top, text="Normal", variable=mode, value="normal").pack(side="left", padx=10)
tk.Radiobutton(top, text="Ultra-fast", variable=mode, value="fast").pack(side="left")

is_pinned = tk.BooleanVar(value=False)
def toggle_pin():
    root.attributes("-topmost", is_pinned.get())

tk.Checkbutton(top, text="📌 Pin", variable=is_pinned, command=toggle_pin).pack(side="right", padx=5)
tk.Checkbutton(top, text="Web search", variable=web_enabled).pack(side="right", padx=5)

info = tk.Label(
    right,
    text=f"Model: {MODEL} · Context: ON ({CONTEXT_LIMIT} exchanges) · Web: {'ON' if web_enabled.get() else 'OFF'}",
    fg="gray"
)
info.pack(pady=5)

def update_info_label(*args):
    info.config(text=f"Model: {MODEL} · Context: {'ON' if mode.get()=='normal' else 'OFF'} · Web: {'ON' if web_enabled.get() else 'OFF'}")

mode.trace_add("write", update_info_label)
web_enabled.trace_add("write", update_info_label)

# ---------- INPUT ----------
entry_frame = tk.Frame(right)
entry_frame.pack(fill="x", padx=10, pady=6)
entry = tk.Entry(entry_frame, font=("Sans", 14))
entry.pack(fill="x")
entry.focus_force()

# ---------- OUTPUT ----------
output = tk.Text(
    right,
    wrap="word",
    font=("Sans", 12),
    takefocus=True
)
output.pack(expand=True, fill="both", padx=10, pady=10)

# Enable normal text selection & copy
output.bind("<Button-1>", lambda e: output.focus_set())

# ---------- QUERY ----------
def run_query(event=None):
    query = entry.get().strip()
    if not query:
        return

    # Disable input
    entry.config(state="disabled")
    
    # Append user query to output immediately
    output.insert(tk.END, f"\nUSER: {query}\n")
    output.insert(tk.END, "⏳ Thinking...\n")
    output.see(tk.END)
    
    # Clear entry
    entry.delete(0, tk.END)

    def worker():
        try:
            chat = load_chat(current_chat)
            msgs = [{
                "role": "system",
                "content": (
                    "You are a helpful assistant. "
                    "Use the provided WEB CONTEXT if available to answer questions."
                )
            }]

            if mode.get() == "normal":
                msgs += last_context(chat["messages"])

            if web_enabled.get():
                output.delete("end-2l", "end-1l") # Remove thinking text temporary
                output.insert(tk.END, "⏳ Searching & Crawling...\n")
                web_ctx = search_and_crawl(query)
                msgs.append({
                    "role": "system",
                    "content": "WEB CONTEXT:\n" + web_ctx
                })

            msgs.append({"role": "user", "content": query})
            
            # Remove status text
            output.delete("end-2l", "end-1l") 
            output.insert(tk.END, "⏳ Generating response...\n")
            
            ans = ask_ollama(msgs)

            # Remove status text
            output.delete("end-2l", "end-1l")
            
            if mode.get() == "normal":
                chat["messages"].append({"role": "user", "content": query})
                chat["messages"].append({"role": "assistant", "content": ans})
                save_chat(current_chat, chat)

            output.insert(tk.END, f"ASSISTANT: {ans}\n\n")
            output.see(tk.END)

        except Exception as e:
            output.insert(tk.END, f"\nERROR: {str(e)}\n")
        finally:
            # Re-enable input
            root.after(0, lambda: entry.config(state="normal"))
            root.after(0, lambda: entry.focus_force())

    threading.Thread(target=worker, daemon=True).start()

entry.bind("<Return>", run_query)

# ---------- NEW CHAT ----------
def create_new_chat():
    popup = tk.Toplevel(root)
    popup.title("New Chat")
    popup.transient(root)
    popup.lift()
    popup.grab_set()

    tk.Label(popup, text="Chat name:").pack(padx=10, pady=5)
    e = tk.Entry(popup)
    e.pack(padx=10, pady=5)
    e.focus_force()

    def submit():
        name = e.get().strip() or "Chat"
        global current_chat
        current_chat = new_chat(name)
        refresh_chats()
        chat_list.selection_clear(0, tk.END)
        chat_list.selection_set(tk.END)
        output.delete("1.0", tk.END) # Clear output for new chat
        popup.destroy()

    tk.Button(popup, text="Create", command=submit).pack(pady=8)
    popup.bind("<Return>", lambda _: submit())

# Load initial chat
if current_chat:
    select_chat()

root.mainloop()
