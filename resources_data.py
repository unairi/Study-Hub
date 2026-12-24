#!/usr/bin/env python3
"""Study Hub Resource Data - Loaded from JSON.

This module provides curated IB Diploma resources loaded from resources_data.json.
Resources are organized by IB subject class and include links, types, and notes
for the Study Hub application.
"""

import json
import os
from pathlib import Path

# Path to the data file
DATA_FILE = Path(__file__).parent / 'resources_data.json'

def load_resources():
    """Load resources from the JSON file.

    Returns a dict keyed by class name, each value a list of resource dicts
    with fields: link, type, notes, rating.
    """
    if not os.path.exists(DATA_FILE):
        return {}
    
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

# Export for compatibility
resources_by_class = load_resources()
total_resources = sum(len(v) for v in resources_by_class.values())
