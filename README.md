# Harbormaster

**The anti-killall for Codex and local development.**

Harbormaster shows which project owns a listening port, flags reservation collisions, keeps a flight recorder for vanished services, and frees exactly one explicitly chosen process.

This repository packages FibonacciAi's existing Harbormaster as a standalone Codex plugin. It is intentionally independent from Whitespace. Whitespace may consume a small versioned discovery contract, but neither product requires the other.

## Plugin layout

- `plugins/harbormaster/.codex-plugin/plugin.json` — Codex plugin manifest
- `plugins/harbormaster/skills/harbormaster/SKILL.md` — safe agent operating contract
- `plugins/harbormaster/scripts/harbormaster.py` — bundled CLI engine
- `.agents/plugins/marketplace.json` — repository marketplace entry

## Safety model

- Read-only inspection first
- One port and one process at a time
- Owner verification before termination
- Graceful termination before force
- No `killall`
- Agent-safe JSON that omits command lines and filesystem paths
- Local reservations and append-only flight-recorder history

The macOS CLI uses native `lsof` and `ps` evidence without requiring `psutil`. `psutil` remains an optional cross-platform fallback, and Flask is optional for the dashboard.

## Local verification

```bash
python3 -m unittest discover -s tests -v
python3 /path/to/plugin-creator/scripts/validate_plugin.py plugins/harbormaster
```

## Publication gates

The source is local-only until its licensing, public repository metadata, clean-install test, and final marketplace package are explicitly approved.
