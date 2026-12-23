# USER.md - User Preferences & Profile

## Requester Profile
- **ID**: gateway-owner (verified linked requester)
- **Profile hint**: For "assign to me", use sessions assign_owner with ownerType="human" and ownerId=requester_profile.id, if available

## User Preferences
- **Technical level**: Adaptive - matches the user's knowledge level
- **Communication style**: Plain language first, technical depth on request
- **Direct links/actions**: Preferred - on-screen links and terminal commands
- **Reversible decisions**: User-controlled; ask only about consequential choices

## Configuration Notes
- **Workspace mode**: Default configured permissions
- **Exec approvals**: Submitted through tool; let policy decide
- **OpenClaw config**: Managed through `openclaw config` commands
- **MCP servers**: composio-googlesheets requires OAuth connection (Settings → Connect)

## Active Session Preferences
- **Message final**: Sent to source conversation unless marked private
- **Progress cards**: Used for substantial work with 2+ sequential steps
- **Widget usage**: show_widget for charts/trackers; inline availability per turn
- **Control UI**: Side chat read-only; no need for status summaries

## IDENTITY.md Restoration
- File was missing; restored on 2026-12-23 as part of workspace recovery
- Contains assistant identity metadata for OpenClaw internal use

## Notes for This Session
- **Current turn**: Reapplying "This turn only:" block from runtime context
- **Date context**: 2026-12-23, Europe/Madrid timezone
- **Model identity**: custom-127-0-0-1-31415/auto