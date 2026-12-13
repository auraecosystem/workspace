# Workspace project tooling

The EnglishScript source remains authoritative in [auraecosystem/Es](https://github.com/auraecosystem/Es). This repository pins it as the `projects/englishscript` submodule.

## Neovim commands

The workspace plugin registers these commands when Neovim starts:

| Command | Purpose |
| --- | --- |
| `:EnglishScript` | Browse EnglishScript files with Telescope |
| `:EnglishScriptReadme` | Open upstream README |
| `:EnglishScriptArchitecture` | Open architecture documentation |
| `:EnglishScriptAudit` | Open the upstream audit |
| `:EnglishScriptBuild` | Run `make all` in the submodule |
| `:EnglishScriptTest` | Run `make test` in the submodule |
| `:EnglishScriptStatus` | Show the pinned Git submodule revision |
| `:RodaEnglishScript` | Open RODA AI's project-agent contract |

The build and test commands require the external EnglishScript SDK, runtime libraries, and data dependencies described in the upstream developer guide. A terminal exit code is reported; the commands do not manufacture missing dependencies.

## RODA AI boundary

RODA AI is the designated engineering-agent identity for workspace-level EnglishScript research and development. Its operational contract is stored at `.roda/agents/englishscript.md`. The Neovim command opens that contract, and the local Python runtime injects it as project context. The runtime client is implemented, but no inference server or model weights are bundled.

Alvin AI is the EnglishScript application under development; it is not the supervising workspace agent.

## RODA local runtime

The workspace includes a local Python agent client in `roda/`. It connects to an OpenAI-compatible local inference server and exposes a deliberately read-only tool surface. Configure `RODA_BASE_URL` and `RODA_MODEL`, then use `python3 -m roda doctor` and `python3 -m roda chat`. Neovim provides `:RodaDoctor` and `:RodaChat`. The runtime does not bundle model weights or install an inference server. Details and security limits are documented in [docs/roda-runtime.md](../docs/roda-runtime.md).

## Submodule workflow

Initialize after cloning:

```sh
git submodule update --init --recursive
```

Review and deliberately update the upstream pin:

```sh
git submodule update --remote projects/englishscript
git diff --submodule
```

Commit a reviewed gitlink change only after inspecting the upstream commit and diff.
