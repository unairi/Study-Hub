"""Content loaders for Study Hub content pack.

Reads the JSON files in ``content/`` and provides cached helpers used by
views, templates and tests:

- ``subjects()`` — full subject catalogue
- ``subject(slug)`` — one subject dict or None
- ``resources(slug=None, type=None)`` — resources, filterable by subject and/or type
- ``RESOURCE_TYPES`` — ordered list of {slug, label, icon}
- ``practice_for(slug)`` — practice questions for a subject
- ``exam(slug, exam_id)`` — one exam blueprint for a subject

All data is loaded from disk once and cached with :func:`functools.lru_cache`.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

CONTENT_DIR = Path(__file__).parent / "content"

# Ordered resource type taxonomy. The ``icon`` keys match the resource-type
# icon list in docs/DESIGN.md (step 3 design system).
RESOURCE_TYPES: list[dict[str, str]] = [
    {"slug": "guides", "label": "Study guides", "icon": "guide"},
    {"slug": "notes", "label": "Notes", "icon": "notes"},
    {"slug": "past-papers", "label": "Past papers", "icon": "past-paper"},
    {"slug": "practice", "label": "Practice & question banks", "icon": "practice"},
    {"slug": "videos", "label": "Videos", "icon": "video"},
    {"slug": "templates", "label": "Templates & IA guides", "icon": "template"},
    {"slug": "reference", "label": "Reference", "icon": "book"},
]

_TYPE_SLUGS = {t["slug"] for t in RESOURCE_TYPES}


def _load(name: str) -> Any:
    """Load and cache a JSON file from the content directory."""
    with open(CONTENT_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def _subjects_cached() -> list[dict[str, Any]]:
    return _load("subjects.json")["subjects"]


@lru_cache(maxsize=None)
def _resources_cached() -> dict[str, list[dict[str, Any]]]:
    return _load("resources.json")["subjects"]


@lru_cache(maxsize=None)
def _practice_cached() -> dict[str, Any]:
    return _load("practice.json")


def subjects() -> list[dict[str, Any]]:
    """Return the full subject catalogue."""
    return _subjects_cached()


@lru_cache(maxsize=None)
def _groups_cached() -> dict[str, str]:
    """Return the IB group key -> label map from the catalogue."""
    return _load("subjects.json").get("groups", {})


def subject_groups() -> dict[str, str]:
    """Return the IB group key -> label map from the catalogue."""
    return _groups_cached()


def subject(slug: str) -> dict[str, Any] | None:
    """Return a single subject dict by slug, or None if not found."""
    for s in subjects():
        if s["slug"] == slug:
            return s
    return None


def subject_slugs() -> list[str]:
    """Return all subject slugs."""
    return [s["slug"] for s in subjects()]


def resources(slug: str | None = None, type: str | None = None) -> list[dict[str, Any]]:
    """Return resources, optionally filtered by subject slug and/or type slug.

    Resources are returned in the order of ``RESOURCE_TYPES`` so the type
    taxonomy displays consistently (guides, notes, past-papers, ...).
    """
    all_resources = _resources_cached()
    if slug is not None:
        all_resources = {slug: all_resources.get(slug, [])}

    result: list[dict[str, Any]] = []
    for subject_resources in all_resources.values():
        for r in subject_resources:
            if type is not None and r.get("type") != type:
                continue
            result.append(r)

    order = {t["slug"]: i for i, t in enumerate(RESOURCE_TYPES)}
    result.sort(key=lambda r: order.get(r.get("type", ""), len(order)))
    return result


def resource_types() -> list[dict[str, str]]:
    """Return the ordered resource type taxonomy."""
    return RESOURCE_TYPES


@lru_cache(maxsize=None)
def _questions_by_subject_cached() -> dict[str, list[dict[str, Any]]]:
    data = _practice_cached()
    by_subject: dict[str, list[dict[str, Any]]] = {}
    for q in data.get("questions", []):
        by_subject.setdefault(q["subject"], []).append(q)
    for qs in by_subject.values():
        qs.sort(key=lambda q: q["id"])
    return by_subject


@lru_cache(maxsize=None)
def _exams_by_subject_cached() -> dict[str, list[dict[str, Any]]]:
    data = _practice_cached()
    by_subject: dict[str, list[dict[str, Any]]] = {}
    for ex in data.get("exams", []):
        by_subject.setdefault(ex["subject"], []).append(ex)
    return by_subject


def practice_for(slug: str) -> list[dict[str, Any]]:
    """Return practice questions for a subject, sorted by id."""
    return _questions_by_subject_cached().get(slug, [])


def exam(slug: str, exam_id: str) -> dict[str, Any] | None:
    """Return one exam blueprint for a subject by exam id, or None."""
    for ex in _exams_by_subject_cached().get(slug, []):
        if ex["id"] == exam_id:
            return ex
    return None


def exams_for(slug: str) -> list[dict[str, Any]]:
    """Return all exam blueprints for a subject."""
    return _exams_by_subject_cached().get(slug, [])
