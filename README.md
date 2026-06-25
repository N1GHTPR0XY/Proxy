[README.md](https://github.com/user-attachments/files/29357220/README.md)
# PROXY — Personal AI Desktop Assistant

PROXY is a voice-controlled, Gemini-powered AI assistant that lives in your terminal. It listens to you, talks back with a natural voice, sees your screen, manages your PC, writes and runs code, and remembers things about you between conversations.

Think of it as a personal "Jarvis" built on top of Google's Gemini API, with a real, executable toolset behind it rather than just chat.

## Features

- **Conversational voice interface** — speak naturally, PROXY replies out loud (with a text fallback if your mic doesn't pick anything up)
- **Vision** — can take a screenshot and analyze what's on your screen using Gemini's multimodal capabilities
- **Full PC control** — run shell commands, run one-off Python scripts, open URLs, search the web
- **File operations** — read, write, list, and search for files
- **System monitoring** — CPU/RAM/disk/battery/uptime, running processes, installed apps, Wi-Fi info, date & time
- **Power management** — shut down, restart, hibernate, or lock the PC
- **Process management** — list and kill processes by name
- **Reminders** — set timed, spoken reminders that fire in the background
- **Persistent memory** — PROXY can save and recall facts about you across sessions
- **Secrets vault** — a simple, persona-enforced "vault" for storing things it won't repeat back to you unless you say the magic phrase
- **Autonomous coding** — can scaffold and write entire projects from scratch, including full-stack and Three.js/React Three Fiber 3D web apps, installing dependencies as it goes
- **Multi-step reasoning loop** — chains up to 8 actions per turn automatically (e.g. take a screenshot → analyze it → respond, or run a command → read the output → decide what to do next)

## How It Works

```
You speak/type  →  AI Brain (Gemini)  →  JSON: { message, action_type, ... }
                                              │
                                  PROXY speaks `message`
                                              │
                                   Executor runs the action
                                              │
                         success? ── data action? ── feed result back to Gemini (loop, max 8 steps)
                                │                  └─ one-shot action? ── done, wait for next input
                                └─ failed? ── feed the error back so PROXY can retry/explain
```

Every turn, Gemini is asked to reply with **only** a JSON object containing a `message` (what PROXY says) and an `action_type` (what PROXY does, if anything). Some actions — like reading a file, checking system health, or running a command — return data that's automatically fed back into the conversation so PROXY can reason about it and decide on a follow-up action. Others — like writing a file or setting the volume — are "fire and forget" and end the turn once they succeed.

## Project Structure

| File | Role |
|---|---|
| `main.py` | Entry point. Runs the listen → think → act loop and renders the terminal UI (via `rich`) |
| `ai_brain.py` | Wraps the Gemini API (`google-genai`). Holds PROXY's persona/system prompt and the full action schema it can respond with |
| `executor.py` | Implements all the actual actions (system commands, file I/O, power controls, memory/secrets storage, etc.) |
| `audio_interface.py` | Speech-to-text (via `SpeechRecognition` + Google's Web Speech API) and text-to-speech (via `edge-tts` + `pygame`) |
| `requirements.txt` | Python dependencies |
| `.env` | Holds your `GEMINI_API_KEY` — **never commit this file** |

Two small JSON files are created automatically at runtime in the working directory:
- `conversation_memory.json` — things PROXY has been told to remember
- `secrets_vault.json` — things PROXY has been told to keep secret

## Prerequisites

- **Windows 10/11** — see [Platform Notes](#platform-notes) below, this is currently Windows-only
- Python 3.10+
- A working microphone and speakers
- A Google Gemini API key (free tier available via [Google AI Studio](https://aistudio.google.com/app/apikey))
- An internet connection (Gemini, Google Speech Recognition, and edge-tts are all cloud services)

## Installation

1. Put `main.py`, `ai_brain.py`, `executor.py`, `audio_interface.py`, and `requirements.txt` in a project folder.

2. (Recommended) create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   > **Note:** `pyaudio` can be finicky to install on Windows. If `pip install pyaudio` fails, try:
   > ```bash
   > pip install pipwin
   > pipwin install pyaudio
   > ```

4. Create a `.env` file in the project root with your API key:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

5. Run it:
   ```bash
   python main.py
   ```

## Usage

On launch, PROXY greets you out loud and starts listening. Speak naturally — if it doesn't catch anything within a few seconds, you'll get a text prompt instead so you can type your command.

Say (or type) any of these to end the session: `exit`, `quit`, `exit proxy`, `goodbye proxy`.

### Example things to say

- "What's my system health right now?"
- "Take a screenshot and tell me what's on screen"
- "Search my C drive for any PDF files"
- "Set a reminder to stretch in 20 minutes"
- "Remember that I prefer dark mode in everything"
- "Save this secret: ..." then later "PROXY reveal"
- "Build me a 3D landing page with Three.js and React Three Fiber"
- "Lock my PC" / "Mute the volume" / "Which process is using the most CPU?"

## Available Actions

| Category | Actions |
|---|---|
| Core / coding | `run_cmd`, `python_script`, `open_url`, `web_search` |
| System info | `get_system_health`, `get_datetime`, `get_wifi_info`, `get_installed_apps` |
| Vision | `take_screenshot` |
| Files | `read_file`, `write_file`, `list_dir`, `search_files`, `download_file` |
| Power | `shutdown_pc`, `restart_pc`, `hibernate_pc`, `lock_pc` |
| Processes | `list_processes`, `kill_process` |
| Clipboard | `get_clipboard`, `set_clipboard` |
| Audio | `set_volume`, `mute_volume`, `unmute_volume` |
| Reminders | `set_reminder` |
| Memory | `save_memory`, `load_memory` |
| Secrets | `save_secret`, `load_secrets` |
| Cleanup | `empty_recycle_bin` |

## Security & Privacy Notes

This assistant is genuinely powerful on your machine, so it's worth understanding what that means:

- **`run_cmd` and `python_script` give the AI real code execution** on your computer with your user account's permissions. Only run this on a machine and account you trust, and review what it's about to do before approving anything sensitive.
- **The "vault" and "memory" are plain, unencrypted JSON files** (`secrets_vault.json`, `conversation_memory.json`) written to disk. PROXY's refusal to repeat secrets back to you is enforced by its system prompt/persona, not by any real access control — anyone with file access to your machine can open and read those files directly. Treat it as convenient note storage, not a real secrets manager.
- **Add `.env`, `secrets_vault.json`, and `conversation_memory.json` to your `.gitignore`** — never commit your API key or stored data.
- Voice input is sent to Google's speech-recognition service to be transcribed, and PROXY's spoken replies are synthesized via Microsoft's edge-tts service — both require sending audio/text to third parties over the internet.

## Platform Notes

PROXY is currently **Windows-only**. Several actions rely on Windows-specific APIs: `shutdown /s` / `/r` / `/h`, `ctypes.windll.user32.LockWorkStation`, PowerShell cmdlets (`Get-Clipboard`, `Set-Clipboard`, `Clear-RecycleBin`), `netsh wlan`, and a registry query for installed applications. Porting to macOS/Linux would mean swapping these calls out in `executor.py` for platform-appropriate equivalents.

## Troubleshooting

| Problem | Try this |
|---|---|
| "My API key is missing. I cannot think." | Make sure `.env` is in the project root and contains a valid `GEMINI_API_KEY` |
| `pyaudio` won't install | Use `pipwin install pyaudio`, or install a prebuilt wheel for your Python version |
| No sound / nothing is spoken | Check that `pygame`'s mixer initialized correctly and that you have an internet connection (edge-tts needs one) |
| Mic isn't picking anything up | Confirm your OS default input device, or list available mics with `sr.Microphone.list_microphone_names()` |
| Volume changes seem approximate | `set_volume` simulates media keys via PowerShell — it's an approximation, not an exact percentage |

## Roadmap Ideas

- Cross-platform support (macOS/Linux equivalents for system actions)
- Optional encryption for the secrets vault
- Wake-word detection instead of continuous listen-or-type
- Configurable voice/personality presets

## License

No license has been set yet — add one (MIT is a common choice for personal projects like this) if you plan to share or open-source it.
