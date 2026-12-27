# VOID AI Assistant

**Project 02 · In progress** — A personal assistant for local chat, browser tasks and desktop tools.

The first version sends one prompt to Ollama on your computer. It needs no Gemini key. The model must already be downloaded for offline use. The router also supports Gemini. Tool automation is planned.

## VOID Queen desktop preview

![Queen waving, blinking, smiling, tearing up, thinking and sleeping](assets/queen.png)

On Windows, run this from the repository root.

```powershell
powershell.exe -NoProfile -STA -File .\queen.ps1
```

Click Queen to open chat. Drag her to move, or right-click to choose an expression, toggle always on top or exit. Launch with `-OpenChat` to open both windows. Press Enter to send and Shift+Enter for a new line. Closing chat hides the panel. Use **New chat** to clear the conversation.

### Desktop chat setup

Queen uses Windows PowerShell and WPF. Create a Python 3.12 environment at `.venv` in this repository. For Local mode, install Ollama, start it and pull `qwen3:1.7b`. Local chat uses Python's standard library. For Cloud and Auto, install `python-dotenv`, `litellm` and `langchain-litellm` in the environment and configure Gemini as described below.

- **Local** is the desktop default, independent of the terminal setting. Qwen runs on this PC.
- **Cloud** sends the current message and recent context to Gemini. **Auto** can do the same and falls back to Ollama on supported errors. Cloud calls may consume quota.
- Changing modes clears the conversation. Each prompt includes up to four recent exchanges, truncated for context. The desktop client keeps conversation history in memory only.

[The chat panel](chat_panel.ps1) sends JSON over a private process pipe to [the Python handler](queen_chat.py). The app opens no network listener. Chat currently supports conversation and rewriting. Desktop actions, agent delegation and phone access are future work.

Run `powershell.exe -NoProfile -STA -File .\queen.ps1 -SelfTest` to check poses and briefly show the panel. Use `-ChatTest` to request a local reply and check mode switching.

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
