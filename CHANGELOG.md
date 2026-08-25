# Changelog

All notable changes to Harbormaster are documented here.

## 0.1.2 — 2026-08-25

### Clarified

- Identify Harbormaster as a local Codex capability in public listing copy and starter prompts.
- Add a mandatory surface gate so hosted ChatGPT and remote sandboxes direct users to local Codex instead of presenting sandbox listeners as the user's computer.
- Document the local-execution boundary in the README and user guide.

## 0.1.1 — 2026-08-25

### Fixed

- Use an accessible dark-cyan directory brand color that meets the public plugin portal's contrast requirement.
- Add a release test that prevents future brand-color contrast regressions.

## 0.1.0 — 2026-08-25

First public release.

### Included

- Standalone Codex plugin with a capability-scoped Harbormaster skill.
- Native macOS listener and process attribution using `lsof`, `ps`, and launchd evidence.
- Optional `psutil` fallback for Linux.
- Agent-safe `who PORT --json --safe` output.
- Port reservations with explicit collision detection.
- Local append-only flight recorder for appearances, disappearances, and stops.
- One-port process control with owner and system-service guards.
- Fail-closed handling for ports held by more than one process.
- Optional loopback dashboard.
- Direct `bin/ports` launcher, public user guide, privacy policy, security policy, and brand system.
