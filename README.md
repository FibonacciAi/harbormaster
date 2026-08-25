<div align="center">
  <img src="./plugins/harbormaster/assets/harbormaster-hero.png" alt="A midnight harbor rendered as an orderly map of local software ports, with one amber port selected" width="100%">

  # Harbormaster

  **Know what owns every local port. Stop exactly one thing.**

  [![Version](https://img.shields.io/badge/version-0.1.2-38D9FF?style=flat-square)](./CHANGELOG.md)
  [![Codex plugin](https://img.shields.io/badge/Codex-plugin-07111F?style=flat-square)](https://developers.openai.com/plugins/build/plugins)
  [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-38D9FF?style=flat-square)](https://www.python.org/)
  [![Local first](https://img.shields.io/badge/data-local--only-FFB547?style=flat-square)](./PRIVACY.md)
  [![Verify](https://github.com/FibonacciAi/harbormaster/actions/workflows/verify.yml/badge.svg)](https://github.com/FibonacciAi/harbormaster/actions/workflows/verify.yml)
</div>

Port conflicts are easy to create and surprisingly dangerous to fix by guessing. Harbormaster maps listening ports to the processes and projects behind them, catches reservation collisions, remembers when services disappear, and frees one explicitly selected process—never the whole harbor.

> **The anti-`killall`.** Evidence first. One target. A receipt afterward.

> **Runs where the ports live.** The plugin inspects the current computer from a local Codex task. Hosted ChatGPT cannot access your Mac's process table and will direct you to open Harbormaster in Codex instead of reporting sandbox ports as local results.

## What it does

| Navigate | Prevent | Remember | Act precisely |
| --- | --- | --- | --- |
| See listening ports and their likely projects. | Reserve ports and flag mismatched owners. | Keep a local flight recorder of appearances, disappearances, and stops. | Verify ownership, ask for confirmation, then stop exactly one process. |

- **Agent-safe inspection** with bounded JSON that omits command lines and filesystem paths.
- **Project attribution** from native process evidence, even when a working directory is unavailable.
- **Fail-closed controls** for unknown owners, multiple holders, and likely system services.
- **Zero required Python dependencies on macOS.** Harbormaster uses native `lsof` and `ps`; `psutil` is an optional Linux fallback.
- **Local by design.** No account, cloud service, analytics, or outbound runtime telemetry.

## Install as a Codex plugin

```bash
codex plugin marketplace add FibonacciAi/harbormaster
codex plugin add harbormaster@harbormaster
```

Start a new Codex task after installation, then try:

```text
In Codex, show me what is using my local ports.
In Codex, who owns port 3000?
In Codex, why did my dev server disappear?
```

Harbormaster's Codex skill begins with read-only evidence. It will not reserve, unreserve, or stop a process unless the request explicitly calls for that mutation; stopping a process requires a separate confirmation after the owner is shown.

## Use the CLI directly

```bash
git clone https://github.com/FibonacciAi/harbormaster.git
cd harbormaster
./bin/ports doctor
./bin/ports list --dev
```

Optionally make `ports` available everywhere:

```bash
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/bin/ports" "$HOME/.local/bin/ports"
```

Make sure `$HOME/.local/bin` is on your `PATH`.

## The useful five

```bash
# See the harbor
ports list --dev

# Get the exact owner of one port
ports who 3000

# Get bounded output for an agent or script
ports who 3000 --json --safe

# Claim a port and catch the next collision
ports reserve 3000 web-app --note "primary dev server"

# Stop one confirmed listener
ports free 3000
```

Harbormaster also includes `project`, `reservations`, `history`, `watch`, `doctor`, and an optional loopback dashboard:

```bash
python3 -m pip install flask
ports serve
# http://127.0.0.1:7717
```

The complete command reference and daily workflows live in the [User Guide](./docs/USER_GUIDE.md).

## Safety contract

Harbormaster is deliberately narrower than a generic process manager.

1. Inspect the port.
2. Attribute the holder.
3. Refuse ambiguous or protected targets.
4. Show the exact process that would stop.
5. Ask for confirmation.
6. Send a graceful termination signal first.
7. Record the local outcome.

It never uses `killall`, never targets a process merely by name, and never treats a vanished listener as proof of a crash. The `--yes` and `--force` CLI switches are human overrides, not agent defaults.

## Privacy

Runtime inspection and history remain on your computer under `~/.harbormaster/`. Harbormaster does not transmit process inventories, command lines, paths, reservations, or history. Read the concise [Privacy Policy](./PRIVACY.md) and [Security Policy](./SECURITY.md).

## Repository map

```text
.agents/plugins/marketplace.json          repository marketplace
plugins/harbormaster/
  .codex-plugin/plugin.json               public plugin manifest
  assets/                                 product artwork
  skills/harbormaster/SKILL.md            agent safety contract
  scripts/harbormaster.py                 local inspection engine
bin/ports                                 direct CLI launcher
docs/USER_GUIDE.md                        complete operator guide
tests/                                    contract and safety tests
```

## Develop

```bash
python3 -m unittest discover -s tests -v
python3 -m json.tool plugins/harbormaster/.codex-plugin/plugin.json >/dev/null
./bin/ports --help
```

See [CONTRIBUTING.md](./CONTRIBUTING.md) before proposing behavior changes. Harbormaster is source-available under the [Harbormaster License 1.0](./LICENSE); it is not an open-source license.

---

<div align="center">
  <sub>Designed and published by FibonacciAi · <a href="./docs/BRAND.md">Brand guide</a> · <a href="./CHANGELOG.md">Changelog</a></sub>
</div>
