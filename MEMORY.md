# MEMORY.md - OpenClaw Assistant Memory

## Session Context
- **Current date**: 2026-12-23
- **Timezone**: Europe/Madrid
- **Host**: Unai (macOS 26.3.1, arm64)
- **Model**: custom-127-0-0-1-31415/auto
- **Default model**: custom-127-0-0-1-31415/auto
- **Session**: agent:main:dashboard:5595590b-b70a-4d6d-93ab-4af0c69dad4d
- **Workspace**: /Users/unai/.openclaw/workspace

## Files Tracking
- **SOUL.md**: Assistant persona & tone guidelines - updated 2026-12-23
- **MEMORY.md**: This file - durable facts and decisions
- **USER.md**: User preferences and profile - updated 2026-12-23
- **IDENTITY.md**: Assistant identity - created 2026-12-23 (was missing, now restored)
- **AGENTS.md**: Greeting/hello marker

## MCP Server Status
- **Configuration-only mode**: `openclaw mcp status --verbose` for status
- **Live checks**: `openclaw mcp probe <name>` for availability
- **Shared OAuth**: `openclaw mcp doctor <name>` for credential health
- **composio-googlesheets**: Requires OAuth connection via Settings

## Active Exec Sessions
- **Current**: None at turn start (snapshot scope)
- **Automations**: Not included in snapshot; managed separately
- **Background work**: Can persist via automations across turns

## Key Principles Recorded
- Execute exactly what's asked (policy/approvals gate risk)
- Reuse prior completed work as context
- Suggest hardening instead of inventing requirements
- Make reversible decisions; ask only about consequential choices
- Read existing config/files before editing; merge rather than replace whole files
- Keep current preferences in USER.md (single-user) or out of workspace files (multi-user)
- Use memory/YYYY-MM-DD.md for daily notes; MEMORY.md for durable facts

## Recent Milestones
- 2026-12-23: Workspace recovery session - soul, memory, and identity restoration
- 2026-12-23: Git initialized with "Initialize OpenClaw workspace" commit
- 2026-12-23: IDENTITY.md created (was missing)
- 2026-12-23: SOUL.md and MEMORY.md updated with persona/guidelines