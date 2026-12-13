# RODA Local Agent Runtime

RODA requires Python 3.10 or newer. It is a Python CLI that connects to a local model server exposing the OpenAI-compatible Chat Completions API. Ollama's OpenAI-compatible endpoint is the default; compatible local servers can be configured with environment variables.

## Included

- `python3 -m roda doctor`: checks configuration and probes the configured `/models` endpoint.
- `python3 -m roda chat`: starts an interactive conversation.
- `/plan <task>`: asks the model for an ordered implementation plan with tools disabled; planning cannot execute actions.
- Bounded model tool-calling loop.
- Read-only tools: list workspace files, read bounded UTF-8 files, inspect Git status, and request fixed validation checks.
- Every validation check requires an interactive terminal approval. The exact check ID and command are displayed; only typing `yes` permits that one check.
- No third-party Python dependencies; standard library only.

## Configure a local model

Install and start a local OpenAI-compatible inference server separately. For Ollama, pull a model suitable for your available memory and start Ollama. Configure:

```sh
export RODA_BASE_URL=http://127.0.0.1:11434/v1
export RODA_MODEL=your-installed-model-name
# Optional, only if your server requires authentication:
# export RODA_API_KEY=your-local-api-key
```

The runtime deliberately does not guess which model is installed. `RODA_MODEL` is required. Never commit API keys or place them in tracked configuration files.

Verify and launch:

```sh
python3 -m roda doctor
python3 -m roda chat
```

Inside Neovim use `:RodaDoctor` and `:RodaChat`. Type `/reset` to clear conversation context and `/exit` to close the session. Type `/plan <task>` inside chat for a tool-free plan.

## Approval and safety boundary

Planning mode omits the tools field entirely, so it cannot invoke workspace tools. During chat, file listing, bounded UTF-8 reads, and Git status remain read-only. A model-requested validation check is only a request: the terminal displays the check identifier and exact fixed command, and execution proceeds only if the human types the exact response `yes`. A missing callback, EOF, any other response, or an unsupported check denies execution. Approval applies to one check only and is never remembered.

The check IDs map to hard-coded commands. There is no arbitrary command parameter. The model cannot edit files, install software, access Git internals, or push/merge code. Paths are resolved and constrained to the workspace root; `.git` and common credential/secret file names and extensions are blocked; file reads are capped at 64 KiB; tool output and tool-call rounds are bounded.

Checks requiring optional tools report their actual failure if those tools are unavailable. The agent receives tool errors rather than an alternate shell-execution path.

This is a local model client, not a model itself. It does not ship model weights, provide hosted inference, or imply that a RODA model is installed. A live backend is only available after a user configures and starts one locally.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 scripts/check-workspace.py
```

The upstream EnglishScript source remains in `projects/englishscript`. RODA's project instructions remain in `.roda/agents/englishscript.md`; Alvin remains the application under development.
