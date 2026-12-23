> **Language**: English | [中文](README.zh.md)

# Obsidian Official CLI Skill

Complete reference for the official Obsidian CLI (v1.12+). All **95** commands documented.

For latest Obsidian 1.13.7 (Installer 1.12.7)  version.

## What is this?

This OpenClaw skill provides **complete access to Obsidian's official CLI** (v1.12+), enabling AI agents to:

- 📝 **Automate note-taking**: Create daily journals, meeting notes, project logs
- ✅ **Manage tasks**: Toggle task status, filter by completion, track progress
- 🔍 **Search and organize**: Find notes, create links, manage tags
- 🗄️ **Work with databases**: Query bases, create items, manage views
- 🎨 **Customize workspace**: Install themes/plugins, manage workspaces, snippets

**For OpenClaw users**: Your AI assistant can now read, write, and organize your Obsidian vault automatically.

**For developers**: Complete CLI reference with 95 commands for building Obsidian automation.

> ℹ️ The CLI binary is `obsidian-cli` inside the app, but it registers and is invoked as `obsidian` (after symlink). Commands for plugins like **Sync** and **Publish** only appear in `obsidian-cli help` once those plugins are enabled.

## Prerequisites

- **Obsidian 1.12+** (1.12.7+ recommended)
- **Platform**: macOS, Windows, or Linux
- **Obsidian must be running** (CLI connects via IPC)
- **CLI enabled** in Settings → General → Command line interface

## Installation

### Step 1: Enable CLI in Obsidian

Settings → General → Command line interface → Toggle ON. Follow the registration prompt. **Restart your terminal** when done.

### Step 2: Verify the binary is on PATH

After enabling, the CLI binary is registered for your platform. Verify:

| Platform | Verify with |
|----------|-------------|
| macOS    | `ls -l /usr/local/bin/obsidian` |
| Windows  | `Test-Path "$env:LOCALAPPDATA\Obsidian\Obsidian.com"` |
| Linux    | `ls -l ~/.local/bin/obsidian` |

### Platform notes

#### macOS — symlink registration + re-symlink pitfall

The CLI registers as `/usr/local/bin/obsidian` → `/Applications/Obsidian.app/Contents/MacOS/obsidian-cli`. Requires admin privileges.

If the symlink is missing or you want to (re)create it manually:

```bash
sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian
```

> ⚠️ **Pitfall: the CLI binary changes between Obsidian versions.** After an Obsidian update, the symlink may break or point to a stale binary. Re-run the command above, or toggle CLI off → on in Settings → General to let Obsidian re-register.
>
> A handy alias for `~/.zshrc`:
> ```bash
> alias obsidian-refresh='sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian'
> ```

Alternative without the symlink — call the binary directly via PATH:

```bash
export PATH="$PATH:/Applications/Obsidian.app/Contents/MacOS"
obsidian-cli version    # works without /usr/local/bin symlink
```

#### Windows

Registration creates `Obsidian.com` (a terminal redirector for stdin/stdout) in the install folder and adds it to PATH. **Restart your terminal** for the PATH change to take effect.

#### Linux

Binary copied to `~/.local/bin/obsidian`. Ensure `~/.local/bin` is in your PATH:

```bash
export PATH="$PATH:$HOME/.local/bin"
```

If missing:

```bash
cp /path/to/Obsidian/obsidian-cli ~/.local/bin/obsidian
chmod 755 ~/.local/bin/obsidian
```

### Test

```bash
obsidian version
obsidian vault
```

## OpenClaw Use Cases

### 📅 Daily Journal Automation

Your AI assistant can maintain your daily journal automatically:

```bash
# Create today's daily note
obsidian daily

# Add morning tasks
obsidian daily:append content="## Morning Tasks\n- [ ] Review emails\n- [ ] Plan the day"

# Add meeting notes
obsidian daily:append content="## Meeting with Team\n- Discussed project timeline\n- Next steps: ..."
```

### 📝 Meeting Notes

AI agent creates structured meeting notes from conversations:

```bash
# Create meeting note
obsidian create name="Meeting 2026-03-01" content="# Team Sync\n\n## Attendees\n- Alice\n- Bob\n\n## Discussion\n..."

# Add metadata
obsidian property:set name="type" value="meeting" file="Meeting 2026-03-01"
obsidian property:set name="date" value="2026-03-01" file="Meeting 2026-03-01"

# Bookmark for quick access
obsidian bookmark file="Meeting 2026-03-01.md"
```

### ✅ Task Management

AI agent helps you manage tasks across your vault:

```bash
# List all incomplete tasks
obsidian tasks daily todo

# Toggle task completion
obsidian task daily line=3 toggle

# Find tasks by tag
obsidian search query="- [ ]" path="Projects"
```

### 🔍 Knowledge Search & Organization

AI agent finds and connects relevant information:

```bash
# Search for project notes
obsidian search query="project alpha" path="Work"

# Find related notes
obsidian backlinks file="Project Alpha"

# Check orphaned notes
obsidian orphans
```

### 📊 Database Operations

AI agent manages your Obsidian databases:

```bash
# List all databases
obsidian bases

# Query database
obsidian base:query file="Projects" format=json

# Create new item
obsidian base:create name="New Project" content="Description..."
```

### 🎨 Workspace Customization

AI agent sets up your workspace:

```bash
# Install plugin
obsidian plugin:install id="dataview" enable

# Switch theme
obsidian theme:set name="Minimal"

# Enable a CSS snippet
obsidian snippet:enable name="my-snippet"
```

## Quick Examples

```bash
# Daily notes
obsidian daily
obsidian daily:append content="- [ ] Task"

# Files
obsidian create name="Note" content="Hello"
obsidian read file="Recipe"
obsidian search query="meeting"

# Tasks
obsidian tasks daily todo
obsidian task daily line=3 toggle

# Tags & Properties
obsidian tags counts sort=count
obsidian property:set name="status" value="done" file="Note"

# Bookmarks
obsidian bookmark file="important.md"
obsidian bookmarks

# Bases (Database)
obsidian bases
obsidian base:query file="MyBase" format=json

# History
obsidian history file="Note"
obsidian history:restore file="Note" version=3

# Plugins
obsidian plugins filter=community
obsidian plugin:install id="dataview" enable

# Developer
obsidian devtools
obsidian eval code="app.vault.getFiles().length"
```

> Commands for the **Sync** and **Publish** plugins only appear after those plugins are enabled. Run `obsidian-cli help` again to see them.

## OpenClaw Integration Tips

### Best Practices

1. **Keep Obsidian running**: CLI requires Obsidian app to be open
2. **Use `file=` for flexibility**: Resolves by name, works across folders
3. **Batch operations**: Combine commands for complex workflows
4. **Error handling**: Check if Obsidian is running before CLI calls
5. **Re-symlink after updates**: On macOS, the binary changes between releases — keep the `obsidian-refresh` alias handy

### Common Patterns

**Daily workflow automation:**
```bash
# Morning routine
obsidian daily
obsidian daily:append content="## Today's Goals\n- [ ] Review PRs\n- [ ] Write docs"
obsidian tasks daily todo
```

**Note creation with metadata:**
```bash
# Create note with properties
obsidian create name="Article Idea" content="# New Article\n\nIdea: ..."
obsidian property:set name="status" value="draft" file="Article Idea"
obsidian property:set name="tags" value="writing" file="Article Idea"
obsidian bookmark file="Article Idea.md"
```

**Search and link:**
```bash
# Find related notes and create connections
obsidian search query="machine learning" path="Research"
obsidian backlinks file="ML Overview"
obsidian links file="ML Overview"
```

**Workspace setup:**
```bash
# Set up coding environment
obsidian plugin:enable id="dataview"
obsidian theme:set name="Minimal"
obsidian snippet:enable name="wide-view"
```

### Error Handling

```bash
# Check if Obsidian is running
if pgrep -x "Obsidian" > /dev/null; then
    obsidian daily
else
    echo "Please start Obsidian first"
fi
```

## Complete Documentation

See [SKILL.md](SKILL.md) for all **95** commands with full parameter documentation and the re-symlink troubleshooting recipe.

## Troubleshooting

### "Cannot connect to Obsidian"
- Ensure Obsidian is running
- Enable CLI in Settings → General → Command line interface

### "Command not found: obsidian"
```bash
# macOS: (re)create symlink
sudo ln -sf /Applications/Obsidian.app/Contents/MacOS/obsidian-cli /usr/local/bin/obsidian

# Linux: copy binary if missing
cp /path/to/Obsidian/obsidian-cli ~/.local/bin/obsidian
chmod 755 ~/.local/bin/obsidian

# Or use full path
/Applications/Obsidian.app/Contents/MacOS/obsidian-cli version
```

### Commands broke after an Obsidian update
- The CLI binary changes between releases — re-create the symlink (see above) or toggle CLI off → on in Settings → General.

### "File not found"
- Use `file=<name>` for wikilink-style resolution (no path, no .md)
- Use `path=<path>` for exact paths (include folder and .md)

### Multi-vault
```bash
# Target specific vault (must be FIRST parameter)
obsidian vault="Work" daily
obsidian vault="Notes" search query="test"
```

### Plugin-conditional commands not appearing
- Some commands only appear when their plugin is enabled (Sync → `sync:*`, Publish → `publish:*`).
- Enable the plugin in Settings → Community plugins (Sync / Publish), then re-run `obsidian-cli help` to see its commands.

## Resources

- **Official Docs**: https://obsidian.md/help/cli
- **Obsidian Download**: https://obsidian.md/download
- **GitHub mirror**: https://github.com/alexanderkinging/obsidian-official-cli
- **ClawHub**: https://clawhub.ai/obsidian-cli-official