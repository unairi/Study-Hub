#!/usr/bin/env python3
"""
Fetch and normalize resources from the published CSV file.
Produces a JSON file (resources_data.json) that resources_data.py can import.
"""

import csv
import json
from pathlib import Path


def read_csv_file(csv_path):
    """Read CSV file and return list of normalized rows."""
    resources = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row_num, row in enumerate(reader, start=2):  # Start at 2 to skip header
            # Skip empty rows (all columns empty)
            if not row.get('Link', '').strip() and not row.get('Class', '').strip():
                continue

            # Extract and clean data
            link = row.get('Link', '').strip()
            class_name = row.get('Class', '').strip()
            resource_type = row.get('Type', '').strip()
            notes = row.get('Notes', '').strip()
            rating = row.get('Rating', '').strip()

            # Skip if we don't have at least a link and class
            if not link or not class_name:
                continue

            # Normalize resource dict (acceptance criteria: link, type, notes, rating)
            # No 'class' field here -- class name is the dict key in the JSON
            resource = {
                'link': link,
                'type': resource_type,
                'notes': notes,
                'rating': rating,
            }

            resources.append({'class': class_name, 'resource': resource})

    return resources


def build_resources_by_class(resources):
    """Build a dict mapping class_name -> list of resources."""
    by_class = {}

    for entry in resources:
        class_name = entry['class']
        resource = entry['resource']
        if class_name not in by_class:
            by_class[class_name] = []
        by_class[class_name].append(resource)

    return by_class


def main():
    # CSV file path (user provided local file)
    csv_path = '/Users/unai/Downloads/Unai IB Bible - Resources (1).csv'

    # Output JSON file path
    json_path = Path(__file__).parent / 'resources_data.json'

    print(f"Reading CSV from: {csv_path}")

    # Read and normalize CSV
    resources = read_csv_file(csv_path)

    # Build resources_by_class
    resources_by_class = build_resources_by_class(resources)

    # Statistics
    total_rows = len(resources)
    unique_classes = len(resources_by_class)

    print(f"Fetched {total_rows} rows, {unique_classes} unique classes")

    # Write to JSON -- top-level dict keyed by class name
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(resources_by_class, f, indent=2, ensure_ascii=False)

    print(f"Exported to: {json_path}")
    print("\nResources by class:")
    for class_name, class_resources in resources_by_class.items():
        print(f"  {class_name}: {len(class_resources)} resources")


if __name__ == '__main__':
    main()
