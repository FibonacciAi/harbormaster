# Security Policy

## Supported versions

Security fixes are applied to the latest published Harbormaster release.

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |
| Earlier | No |

## Safety boundary

Harbormaster can inspect local processes and, after explicit confirmation, send a termination signal to one selected process. Its core controls are:

- exact-port targeting rather than process-name targeting;
- current-user ownership verification;
- refusal of unknown, ambiguous, or likely system-service targets;
- graceful termination before any stronger action;
- loopback-only dashboard guidance;
- safe JSON that omits command lines and filesystem paths;
- local-only history and reservations.

`--yes` and `--force` are explicit human overrides. They should not be used in unattended automation or by an agent without a fresh owner inspection and exact operator authorization.

## Report a vulnerability

Use GitHub's private **Report a vulnerability** flow in the repository Security tab. If that flow is unavailable, open a minimal public issue asking for a private contact channel.

Do not place secrets, raw process inventories, command lines, local paths, usernames, or files from `~/.harbormaster/` in a public report.

Include only the minimum reproducible information:

- Harbormaster version and commit;
- operating system and Python version;
- affected command;
- synthetic reproduction steps;
- expected and observed safety behavior.

Please allow a reasonable period for investigation before public disclosure.
