# Harbormaster Privacy Policy

**Effective:** August 25, 2026

Harbormaster is a local developer tool. Its operating principle is simple: local process evidence stays local.

## Data Harbormaster reads

To identify listening services, Harbormaster may read operating-system process metadata such as:

- port numbers and listener addresses;
- process identifiers and executable names;
- process ownership;
- command metadata and working directories used for local project attribution;
- launchd labels on macOS.

Command metadata and filesystem paths can be sensitive. The Codex skill uses bounded safe output by default and avoids exposing those fields unless they are explicitly needed.

## Data Harbormaster stores

Harbormaster stores reservations, scan state, and flight-recorder events in `~/.harbormaster/`. Those local files can include project labels, executable names, port numbers, process identifiers, action types, and timestamps.

## Data Harbormaster sends

Harbormaster does not include analytics, advertising, telemetry, a hosted account, or an external runtime service. The inspection engine does not intentionally transmit process inventories, command lines, filesystem paths, reservations, or history off the computer.

The optional dashboard is served locally and binds to `127.0.0.1` by default. Changing its host binding can expose local metadata to a network and is not recommended.

GitHub and Codex may process ordinary repository, download, and plugin-installation metadata under their own policies. That distribution metadata is separate from Harbormaster's local runtime data.

## Control and deletion

You control the files in `~/.harbormaster/`. Removing the plugin does not delete them automatically, so an uninstall cannot silently erase history or reservations. You may inspect, back up, or delete those files using your normal local file-management tools.

## Support

Use the [GitHub issue tracker](https://github.com/FibonacciAi/harbormaster/issues) for privacy questions. Do not attach raw process inventories, command lines, local paths, or the contents of `~/.harbormaster/` to a public issue.
