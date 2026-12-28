# VOID AI Assistant

**Project 02 · In progress** — A personal assistant for local chat, browser tasks and desktop tools.

The first version sends one prompt to Ollama on your computer. It needs no Gemini key. The model must already be downloaded for offline use. The router also supports Gemini. Tool automation is planned.

## Try a system check

Ask Queen "How much free space is on C?" or "Check CPU and RAM." Common checks run through [local Python](pc_checks.py) in every mode. Try "Which apps use the most RAM?" for a local process snapshot. These direct reports stay out of model history. Other questions use the selected model, which can also request [read-only tools](system_tools.py). Queen shows the tool name and streams the reply. The first request loads LangChain and may take longer.

- [Terminal](agent.py) uses `invoke()` to wait for a complete response. Run `python agent.py` with AI_MODE set to local or cloud in .env.
- [Desktop](queen_stream.py) uses `stream()`. Updates show which tool was requested. Messages supply pieces of the reply. The desktop mode overrides AI_MODE.

## Writing shortcut

Start Queen with .\\.venv\\Scripts\\python.exe queen_desktop.py. Queen starts the writing helper automatically. Use hotkey.py alone only when Queen is closed. Finish your edit before choosing Exit Queen, which stops the helper and releases the shortcut. Select text in a normal editor, press Ctrl+Shift+Q and release the keys. Queen sends Ctrl+C to the active app, which replaces the clipboard. Some editors copy the current line if nothing is selected. If the copy fails, paste or type into the empty editor. Avoid terminals where Ctrl+C may stop a running command.

Review the text before choosing Improve. Cancel closes the confirmation without calling a model. Choose Copy to paste manually or Replace to paste into the original window. If the window or selection check fails, Queen copies the result for manual pasting.

| File | Responsibility |
| --- | --- |
| [hotkey.py](hotkey.py) | Start the helper |
| [writing/hotkey.py](writing/hotkey.py) | Register the shortcut and open the dialogs |
| [selection.py](writing/selection.py) and [clipboard_tools.py](writing/clipboard_tools.py) | Capture text and copy the result |
| [writing_confirm.py](writing/writing_confirm.py) and [writing_preview.py](writing/writing_preview.py) | Review input and edit the result |
| [ai_worker.py](writing/ai_worker.py) and [writing_assistant.py](writing/writing_assistant.py) | Run refinement in a worker thread using the shared router |
| [writing_styles.py](writing/writing_styles.py) | Style both dialogs |

The helper uses AI_MODE from the environment independently of the avatar. Use local for Ollama only. Auto and cloud can send approved text to Gemini. Running python -m writing.writing_assistant skips confirmation and processes clipboard text immediately.

## VOID Queen desktop chat

![Queen with six expressions](assets/queen.png)

From a Python 3.12 environment in .venv on Windows, install the desktop packages and start Ollama. Download the Qwen model once if needed.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
ollama pull qwen3:1.7b
.\.venv\Scripts\pythonw.exe queen_desktop.py
```

The Python app opens chat without a console. Click Queen to reopen or focus the chat. Drag to move. Right-click for expressions, size, pinning and exit. Enter sends, Shift+Enter adds a line. Copy reply puts only the last completed answer on your clipboard.

**Local** starts by default. **Cloud** uses Gemini. **Auto** can share chat and requested system readings with Gemini and switches to Qwen on supported availability errors before the first tool request or text. Configure CLOUD_MODEL and GEMINI_API_KEY in .env for cloud use. The model label shows the selected provider. Gemini requests may incur charges. Changing modes clears the chat.

Preferences for position, size and theme stay on the PC. Check Remember mode to save the selected mode too. Closing chat hides it. New chat clears it. A prompt can include excerpts from the last four exchanges. No transcript is written to disk by this app.

[Desktop code](queen_desktop.py) handles input and expressions. [Streaming code](queen_stream.py) runs on a worker thread. Local mode uses Ollama. Both Cloud and Auto can send tool results to Gemini. Mood changes use simple keywords and chat status. Desktop control and phone access are separate future steps.

Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_desktop.py` for simulated UI and provider tests. The old queen.ps1 command now launches the Python UI.

## Run the local example

Use Python 3.12 and start Ollama. In PowerShell, run these commands from the repository root.

```powershell
ollama list
# If the model is missing, download it once while online
ollama pull qwen3:1.7b
python local_chat.py "Reply with only the word READY"
python -m unittest discover -s tests -v
```

To use another installed local model, set `$env:OLLAMA_MODEL` to its name. Use a local model for private prompts. Tests simulate Ollama and require no running server. The full suite needs the LangChain and LiteLLM packages used by the router.

### Offline tool calling

The default model is `qwen3:1.7b`. For text prompts, `ask_local()` uses the local generate endpoint. For a LangChain agent, use `local_agent_model()` from [local_chat.py](local_chat.py). Its `ollama_chat/` prefix selects the chat interface so the model can request tools. Python executes only the functions registered with the agent.

The shell override `OLLAMA_MODEL` takes precedence over `LOCAL_MODEL`. The router loads .env. The standalone text example reads shell variables directly.

## Challenge 11 · Model routing

Run `python router.py` in an environment with `litellm` and `python-dotenv`. Configure `AI_MODE` in your local .env and restart after changing it. Cloud requests require `GEMINI_API_KEY` and a supported `CLOUD_MODEL` such as `gemini/gemini-2.5-flash`. Never commit keys.

| Mode | Behavior |
|---|---|
| LOCAL | Use local Ollama only. Choose this for private prompts. |
| CLOUD | Require a Gemini key and surface failures. |
| AUTO (default) | Use Ollama if no key exists. Otherwise try Gemini first. |

[The router](router.py) calls Ollama once on a connection failure, timeout, rate limit or unavailable service in AUTO. A cloud attempt may already have transmitted the prompt and incurred charges. Programming errors such as TypeError remain visible for debugging.

Run `python -m unittest discover -s tests -v` to check routing with fake providers. [The tests](tests/test_router.py) compare a timeout with a programming error and verify that LOCAL never calls the cloud.

## Build plan

| Challenge | Milestone | Check |
|---|---|---|
| 11 | Gemini via LiteLLM and local Ollama | Simulate an outage and verify the provider |
| 12 | LangChain tools | Validate calculator inputs |
| 13 | Playwright | Read a practice page and capture a screenshot |
| 14 | Desktop tools | Restrict files and launches to approved locations |
| 15 | MCP discovery | Reuse the [BigQuery assistant](https://github.com/DineshRocky07/bigquery-mcp-chatbot) |
| 16 | Multi-step tasks | Stop before external actions and request approval |
| 17 | UI, Docker and CI | Test the local app and practice private cloud deployment separately |

Desktop control stays on the laptop. Live web services and BigQuery require connectivity.
