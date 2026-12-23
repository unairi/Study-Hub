# Google Sheets Resources Extraction

This tool extracts resources from Google Sheets using Gmail/GSheets integration and syncs them to SQLite or JSON for the resources page.

## Prerequisites

1. **OAuth Setup for MCP Servers** - Both `composio-googlesheets` and `composio-gmail` MCP servers require OAuth authorization.

2. **Python 3.x** with Flask

3. **Google Account** with access to the target spreadsheets

## Quick Start

### 1. Connect MCP Servers

Run the OAuth setup script:

```bash
./setup_oauth.sh
```

Or manually connect via OpenClaw CLI:

```bash
openclaw mcp connect composio-googlesheets
openclaw mcp connect composio-gmail
```

### 2. Find Your Sheet ID

Google Sheet URL format: `https://docs.google.com/spreadsheets/d/SHEET_ID/edit`

Example:
- URL: `https://docs.google.com/spreadsheets/d/1abcDEFGHIJKLmnOPQRSTuvwxYZ1234567890/edit`
- Sheet ID: `1abcDEFGHIJKLmnOPQRSTuvwxYZ1234567890`

### 3. Run the Sync

```bash
# Sync to JSON
python3 resources_sync.py --output-format json --sheet-id YOUR_SHEET_ID

# Sync to SQLite
python3 resources_sync.py --output-format sqlite --sheet-id YOUR_SHEET_ID
```

### 4. Start the API Server

```bash
python3 resources_api.py
```

Access at: `http://localhost:5000`

## Usage

### resources_sync.py

Extracts and syncs Google Sheets data.

**Options:**
- `--output-format`: `sqlite` or `json` (default: `json`)
- `--output-file`: Output file path
- `--sheet-id`: Specific Google Sheet ID
- `--sheet-name`: Sheet tab name (default: `Sheet1`)
- `--dry-run`: Preview without writing

**Examples:**
```bash
# Dry run to preview data
python3 resources_sync.py --dry-run --sheet-id YOUR_SHEET_ID

# Sync to custom file
python3 resources_sync.py --output-format sqlite --output-file my_resources.db --sheet-id YOUR_SHEET_ID
```

### resources_api.py

Flask API server providing REST endpoints.

**Endpoints:**
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/resources` | GET | List all resources (filterable) |
| `/api/resources/<id>` | GET | Get single resource |
| `/api/resources/random` | GET | Get random resources |
| `/api/resources/subject=X` | GET | Filter by subject |
| `/api/resources/type=X` | GET | Filter by type |
| `/api/subjects` | GET | List all subjects |
| `/api/types` | GET | List all types |
| `/api/status` | GET | Get sync status |
| `/api/sync` | POST | Trigger sync |
| `/resources` | GET | HTML resources page |

**Query Parameters:**
- `subject`: Filter by subject
- `type`: Filter by type
- `external`: `true` for external resources only
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 50)

## Data Structure

### Expected Google Sheet Columns

| Column | Required | Description |
|--------|----------|-------------|
| `title` | Yes | Resource title |
| `link` | Yes | URL to the resource |
| `subject` | No | Subject area (e.g., "Math | Algebra") |
| `type` | No | Resource type (`document`, `video`, `link`) |
| `external_badge` | No | Boolean - true if external resource |

### Output JSON Format

```json
{
  "metadata": {
    "total_resources": 10,
    "last_updated": "2026-12-23T13:36:00"
  },
  "resources": [
    {
      "title": "Algebra Fundamentals",
      "link": "https://docs.google.com/document/d/...",
      "subject": "Math | Algebra",
      "type": "document",
      "external_badge": false
    }
  ]
}
```

## Gmail Integration (Optional)

To discover Google Sheet URLs from emails:

```python
from resources_sync import discover_sheets_from_gmail

# Find emails with spreadsheet attachments
sheet_urls = discover_sheets_from_gmail('has:attachment filename:spreadsheet')
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `RESOURCES_DB` | `resources.db` | SQLite database path |
| `RESOURCES_JSON` | `resources.json` | JSON file path |
| `USE_SQLITE` | `true` | Use SQLite backend |

## Integration with OpenClaw

To integrate with your OpenClaw workspace:

1. Place files in your workspace
2. Configure MCP OAuth in Settings → Plugins
3. Run sync script as needed
4. Start API server as a background service

## Troubleshooting

### MCP Server Not Connected

Error: `MCP server composio-googlesheets unavailable: requires OAuth authorization`

Solution: Follow the OAuth connection steps in the setup guide.

### Empty Results

If you get 0 resources:
1. Verify sheet ID is correct
2. Check sheet has headers matching expected columns
3. Ensure your Google account has read access to the sheet

### API Returns 500 Errors

1. Check if database file exists and is readable
2. Verify Flask is running (`python3 resources_api.py`)
3. Check logs for error messages

## File Structure

```
workspace/
├── resources_sync.py      # Sync script
├── resources_api.py       # Flask API server
├── setup_oauth.sh         # OAuth setup script
├── requirements.txt       # Python dependencies
├── resources.json         # Generated JSON output
├── resources.db           # Generated SQLite database
└── GOOGLE_SHEETS_README.md
```