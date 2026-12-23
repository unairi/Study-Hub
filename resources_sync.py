#!/usr/bin/env python3
"""
Google Sheets Resources Extraction Script

This script connects to Google Sheets via the composio-goglesheets MCP server,
extracts resource data (title, link, subject, type, external badge status),
and syncs it to SQLite or JSON for the resources page.

Prerequisites:
1. OAuth connection for composio-googlesheets MCP server
2. Optionally: Gmail integration to discover sheet URLs from emails

Usage:
    python resources_sync.py [--output-format sqlite|json] [--output-file FILE]
"""

import argparse
import json
import sqlite3
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional, Any


# Resource data structure
RESOURCE_FIELDS = ['title', 'link', 'subject', 'type', 'external_badge']


def init_sqlite_db(db_path: str = 'resources.db') -> sqlite3.Connection:
    """Initialize SQLite database with resources table."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            subject TEXT,
            type TEXT DEFAULT 'document',
            external_badge BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            source_sheet TEXT,
            UNIQUE(title, link)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sheet_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sheet_url TEXT NOT NULL,
            sheet_name TEXT,
            last_synced TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            record_count INTEGER DEFAULT 0
        )
    ''')
    
    conn.commit()
    return conn


def save_to_json(resources: List[Dict], output_file: str = 'resources.json') -> None:
    """Save resources to JSON file."""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'metadata': {
                'total_resources': len(resources),
                'last_updated': datetime.now().isoformat(),
                'generated_by': 'resources_sync.py'
            },
            'resources': resources
        }, f, indent=2, ensure_ascii=False)


def save_to_sqlite(resources: List[Dict], conn: sqlite3.Connection, 
                   source_sheet: Optional[str] = None) -> None:
    """Save resources to SQLite database."""
    cursor = conn.cursor()
    
    for resource in resources:
        # Check if resource already exists
        cursor.execute(
            'SELECT id FROM resources WHERE title = ? AND link = ?',
            (resource.get('title'), resource.get('link'))
        )
        
        if cursor.fetchone():
            # Update existing
            cursor.execute('''
                UPDATE resources 
                SET subject = ?, type = ?, external_badge = ?, updated_at = CURRENT_TIMESTAMP,
                    source_sheet = ?
                WHERE title = ? AND link = ?
            ''', (
                resource.get('subject'),
                resource.get('type'),
                resource.get('external_badge', False),
                source_sheet,
                resource.get('title'),
                resource.get('link')
            ))
        else:
            # Insert new
            cursor.execute('''
                INSERT INTO resources (title, link, subject, type, external_badge, source_sheet)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                resource.get('title'),
                resource.get('link'),
                resource.get('subject'),
                resource.get('type', 'document'),
                resource.get('external_badge', False),
                source_sheet
            ))
    
    # Update sheet source tracking
    cursor.execute('''
        INSERT OR REPLACE INTO sheet_sources 
        (sheet_url, sheet_name, record_count, last_synced)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
    ''', (source_sheet, source_sheet or 'unknown', len(resources)))
    
    conn.commit()


def extract_resources_from_sheet(sheet_data: List[Dict], sheet_url: str = '') -> List[Dict]:
    """
    Extract and normalize resources from raw sheet data.
    
    Expected sheet data format:
    [
        {
            'title': 'Resource Title',
            'link': 'https://...',
            'subject': 'Math | Science | ...',
            'type': 'document | video | link | ...',
            'external_badge': True | False
        }
    ]
    """
    resources = []
    
    for row in sheet_data:
        resource = {}
        
        # Title is required
        resource['title'] = str(row.get('title') or row.get('Title') or row.get('name') or '')
        if not resource['title']:
            continue
        
        # Link
        resource['link'] = str(row.get('link') or row.get('Link') or row.get('url') or '')
        
        # Subject - normalize
        subject = row.get('subject') or row.get('Subject') or row.get('Subject Area') or row.get('area')
        if subject:
            resource['subject'] = str(subject)
        
        # Type - normalize
        resource['type'] = str(row.get('type') or row.get('Type') or 'document')
        
        # External badge - normalize to boolean
        external = row.get('external_badge') or row.get('externalBadge') or row.get('External')
        if isinstance(external, str):
            resource['external_badge'] = external.lower() in ['true', 'yes', '1', 'badge']
        else:
            resource['external_badge'] = bool(external)
        
        resources.append(resource)
    
    return resources


def query_google_sheets(sheet_id: Optional[str] = None, 
                       sheet_name: Optional[str] = None) -> List[Dict]:
    """
    Query Google Sheets using MCP server.
    
    NOTE: This requires the composio-googlesheets MCP server to be connected via OAuth.
    Once connected, uncomment and use the actual MCP client code below.
    
    Args:
        sheet_id: Optional specific Google Sheet ID
        sheet_name: Optional specific sheet/tab name within the spreadsheet
    
    Returns:
        List of dictionaries containing sheet data
    """
    sheets_data = []
    
    # Placeholder for actual MCP integration
    # In a real implementation, this would use the composio-googlesheets client:
    #
    # from composio_goglesheets import GoogleSheets
    # 
    # client = GoogleSheets()
    # 
    # if sheet_id:
    #     result = client.spreadsheets_values_get(
    #         spreadsheetId=sheet_id,
    #         range=sheet_name or 'Sheet1'
    #     )
    # else:
    #     # List all available sheets
    #     spreadsheets = client.spreadsheets_list()
    #     for sheet in spreadsheets:
    #         result = client.spreadsheets_values_get(
    #             spreadsheetId=sheet['id'],
    #             range='Sheet1'
    #         )
    #         sheets_data.extend(extract_rows_from_result(result))
    #
    # return sheets_data
    
    print("WARNING: MCP Google Sheets not connected. OAuth setup required.")
    print("Please connect via: openclaw configure or use the Vercel dashboard")
    
    return sheets_data


def discover_sheets_from_gmail(search_query: str = 'has:attachment filename:spreadsheet') -> List[Dict]:
    """
    Discover Google Sheet URLs from Gmail messages.
    
    Uses the composio-gmail MCP server to find emails containing sheet links.
    
    Args:
        search_query: Gmail search query to find relevant emails
    
    Returns:
        List of dictionaries with sheet URLs and metadata
    """
    sheet_urls = []
    
    # Placeholder for actual Gmail/MCP integration
    # In a real implementation:
    #
    # from composio_gmail import Gmail
    # 
    # client = Gmail()
    # messages = client.users_messages_list(userId='me', q=search_query)
    # 
    # for msg in messages.get('messages', []):
    #     full_msg = client.users_messages_get(userId='me', id=msg['id'])
    #     # Parse email body for spreadsheet URLs
    #     urls = extract_spreadsheet_urls(full_msg)
    #     sheet_urls.extend(urls)
    #
    # return sheet_urls
    
    print("WARNING: Gmail MCP not connected. OAuth setup required.")
    
    return sheet_urls


def main():
    parser = argparse.ArgumentParser(
        description='Extract and sync Google Sheets resources to SQLite or JSON'
    )
    parser.add_argument(
        '--output-format', 
        choices=['sqlite', 'json'],
        default='json',
        help='Output format (default: json)'
    )
    parser.add_argument(
        '--output-file',
        default=None,
        help='Output file path (default: resources.json or resources.db)'
    )
    parser.add_argument(
        '--sheet-id',
        default=None,
        help='Specific Google Sheet ID to sync'
    )
    parser.add_argument(
        '--sheet-name',
        default=None,
        help='Sheet tab name within the spreadsheet'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be synced without writing'
    )
    
    args = parser.parse_args()
    
    output_file = args.output_file
    if args.output_format == 'json' and not output_file:
        output_file = 'resources.json'
    elif args.output_format == 'sqlite' and not output_file:
        output_file = 'resources.db'
    
    # Connect to MCP or use sample data
    raw_data = []
    
    if args.sheet_id:
        raw_data = query_google_sheets(sheet_id=args.sheet_id, sheet_name=args.sheet_name)
    else:
        print("No sheet ID specified. Use --sheet-id to specify a Google Sheet.")
        print("Sample data structure expected:")
        print(json.dumps([{
            'title': 'Sample Resource',
            'link': 'https://example.com/resource',
            'subject': 'Math | Science',
            'type': 'document',
            'external_badge': False
        }], indent=2))
    
    # Extract resources
    resources = extract_resources_from_sheet(raw_data, args.sheet_id or '')
    
    if args.dry_run:
        print(f"\nDRY RUN - Would sync {len(resources)} resources:")
        print(json.dumps(resources[:5], indent=2))  # Show first 5
        if len(resources) > 5:
            print(f"... and {len(resources) - 5} more")
        return
    
    if args.output_format == 'json':
        save_to_json(resources, output_file)
        print(f"Saved {len(resources)} resources to {output_file}")
    else:
        conn = init_sqlite_db(output_file)
        save_to_sqlite(resources, conn, args.sheet_id)
        conn.close()
        print(f"Saved {len(resources)} resources to {output_file}")


if __name__ == '__main__':
    main()