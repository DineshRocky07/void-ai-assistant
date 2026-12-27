# VOID AI Assistant

**Project 02 · In progress** — A personal assistant for local chat, browser tasks and desktop tools.

The first version sends one prompt to Ollama on your computer. It needs no Gemini key. The model must already be downloaded for offline use. The router also supports Gemini. Tool automation is planned.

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
