#!/bin/bash
# OAuth Setup Script for Google Sheets Resources Sync
# 
# This script helps set up OAuth authentication for the composio-goglesheets MCP server.
#
# Steps:
# 1. Connect the Google Sheets MCP server via OAuth
# 2. Run the sync script to extract resources
# 3. Start the API server to serve the resources

set -e

echo "=== Google Sheets Resources Sync - OAuth Setup ==="
echo ""

# Check if OpenClaw is available
if ! command -v openclaw &> /dev/null; then
    echo "ERROR: openclaw command not found"
    echo "Please install OpenClaw first"
    exit 1
fi

echo "Step 1: Check MCP status"
echo "Run 'openclaw mcp status' to see current MCP server status"
openclaw mcp status 2>/dev/null || echo "Could not get full MCP status"

echo ""
echo "Step 2: Connect Google Sheets MCP server"
echo "=========================================="
echo ""
echo "To connect the composio-googlesheets MCP server, you need to:"
echo ""
echo "Option A: Via OpenClaw CLI"
echo "  openclaw mcp connect composio-googlesheets"
echo ""
echo "Option B: Via Settings UI (if available)"
echo "  - Open the OpenClaw dashboard"
echo "  - Go to Settings → Plugins"
echo "  - Find 'composio-googlesheets' and click Connect"
echo ""
echo "After connecting, you'll need:"
echo "  - Google account with access to target spreadsheets"
echo "  - Permission to read the specific sheets"
echo ""

echo "Step 3: Find your Google Sheet URLs"
echo "===================================="
echo ""
echo "You can find Google Sheet URLs in several ways:"
echo ""
echo "A. Share email with sheets:"
echo "   python resources_sync.py --discover-from-gmail"
echo ""
echo "B. Manual input:"
echo "   python resources_sync.py --sheet-id YOUR_SHEET_ID"
echo ""
echo "C. Find sheet ID from URL:"
echo "   Google Sheet URL: https://docs.google.com/spreadsheets/d/1abcDEFGHIJKL/edit#gid=0"
echo "   Sheet ID: 1abcDEFGHIJKL"
echo ""

echo "Step 4: Run the sync"
echo "===================="
echo ""
echo "Examples:"
echo "  # Sync to JSON:"
echo "  python resources_sync.py --output-format json --sheet-id YOUR_SHEET_ID"
echo ""
echo "  # Sync to SQLite:"
echo "  python resources_sync.py --output-format sqlite --sheet-id YOUR_SHEET_ID"
echo ""
echo "  # Dry run (preview):"
echo "  python resources_sync.py --dry-run --sheet-id YOUR_SHEET_ID"
echo ""

echo "Step 5: Start the API server"
echo "============================="
echo ""
echo "Start the Flask API:"
echo "  python resources_api.py"
echo ""
echo "Access at: http://localhost:5000"
echo "Resources page: http://localhost:5000/resources"
echo "API endpoint: http://localhost:5000/api/resources"
echo ""

echo "=== Setup Complete ==="
echo ""
echo "For more help, see the README.md file or the AGENTS.md"