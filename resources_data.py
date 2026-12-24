#!/usr/bin/env python3
"""Study Hub Resource Data - Extracted from Google Sheets CSV.

This module provides curated IB Diploma resources extracted from a published
Google Sheets CSV. Resources are organized by IB subject class and include
links, types, and notes for the Study Hub application.

Data source: https://docs.google.com/spreadsheets/d/e/2PACX-1vT54gylEXcOJyBf4bYajKOcSvuD5AMjbn26NC0KJw_6W4e7D4SitXWow_pqYKqJCBa5iKobx3ozKRzI/pub?output=csv
Total valid resources: 150 across 15 IB subject classes

Classes:
- All IB: Cross-subject resources
- Biology, Chemistry, Physics, ESS, Psychology (Group 4 Sciences)
- Mathematics Analysis and Approaches (AA) HL/SL
- Mathematics Applications and Interpretation (AI) HL/SL
- English A: Literature, English A: Language and Literature (Group 1)
- Spanish B, French B (Group 2)
- History HL/SL, History Route 20th Century (Group 3)
- Global Politics (GloPo)
- Buisiness Management, Economics (Group 3/4 social sciences)
- Geography
- TOK (Theory of Knowledge)
- Extended Essay & Core Components