# Harbormaster User Guide

Harbormaster answers a deceptively important local-development question: **what exactly owns this port?** It combines a read-first Codex skill with a standalone command-line engine. Both use the same local evidence and safety rules.

## 1. Choose your surface

Harbormaster's process inspection runs only in a **local Codex task on the computer being inspected**, or through the direct CLI on that computer. Hosted ChatGPT and Codex cloud run in isolated environments and cannot see your Mac's process table. On those surfaces, Harbormaster explains the boundary and directs you to local Codex instead of scanning the sandbox.

### Codex plugin

```bash
codex plugin marketplace add FibonacciAi/harbormaster
codex plugin add harbormaster@harbormaster
```

Start a new Codex task after installation. Natural-language requests include:

- “Show me the dev servers listening on this Mac.”
- “Who owns port 5173?”
- “Is anything violating my port reservations?”
- “Why did the service on 3000 disappear?”
- “Free port 8080.” Harbormaster will inspect first and ask you to confirm the exact target.

### Direct CLI

```bash
git clone https://github.com/FibonacciAi/harbormaster.git
cd harbormaster
./bin/ports doctor
```

Use `./bin/ports` from the repository, or symlink it into a directory on your `PATH`:

```bash
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/bin/ports" "$HOME/.local/bin/ports"
```

The examples below use `ports`.

## 2. Understand the model

- A **listener** is a process accepting TCP connections on a local port.
- A **project** is Harbormaster's best attribution from the process working directory, executable, command metadata, or launchd identity.
- A **reservation** states which project you expect to use a port.
- A **collision** means a known live project differs from the known reserved project. Unknown attribution does not become a false accusation.
- The **flight recorder** is append-only local history for observed appearances, disappearances, and Harbormaster stops.

Attribution is evidence, not omniscience. When owner or project identity cannot be verified, Harbormaster says so and refuses destructive action by default.

## 3. Inspect the harbor

### List listeners

```bash
ports list
ports list --dev
ports list --project my-app
```

`--dev` narrows the view to common development runtimes such as Node, Python, Ruby, Go, and local framework servers.

### Inspect one port

```bash
ports who 3000
ports who 3000 --json --safe
```

Use `--json --safe` for automation and agents. Safe JSON intentionally omits:

- full command lines;
- working directories;
- project-root filesystem paths;
- arbitrary environment data.

It retains the bounded facts needed for a decision: port, PID, executable label, attributed project, listener addresses, ownership classification, reservation, and collision status.

### Inspect one project

```bash
ports project my-app
```

This is useful when a project starts several listeners—for example, a frontend, API, and hot-reload socket.

## 4. Prevent collisions with reservations

Reserve a port for an expected project:

```bash
ports reserve 3000 web-app
ports reserve 5432 local-postgres --note "development database"
```

If a known different project later occupies the port, Harbormaster marks a collision.

```bash
ports reservations
```

Release a reservation only when you no longer want it:

```bash
ports unreserve 3000
```

Reservations are advisory guardrails. They do not bind the socket, start a service, or automatically terminate anything.

## 5. Stop exactly one listener

The normal flow is intentionally interactive:

```bash
ports who 3000
ports free 3000
```

Before sending a signal, Harbormaster checks:

1. the port currently has one attributable holder;
2. the process belongs to the current user;
3. the target is not classified as a likely system service;
4. the operator confirms the displayed target.

Harbormaster sends a graceful termination signal first and records the result locally. It does not kill processes merely because they share an executable name.

### Overrides

`--yes` skips the interactive confirmation. `--force` overrides ownership or system-service guards. These are deliberate human escape hatches:

```bash
ports free 3000 --yes
ports free 3000 --force
```

Do not use either flag in unattended automation. The Codex skill does not use them unless you explicitly request the exact override after reviewing owner evidence.

## 6. Investigate disappearances

```bash
ports history
ports history 3000
ports history --limit 100
```

A `vanished` event means a previously observed listener is no longer present. It does **not** prove the process crashed; the service may have exited normally, restarted on another port, or been stopped elsewhere.

Harbormaster updates the flight recorder when it scans. If you need continuous observation, use:

```bash
ports watch --dev
ports watch --project my-app --interval 2
```

Press Control-C to stop watching.

## 7. Use the local dashboard

The dashboard is optional and requires Flask:

```bash
python3 -m pip install flask
ports serve
```

The default address is [http://127.0.0.1:7717](http://127.0.0.1:7717). It refreshes the harbor view, exposes reservations and local history, and keeps one-port actions explicit.

Keep the dashboard bound to `127.0.0.1`. Binding to `0.0.0.0` can expose local process metadata and control to other devices on the network.

## 8. Command reference

| Command | Purpose | Changes state? |
| --- | --- | --- |
| `ports list [--dev] [--project NAME]` | List listening ports | No |
| `ports who PORT [--json] [--safe]` | Inspect one port | No |
| `ports project NAME` | Show a project's listeners | No |
| `ports reservations` | Show expected owners and collisions | No |
| `ports history [PORT] [--limit N]` | Read the local flight recorder | No |
| `ports watch [--interval S]` | Continuously refresh a terminal view | No |
| `ports doctor` | Check local tools and optional dependencies | No |
| `ports reserve PORT [PROJECT]` | Set a local expectation | Yes |
| `ports unreserve PORT` | Remove a local expectation | Yes |
| `ports free PORT` | Stop one confirmed holder | Yes |
| `ports serve [--port N]` | Run the loopback dashboard | Starts a local service |

## 9. Local data and privacy

Harbormaster stores its state under:

```text
~/.harbormaster/
  history.jsonl
  reservations.json
  state.json
```

These files can contain local project labels, process names, port numbers, and event times. They are not uploaded by Harbormaster. Treat them as private development metadata and do not attach them wholesale to public bug reports.

See [PRIVACY.md](../PRIVACY.md) for the product policy.

## 10. Troubleshooting

### “lsof is missing”

macOS ships with `lsof`. On Linux, install your distribution's `lsof` package or the optional Python fallback:

```bash
python3 -m pip install psutil
```

### “Flask is missing”

Only the dashboard needs Flask:

```bash
python3 -m pip install flask
```

All inspection and process-control commands continue to work without it.

### Harbormaster cannot verify the owner

This is a safety stop, not a crash. Inspect the process with your operating-system tools. If you still choose to override the guard, use `--force` directly as the human operator; do not delegate that choice to an agent.

### Codex does not see the plugin after install

Confirm installation:

```bash
codex plugin list
```

Then start a new Codex task. Plugin skills are loaded when a task begins.

### Remove the plugin

```bash
codex plugin remove harbormaster@harbormaster
codex plugin marketplace remove harbormaster
```

Removing the plugin does not delete `~/.harbormaster`. That separation prevents an uninstall from silently erasing your local reservations or history.
