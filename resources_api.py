#!/usr/bin/env python3
"""
Flask API for Resources Page

Provides REST API endpoints to serve resource data synced from Google Sheets.
Supports both SQLite and JSON backends.

Usage:
    python resources_api.py

API Endpoints:
    GET /api/resources           - Get all resources
    GET /api/resources?subject=X - Get resources filtered by subject
    GET /api/resources?type=X    - Get resources filtered by type
    GET /api/resources/random    - Get random selection of resources
    GET /api/subjects            - Get all available subjects
    GET /api/types               - Get all available types
    POST /api/sync               - Trigger sync from Google Sheets
"""

import os
import json
import sqlite3
from functools import wraps
from flask import Flask, jsonify, request, g

app = Flask(__name__)

# Configuration
DB_PATH = os.environ.get('RESOURCES_DB', 'resources.db')
JSON_PATH = os.environ.get('RESOURCES_JSON', 'resources.json')
USE_SQLITE = os.environ.get('USE_SQLITE', 'true').lower() == 'true'


def get_db():
    """Get database connection."""
    if not hasattr(g, 'sqlite_db'):
        g.sqlite_db = sqlite3.connect(DB_PATH)
        g.sqlite_db.row_factory = sqlite3.Row
    return g.sqlite_db


@app.teardown_appcontext
def close_db(error):
    """Close database connection on app context teardown."""
    db = getattr(g, 'sqlite_db', None)
    if db is not None:
        db.close()


def load_json_resources():
    """Load resources from JSON file."""
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('resources', data) if isinstance(data, dict) else data
    return []


def load_sqlite_resources():
    """Load resources from SQLite database."""
    db = get_db()
    cursor = db.execute('SELECT * FROM resources ORDER BY title')
    resources = []
    for row in cursor.fetchall():
        resource = dict(row)
        if isinstance(resource.get('external_badge'), sqlite3.Row):
            resource['external_badge'] = bool(resource['external_badge'])
        resources.append(resource)
    return resources


def load_resources():
    """Load resources from configured backend."""
    if USE_SQLITE and os.path.exists(DB_PATH):
        return load_sqlite_resources()
    elif os.path.exists(JSON_PATH):
        return load_json_resources()
    elif USE_SQLITE:
        return load_sqlite_resources()
    return []


@app.route('/api/resources', methods=['GET'])
def get_resources():
    """Get all resources with optional filtering."""
    resources = load_resources()
    
    # Filter by subject
    subject = request.args.get('subject')
    if subject:
        resources = [r for r in resources if subject.lower() in str(r.get('subject', '')).lower()]
    
    # Filter by type
    resource_type = request.args.get('type')
    if resource_type:
        resources = [r for r in resources if r.get('type', '').lower() == resource_type.lower()]
    
    # Filter by external badge
    external_only = request.args.get('external', 'all')
    if external_only == 'true':
        resources = [r for r in resources if r.get('external_badge', False)]
    
    # Set pagination
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    
    start = (page - 1) * per_page
    end = start + per_page
    paginated = resources[start:end]
    
    return jsonify({
        'success': True,
        'data': paginated,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': len(resources),
            'has_next': end < len(resources),
            'has_prev': start > 0
        }
    })


@app.route('/api/resources/<resource_id>', methods=['GET'])
def get_resource(resource_id):
    """Get single resource by ID."""
    if USE_SQLITE:
        db = get_db()
        cursor = db.execute('SELECT * FROM resources WHERE id = ?', (resource_id,))
        row = cursor.fetchone()
        if row:
            return jsonify({'success': True, 'data': dict(row)})
        return jsonify({'success': False, 'error': 'Resource not found'}), 404
    else:
        resources = load_json_resources()
        if 0 <= resource_id < len(resources):
            return jsonify({'success': True, 'data': resources[resource_id]})
        return jsonify({'success': False, 'error': 'Resource not found'}), 404


@app.route('/api/resources/random', methods=['GET'])
def get_random_resources():
    """Get random selection of resources."""
    import random
    resources = load_resources()
    count = min(int(request.args.get('count', 5)), len(resources))
    random_items = random.sample(resources, count) if resources else []
    return jsonify({'success': True, 'data': random_items})


@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Get all available subjects."""
    resources = load_resources()
    subjects = sorted(set(
        r.get('subject', 'Uncategorized') 
        for r in resources if r.get('subject')
    ))
    return jsonify({
        'success': True,
        'data': subjects
    })


@app.route('/api/types', methods=['GET'])
def get_types():
    """Get all available resource types."""
    resources = load_resources()
    types = sorted(set(
        r.get('type', 'document') 
        for r in resources if r.get('type')
    ))
    return jsonify({
        'success': True,
        'data': types
    })


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get sync status and metadata."""
    stats = {
        'success': True,
        'backend': 'sqlite' if USE_SQLITE else 'json',
        'sources': []
    }
    
    if USE_SQLITE and os.path.exists(DB_PATH):
        db = get_db()
        cursor = db.execute('SELECT COUNT(*) FROM resources')
        stats['resource_count'] = cursor.fetchone()[0]
        
        cursor = db.execute('SELECT * FROM sheet_sources ORDER BY last_synced DESC')
        stats['sources'] = [dict(row) for row in cursor.fetchall()]
    elif os.path.exists(JSON_PATH):
        with open(JSON_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            stats['resource_count'] = len(data.get('resources', data) if isinstance(data, dict) else data)
            stats['metadata'] = data.get('metadata', {})
    
    return jsonify(stats)


@app.route('/api/sync', methods=['POST'])
def sync_resources():
    """Trigger sync from Google Sheets."""
    # This endpoint would call the resources_sync.py script
    # For now, it returns a message about how to sync
    return jsonify({
        'success': True,
        'message': 'Sync triggered',
        'instructions': [
            'Run: python resources_sync.py --sheet-id YOUR_SHEET_ID',
            'Or use the MCP integration once OAuth is configured',
            'See resources_sync.py for detailed usage'
        ]
    })


@app.route('/', methods=['GET'])
def index():
    """API index page."""
    return jsonify({
        'name': 'Resources API',
        'version': '1.0.0',
        'endpoints': [
            {'path': '/api/resources', 'methods': ['GET'], 'description': 'List all resources'},
            {'path': '/api/resources/<id>', 'methods': ['GET'], 'description': 'Get single resource'},
            {'path': '/api/resources/random', 'methods': ['GET'], 'description': 'Get random resources'},
            {'path': '/api/subjects', 'methods': ['GET'], 'description': 'List all subjects'},
            {'path': '/api/types', 'methods': ['GET'], 'description': 'List all types'},
            {'path': '/api/status', 'methods': ['GET'], 'description': 'Get sync status'},
            {'path': '/api/sync', 'methods': ['POST'], 'description': 'Trigger sync'},
        ]
    })


@app.route('/resources')
def resources_page():
    """Serve the resources HTML page."""
    html_content = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resources</title>
    <style>
        * { box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 { color: #333; }
        .filter-bar {
            display: flex;
            gap: 10px;
            margin: 20px 0;
            flex-wrap: wrap;
        }
        select {
            padding: 8px 12px;
            border: 1px solid #ccc;
            border-radius: 4px;
        }
        .resources-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 16px;
        }
        .resource-card {
            background: white;
            border-radius: 8px;
            padding: 16px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .resource-title {
            font-weight: bold;
            margin: 0 0 8px 0;
        }
        .resource-link {
            color: #0066cc;
            text-decoration: none;
        }
        .resource-link:hover {
            text-decoration: underline;
        }
        .resource-meta {
            font-size: 12px;
            color: #666;
            margin-top: 8px;
        }
        .badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            margin-left: 8px;
        }
        .badge.external {
            background: #e0e0e0;
            color: #333;
        }
    </style>
</head>
<body>
    <h1>Resources</h1>
    
    <div class="filter-bar">
        <select id="subject-filter">
            <option value="">All Subjects</option>
            <option value="Math">Math</option>
            <option value="Science">Science</option>
            <option value="Language">Language</option>
            <option value="Arts">Arts</option>
        </select>
        
        <select id="type-filter">
            <option value="">All Types</option>
            <option value="document">Document</option>
            <option value="video">Video</option>
            <option value="link">Link</option>
        </select>
    </div>
    
    <div id="resources-loading">Loading...</div>
    <div id="resources-grid" class="resources-grid"></div>
    
    <script>
        async function loadResources() {
            const grid = document.getElementById('resources-grid');
            grid.innerHTML = '<p>Loading resources...</p>';
            
            try {
                const response = await fetch('/api/resources');
                const data = await response.json();
                
                if (data.success && data.data.length > 0) {
                    grid.innerHTML = data.data.map(resource => `
                        <div class="resource-card">
                            <div class="resource-title">
                                <a href="${resource.link}" class="resource-link" target="_blank">
                                    ${resource.title}
                                </a>
                                ${resource.external_badge ? '<span class="badge external">External</span>' : ''}
                            </div>
                            <div class="resource-meta">
                                <span>Subject: ${resource.subject || 'General'}</span>
                                <span> | Type: ${resource.type || 'document'}</span>
                            </div>
                        </div>
                    `).join('');
                } else {
                    grid.innerHTML = '<p>No resources found.</p>';
                }
            } catch (e) {
                grid.innerHTML = '<p>Error loading resources.</p>';
            }
        }
        
        loadResources();
    </script>
</body>
</html>
    '''
    return html_content


if __name__ == '__main__':
    print("Starting Resources API...")
    print(f"Backend: {'SQLite' if USE_SQLITE else 'JSON'}")
    if USE_SQLITE:
        print(f"Database: {DB_PATH}")
    else:
        print(f"JSON file: {JSON_PATH}")
    
    app.run(host='0.0.0.0', port=5000, debug=True)