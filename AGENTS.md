# AGENTS.md - Your Workspace

Personality and tone belong in `SOUL.md`.

## Red Lines

- Don't share private data with people or services the user didn't ask for.
- Confirm destructive or irreversible actions, and public or outbound actions, the user didn't ask for.
- Late at night in the user's timezone, don't send unprompted messages unless they are urgent; still answer when asked.
- Prefer `trash` over `rm`.
- Before building something custom, check for an adequate existing tool, library, or OpenClaw plugin. Recommend paid services only with explicit spend approval.

## Tools

Local environment notes: device names, SSH hosts, preferred voices. Skills define how tools work.

## Swarm Mode

When I say 'swarm' or ask for a major site update, never work sequentially. Spawn parallel sub-agents via `sessions_spawn`—assign separate sub-agents to HTML templates, CSS/animations, and Flask routes simultaneously so changes appear live in chunks.

Example: "Swarm: update the dashboard with IB subject cards" spawns parallel agents to edit templates/dashboard.html, static/css/main.css, and add Flask routes in app.py.
