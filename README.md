# VOID AI Assistant

**Project 02 · In progress** — A personal assistant for local chat, browser tasks and desktop tools.

The first version sends one prompt to Ollama on your computer. It needs no Gemini key. The model must already be downloaded for offline use. Cloud routing and automation are planned.

## Run the local example

Use Python 3.12 and start Ollama. In PowerShell, run these commands from the repository root.

```powershell
ollama list
# If the model is missing, download it once while online
ollama pull gemma3:270m
python local_chat.py "Reply with only the word READY"
python -m unittest discover -s tests -v
```

To use another installed local model, set `$env:OLLAMA_MODEL` to its name. Use a local model for private prompts. Tests simulate Ollama and require no running server.

## Challenge 11 · Choose the model

Start in [local_chat.py](local_chat.py). Follow the prompt into the JSON request and find where Python extracts the reply. Setting `stream` to false gives you a single response to parse.

**Your exercise** — Create `router.py` and write `choose_provider(mode, has_key)`. Return the provider name before making any network calls.

| Mode | Gemini key available | Expected choice |
|---|---|---|
| LOCAL | Either | ollama |
| AUTO | No | ollama |
| AUTO | Yes | gemini |
| CLOUD | No | Raise a configuration error |
| CLOUD | Yes | gemini |

Reject unknown modes. Then add tests for each row. Later, handle a cloud timeout in AUTO with one local retry. A private prompt must stay in LOCAL mode. A fallback cannot undo a previous cloud request.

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
