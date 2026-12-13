# RODA Local Agent Runtime

RODA requires Python 3.10 or newer. It is a Python CLI that connects to a local model server exposing the OpenAI-compatible Chat Completions API. Ollama's OpenAI-compatible endpoint is the default; compatible local servers can be configured with environment variables.

## Included

- `python3 -m roda doctor`: checks configuration and probes the configured `/models` endpoint.
- `python3 -m roda chat`: starts an interactive conversation.
- `/plan <task>`: asks the model for an ordered implementation plan with tools disabled; planning cannot execute actions.
- Bounded model tool-calling loop.
- Workspace file listing, bounded UTF-8 reads, and Git status inspection.
- Predefined validation checks that require a separate interactive approval.
- Proposed edits to existing workspace text files, shown as a unified diff and applied only after a separate interactive approval.
- Backups and a JSONL audit record for approved file edits.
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

Planning mode omits the tools field entirely, so it cannot invoke workspace tools. During chat, listing, bounded UTF-8 reads, and Git status remain read-only.

A model-requested validation check is only a request: the terminal displays the check identifier and exact fixed command, and execution proceeds only if the human types the exact response `yes`. Approval applies to one check only and is never remembered.

A model-requested file edit is also only a proposal. RODA displays the unified diff and target path in the terminal, then requires the exact response `yes` for that one edit. It edits existing regular UTF-8 text files only, up to 64 KiB. It rejects absolute paths, parent traversal, symlinks, hidden paths, Git metadata, credential/secret paths, and new files. Before replacing a file, it rechecks that the contents have not changed while approval was pending. An approved edit creates a backup under the local `.roda-backups/` directory and appends path and SHA-256 metadata to `.roda-backups/audit.jsonl`. Keep this local backup directory private and do not commit it.

There is no arbitrary command parameter. The model cannot install software, access credentials, create files or directories, change hidden configuration, or push/merge code. File reads and edits are capped at 64 KiB; tool output and tool-call rounds are bounded.

Checks requiring optional tools report their actual failure if those tools are unavailable. The agent receives tool errors rather than an alternate shell-execution path.

This is a local model client, not a model itself. It does not ship model weights, provide hosted inference, or imply that a RODA model is installed. A live backend is only available after a user configures and starts one locally.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 scripts/check-workspace.py
```

The upstream EnglishScript source remains in `projects/englishscript`. RODA's project instructions remain in `.roda/agents/englishscript.md`; Alvin remains the application under development.
