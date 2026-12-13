# RODA Local Agent Runtime

RODA is now provided as a small Python CLI that connects to a local model server exposing the OpenAI-compatible Chat Completions API. Ollama is the default endpoint convention; any compatible local server can be used by changing the environment variables.

## What is included

- `python3 -m roda doctor`: checks configuration and probes the configured `/models` endpoint.
- `python3 -m roda chat`: starts an interactive conversation.
- Bounded model tool-calling loop with a configurable maximum number of rounds.
- Read-only workspace tools: list files, read UTF-8 files, inspect Git status, and run a fixed allowlist of validation checks.
- No third-party Python dependencies; uses the Python standard library.

## Configure a local model

Install and start a local OpenAI-compatible inference server separately. For Ollama, pull a model you have sufficient RAM/VRAM to run, then start Ollama. In your shell, set:

```sh
export RODA_BASE_URL=http://127.0.0.1:11434/v1
export RODA_MODEL=your-installed-model-name
# Optional, only if your server requires authentication:
# export RODA_API_KEY=your-local-api-key
```

The runtime deliberately does not guess which model is installed. `RODA_MODEL` is required. Do not commit API keys or place them in tracked configuration files.

Verify and launch:

```sh
python3 -m roda doctor
python3 -m roda chat
```

Commands: type `/reset` to clear conversation context and `/exit` to close the session.

## Safety model

The model cannot run arbitrary shell commands, write files, install software, access Git internals, or push/merge code. It receives only four tool families: workspace file listing, bounded UTF-8 file reading, Git status, and a strict validation-check allowlist. Paths are resolved and constrained to the workspace root; `.git` is excluded; file reads are capped at 64 KiB; tool output and tool-call rounds are bounded.

Validation checks are read-only in intent. They include the workspace structure checker, Python unit tests, shell syntax, Lua syntax, and tmux config parsing. Checks requiring optional tools report their real failure if those tools are unavailable.

This is a local model client, not a model itself. It does not ship model weights, provide hosted inference, or imply that a RODA model is already installed. No live backend can be confirmed until a user configures and starts one on their machine.

## Development

Run the dependency-free tests:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/check-workspace.py
```

The upstream EnglishScript source remains in `projects/englishscript`. RODA's project instructions remain in `.roda/agents/englishscript.md`; Alvin remains the application under development.
