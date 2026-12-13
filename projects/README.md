# Workspace projects

## EnglishScript and Alvin AI

The full EnglishScript/Alvin application is mounted at `projects/englishscript` as a Git submodule.

- Upstream: https://github.com/auraecosystem/Es
- Tracked branch: `draft`
- Pinned revision: `1044837a141d5448bdf2170b18307f1524602e3d`
- Upstream audit: [docs/audit.md](https://github.com/auraecosystem/Es/blob/draft/docs/audit.md)
- Architecture: [docs/architecture.md](https://github.com/auraecosystem/Es/blob/draft/docs/architecture.md)
- Development: [docs/development.md](https://github.com/auraecosystem/Es/blob/draft/docs/development.md)

Initialize the project after cloning this workspace:

```sh
git submodule update --init --recursive
```

Update the pinned project revision deliberately:

```sh
git submodule update --remote projects/englishscript
git diff --submodule
git add .gitmodules projects/englishscript
git commit -m "chore(workspace): update EnglishScript mirror"
```

The submodule keeps the upstream repository authoritative. Workspace-specific integrations and notes belong outside the submodule, so they do not silently fork or overwrite upstream source.
