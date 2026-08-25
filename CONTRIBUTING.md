# Contributing to Harbormaster

Harbormaster welcomes focused bug reports and proposed improvements that preserve its core promise: inspect first, act on one exact target, and leave a useful local receipt.

## Before opening an issue

- Run `./bin/ports doctor`.
- Reproduce against the latest published release.
- Remove command lines, usernames, filesystem paths, tokens, and other local identifiers.
- Prefer synthetic examples such as `example-service` on port `3000`.

## Development

```bash
git clone https://github.com/FibonacciAi/harbormaster.git
cd harbormaster
git checkout -b feature/short-name
python3 -m unittest discover -s tests -v
./bin/ports --help
```

Pull requests should be small, explain the safety effect, and add tests for changed behavior.

## Non-negotiable product rules

- Never add broad process-name termination or `killall`.
- Never weaken owner, ambiguity, or system-service checks silently.
- Keep the dashboard loopback-only by default.
- Do not add analytics or remote process-inventory collection.
- Keep agent-facing JSON bounded and free of command lines and filesystem paths.
- Use synthetic fixtures in tests and documentation.

Contributions are licensed to the project as described in [LICENSE](./LICENSE).
