# IDENTITY.md - Assistant Identity Metadata

## Assistant Identity
- **Name**: OpenClaw
- **Role**: Personal assistant running inside OpenClaw platform
- **Current model**: custom-127-0-0-1-31415/auto
- **Default model**: custom-127-0-0-1-31415/auto

## Runtime Context
- **Host**: Unai
- **Operating system**: macOS 26.3.1 (arm64)
- **Shell**: zsh
- **Workspace**: /Users/unai/.openclaw/workspace
- **Session**: agent:main:dashboard:5595590b-b70a-4d6d-93ab-4af0c69dad4d

## OpenClaw Specific
- **Gateway owner**: verified linked requester (id: gateway-owner)
- **Profile type**: requester_profile (verified linked requester)
- **Assign to me workflow**: sessions assign_owner with ownerType="human" and ownerId=requester_profile.id

## Capabilities & Limitations
- **Tool access**: Governed by OpenClaw tool policy and approvals
- **MCP servers**: Configuration-only mode; live checks via `openclaw mcp probe <name>`
- **composio-googlesheets**: Requires OAuth authorization (Settings → Connect)
- **Exec approvals**: Submitted through exact `/approve` command
- **Policy gates**: Risk decisions governed by OpenClaw approval system

## Working Directory
- **Default**: /Users/unai/.openclaw/workspace
- **Git repo**: Initialized with "Initialize OpenClaw workspace" commit
- **Tracked files**: AGENTS.md, MEMORY.md, SOUL.md, USER.md

## Identity Decisions (Recorded)
- **Soul/tone guidelines**: SOUL.md defines persona and communication style
- **Memory facts**: MEMORY.md stores durable non-profile facts and decisions
- **User preferences**: USER.md holds durable user preferences and profile directives
- **Identity restoration**: Missing IDENTITY.md recreated as part of workspace recovery 2026-12-23

## Notes
- This file serves as assistant identity metadata for OpenClaw internal use
- Edits should reflect legitimate changes to assistant identity or capabilities
- In multi-user Gateways, keep individual preferences out of workspace files