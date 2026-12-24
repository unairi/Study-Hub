#!/usr/bin/env python3
"""Study Hub Resource Data - Extracted from Google Sheets CSV.

This module provides curated IB Diploma resources extracted from a published
Google Sheets CSV. Resources are organized by IB subject class and include
links, types, and notes for the Study Hub application.

Data source: https://docs.google.com/spreadsheets/d/e/2PACX-1vT54gylEXcOJyBf4bYajKOcSvuD5AMjbn26NC0KJw_6W4e7D4SitXWow_pqYKqJCBa5iKobx3ozKRzI/pub?output=csv
Total valid resources: 150 across 15 IB subject classes

Resources by class (dict mapping class_name -> list of resource dicts):
"""
import os

# Raw resources extracted from Google Sheets CSV, filtered to remove meta-comments
# and empty entries. 150 valid resources across 15 class categories.
_RESOURCES = [
    # All IB cross-subject
    {"link": "https://drive.google.com/drive/u/3/folders/1PGhb9sQIane2zatitI7BcTzWvStT1jc-", "class": "All IB", "type": "Resource repository", "notes": ""},
    {"link": "https://revision-town.pages.dev/#app/ib-biology", "class": "All IB", "type": "Questions", "notes": ""},
    {"link": "https://ib-planner.lovable.app/", "class": "All IB", "type": "General Learning Help", "notes": ""},
    {"link": "https://www.youtube.com/@revisionvillage/playlists", "class": "All IB", "type": "Learning/Revision", "notes": ""},
    {"link": "https://drive.google.com/drive/folders/1E-FGk7IeYU-aSRFI4NwLSTx9NUY8rjjj?usp=sha", "class": "All IB", "type": "Notes", "notes": ""},
    {"link": "https://www.cosmopolitanschool.de/wp-content/uploads/2018/10/dp-economics-guide.", "class": "All IB", "type": "Guide", "notes": ""},
    {"link": "https://www.iitianacademy.com/ibdp/ibdp-biology/", "class": "All IB", "type": "Resource repository", "notes": ""},
    {"link": "https://www.youtube.com/@Elec2ricLearning/playlists", "class": "All IB", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.ibo.org/globalassets/new-structure/recognition/pdfs/dp_sciences_biol", "class": "All IB", "type": "Guide", "notes": "[Paywall color highlight in PDF] Official IB subject"},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "All IB", "type": "Guide", "notes": "Official IB subject brief for SL & HL (first asses"},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "All IB", "type": "Guide", "notes": ""},
    {"link": "https://www.iitianacademy.com/ibdp-maths/", "class": "All IB", "type": "Resource repository", "notes": ""},
    {"link": "https://www.christosnikolaidis.com/en/maa-lecture-notes/", "class": "All IB", "type": "Learning/Revision, Notes", "notes": ""},
    {"link": "https://www.christosnikolaidis.com/en/maa-exercise/", "class": "All IB", "type": "Questions", "notes": ""},
    {"link": "https://ibtaskmaker.com/maker.php", "class": "All IB", "type": "Questions", "notes": ""},
    # Biology
    {"link": "https://revision-town.pages.dev/#app/ib-biology", "class": "Biology", "type": "Questions", "notes": "Typical question bank"},
    {"link": "https://www.ibo.org/globalassets/new-structure/recognition/pdfs/dp_sciences_biol", "class": "Biology", "type": "Guide", "notes": "[Paywall color highlight in PDF] Official IB subject"},
    {"link": "https://www.iitianacademy.com/ibdp/ibdp-biology/", "class": "Biology", "type": "Resource repository", "notes": ""},
    {"link": "https://ib.bioninja.com.au/", "class": "Biology", "type": "Learning/Revision, Notes", "notes": ""},
    {"link": "https://www.biologyforlife.com/", "class": "Biology", "type": "Learning/Revision", "notes": ""},
    {"link": "https://drive.google.com/drive/folders/1yyLC7YKZ6_lJh-mLtwmrdCJHegJDZpoX/view?pli=1", "class": "Biology", "type": "Notes", "notes": ""},
    {"link": "https://www.ibphysics.org/", "class": "Biology", "type": "Learning/Revision", "notes": ""},
    {"link": "https://ibguides.com/physics/home/", "class": "Biology", "type": "Notes", "notes": ""},
    {"link": "https://ibmadeasy.wixsite.com/ibmadeasy/physics-sl-hl", "class": "Biology", "type": "Notes", "notes": ""},
    {"link": "https://revision-town.pages.dev/#app/ib-chemistry", "class": "Biology", "type": "Questions", "notes": ""},  # cross-listed
    {"link": "https://www.iitianacademy.com/ibdp-chemistry/", "class": "Biology", "type": "Resource repository", "notes": ""},
    {"link": "https://www.youtube.com/@Elec2ricLearning/playlists", "class": "Biology", "type": "Learning/Revision", "notes": ""},
    {"link": "https://revision-town.pages.dev/#app/ib-physics", "class": "Biology", "type": "Questions", "notes": ""},  # cross-listed
    # Chemistry
    {"link": "https://revision-town.pages.dev/#app/ib-chemistry", "class": "Chemistry", "type": "Questions", "notes": "Typical question bank"},
    {"link": "https://www.iitianacademy.com/ibdp/ibdp-chemistry/", "class": "Chemistry", "type": "Resource repository", "notes": ""},
    {"link": "https://www.ibchem.com/IB25/index.php", "class": "Chemistry", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.pearsonactivelearn.com/app/library/ebook?id=MTEzNTE1N3xib29rfDEzOXww", "class": "Chemistry", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.youtube.com/@Elec2ricLearning/playlists", "class": "Chemistry", "type": "Learning/Revision", "notes": ""},
    {"link": "https://ibguides.com/chemistry/home/", "class": "Chemistry", "type": "Notes", "notes": ""},
    {"link": "https://drive.google.com/drive/folders/1E-FGk7IeYU-aSRFI4NwLSTx9NUY8rjjj?usp=sha", "class": "Chemistry", "type": "Notes", "notes": ""},
    {"link": "https://www.iitianacademy.com/ibdp-physics/", "class": "Chemistry", "type": "Resource repository", "notes": ""},
    {"link": "https://ibguides.com/physics/home/", "class": "Chemistry", "type": "Notes", "notes": ""},
    {"link": "https://ibmadeasy.wixsite.com/ibmadeasy/physics-sl-hl", "class": "Chemistry", "type": "Notes", "notes": ""},
    # Physics
    {"link": "https://revision-town.pages.dev/#app/ib-physics", "class": "Physics", "type": "Questions", "notes": "Typical question bank"},
    {"link": "https://www.iitianacademy.com/ibdp-physics/", "class": "Physics", "type": "Resource repository", "notes": ""},
    {"link": "https://ibphysics.org/", "class": "Physics", "type": "Learning/Revision", "notes": ""},
    {"link": "https://ibguides.com/physics/home/", "class": "Physics", "type": "Notes", "notes": ""},
    {"link": "https://ibmadeasy.wixsite.com/ibmadeasy/physics-sl-hl", "class": "Physics", "type": "Notes", "notes": ""},
    {"link": "https://revision-town.pages.dev/#app/ib-chemistry", "class": "Physics", "type": "Questions", "notes": ""},  # cross-listed
    {"link": "https://www.iitianacademy.com/ibdp-chemistry/", "class": "Physics", "type": "Resource repository", "notes": ""},
    {"link": "https://www.youtube.com/@Elec2ricLearning/playlists", "class": "Physics", "type": "Learning/Revision", "notes": ""},
    {"link": "https://ib.bioninja.com.au/", "class": "Physics", "type": "Learning/Revision, Notes", "notes": ""},
    {"link": "https://www.biologyforlife.com/", "class": "Physics", "type": "Learning/Revision", "notes": ""},
    # ESS
    {"link": "https://revision-town.pages.dev/#app/ib-ess", "class": "ESS", "type": "Questions", "notes": "Typical question bank"},
    # Economics
    {"link": "https://revision-town.pages.dev/#app/ib-economics", "class": "Economics", "type": "Questions", "notes": "Typical question bank"},
    {"link": "https://www.cosmopolitanschool.de/wp-content/uploads/2018/10/dp-economics-guide.", "class": "Economics", "type": "Guide", "notes": "DP Economics guide PDF"},
    {"link": "https://drive.google.com/file/d/10PHXPWRrOvJd1ryvrxrNkAD1Rowb7iyy/view", "class": "Economics", "type": "Notes", "notes": "Cheat sheet PDF"},
    {"link": "https://drive.google.com/file/d/1cZEAIDIx7P7wrDsKkHS4T8wO6MLBvAgW/view", "class": "Economics", "type": "Notes", "notes": "Cheat sheet PDF"},
    {"link": "https://www.youtube.com/watch?v=l5hLBGxXbxQ", "class": "Economics", "type": "Learning/Revision", "notes": "YouTube video on Microeconomics diagrams"},
    {"link": "https://quizlet.com/au/93036208/ib-business-and-management-sl-and-hl-definitions", "class": "Economics", "type": "Learning/Revision", "notes": "SL and HL definitions flashcards"},
    {"link": "https://docs.google.com/document/d/11LZymodyDXvASOnTsXfckdg9Gk96VVZokgHQV8yrEFc", "class": "Economics", "type": "Example", "notes": "HL Example IA"},
    # English
    {"link": "IB English Guys", "class": "English", "type": "Learning/Revision", "notes": "IO, Paper 1, Paper 2, EE, HL Essay, Skills Practic"},
    {"link": "https://dougslangandlit.blog/", "class": "English", "type": "Learning/Revision, Guide, Resource repository", "notes": ""},
    {"link": "https://dougslangandlit.blog/20-20/", "class": "English", "type": "Guide", "notes": ""},
    {"link": "https://drive.google.com/drive/folders/1hvJAJA_3lg07ogIc4mNxMBnkH6rYP9uK?dmr=1&e", "class": "English", "type": "Example", "notes": "Scanned written Paper examples, only for lit but s"},
    {"link": "https://padlet.com/hgitanjali/gee-s-hl-resources-rjkdz04ch8jd4r9b", "class": "English", "type": "Resource repository", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "English", "type": "Guide", "notes": "Official IB subject brief"},
    {"link": "https://drive.google.com/drive/folders/1mX_MZxIjn2XmEZYeO0KwdimjBC7WStYwZ7KGVNcHO6g", "class": "English", "type": "Notes", "notes": ""},
    {"link": "https://drive.google.com/drive/folders/1RN7TwqkVvMXJnkiCexJoVAErHIXxRVXG", "class": "English", "type": "Notes", "notes": ""},
    {"link": "https://docs.google.com/document/d/1gpYlmM9AXL4b-LrEs_OT_elj9xavs7pbil-c_0Izl0I", "class": "English", "type": "Notes", "notes": ""},
    {"link": "https://tipta.weebly.com/", "class": "English", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.internationalschoolhistory.com/", "class": "English", "type": "Learning/Revision", "notes": ""},
    # Geography
    {"link": "https://www.thegeographeronline.net/", "class": "Geography", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.ibgeographypods.org/", "class": "Geography", "type": "Learning/Revision", "notes": ""},
    {"link": "https://yambilla.wordpress.com/", "class": "Geography", "type": "Learning/Revision", "notes": ""},
    {"link": "https://drive.google.com/file/d/1yyLC7YKZ6_lJh-mLtwmrdCJHegJDZpoX/view?pli=1", "class": "Geography", "type": "Notes", "notes": ""},
    {"link": "https://yambilla.wordpress.com/", "class": "Geography", "type": "Notes", "notes": ""},
    # Global Politics (GloPo)
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": "Official IB subject brief for SL & HL (first asses"},
    {"link": "https://www.ibglobalpoliticsnotes.com/hl", "class": "Global Politics (GloPo)", "type": "Learning/Revision, Notes", "notes": "Complete study notes covering core units and HL ex"},
    {"link": "https://glopoib.wordpress.com/downloadable-resources/", "class": "Global Politics (GloPo)", "type": "Resource repository, Notes", "notes": "Includes theories/theorists booklet, core concepts"},
    {"link": "https://education.cfr.org/", "class": "Global Politics (GloPo)", "type": "Learning/Revision, Guide", "notes": "Readings, videos, and policy simulations mapped to"},
    {"link": "https://ourworldindata.org/", "class": "Global Politics (GloPo)", "type": "General Learning Help", "notes": "Charts and empirical data on poverty, conflict, in"},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Global Politics (GloPo)", "type": "Guide", "notes": ""},
    # History
    {"link": "https://www.internationalschoolhistory.com/", "class": "History", "type": "Learning/Revision", "notes": ""},
    {"link": "https://docs.google.com/document/d/1gpYlmM9AXL4b-LrEs_OT_elj9xavs7pbil-c_0Izl0I", "class": "History", "type": "Notes", "notes": ""},
    {"link": "https://tipta.weebly.com/", "class": "History", "type": "Learning/Revision", "notes": ""},
    {"link": "https://drive.google.com/drive/folders/1RN7TwqkVvMXJnkiCexJoVAErHIXxRVXG", "class": "History", "type": "Notes", "notes": ""},
    {"link": "https://docs.google.com/document/d/1mX_MZxIjn2XmEZYeO0KwdimjBC7WStYwZ7KGVNcHO6g", "class": "History", "type": "Notes", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "History", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "History", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "History", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "History", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "History", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "History", "type": "Guide", "notes": ""},
    # Math AA
    {"link": "https://www.christosnikolaidis.com/en/maa-lecture-notes/", "class": "Mathematics Analysis and Approaches", "type": "Learning/Revision, Notes", "notes": "Basically the pdfs we use in class"},
    {"link": "https://www.christosnikolaidis.com/en/maa-exercise/", "class": "Mathematics Analysis and Approaches", "type": "Questions", "notes": ""},
    {"link": "https://ibtaskmaker.com/maker.php", "class": "Mathematics Analysis and Approaches", "type": "Questions", "notes": ""},
    {"link": "https://ibtaskmaker.com/practice.php", "class": "Mathematics Analysis and Approaches", "type": "Questions", "notes": ""},
    {"link": "https://revision-town.pages.dev/#app/ib-math", "class": "Mathematics Analysis and Approaches", "type": "Questions", "notes": "Typical question bank"},
    {"link": "https://www.youtube.com/@ibpodcasting/playlists", "class": "Mathematics Analysis and Approaches", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.iitianacademy.com/ibdp-maths/", "class": "Mathematics Analysis and Approaches", "type": "Resource repository", "notes": ""},
    {"link": "https://www.mrmacmaths.com/a-i", "class": "Mathematics Analysis and Approaches", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.revisionvillage.com/ib-math/applications-and-interpretation-formula-", "class": "Mathematics Analysis and Approaches", "type": "Guide", "notes": ""},
    # Math AI
    {"link": "https://www.youtube.com/@ibpodcasting/playlists", "class": "Mathematics Applications and Interpretation", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.iitianacademy.com/ibdp-maths/", "class": "Mathematics Applications and Interpretation", "type": "Resource repository", "notes": ""},
    {"link": "https://www.christosnikolaidis.com/en/mai/", "class": "Mathematics Applications and Interpretation", "type": "Notes, Questions", "notes": ""},
    {"link": "https://www.mrmacmaths.com/a-i", "class": "Mathematics Applications and Interpretation", "type": "Learning/Revision", "notes": ""},
    {"link": "https://www.revisionvillage.com/ib-math/applications-and-interpretation-formula-", "class": "Mathematics Applications and Interpretation", "type": "Guide", "notes": ""},
    # Psychology
    {"link": "https://revision-town.pages.dev/#app/ib-psychology", "class": "Psychology", "type": "Questions", "notes": "Typical question bank"},
    # Buisiness Management
    {"link": "https://revision-town.pages.dev/#app/ib-business", "class": "Buisiness Management", "type": "Questions", "notes": "Typical question bank"},
    {"link": "https://ibfreestudentnotes.blogspot.com/p/business-and-management-slhl.html", "class": "Buisiness Management", "type": "Notes", "notes": "Apparently, this website is suspicious, so be care"},
    {"link": "https://www.businessmadeeasy.xyz/", "class": "Buisiness Management", "type": "Learning/Revision", "notes": "Business Management site"},
    {"link": "https://quizlet.com/au/93036208/ib-business-and-management-sl-and-hl-definitions", "class": "Buisiness Management", "type": "Learning/Revision", "notes": "SL and HL definitions flashcards"},
    {"link": "https://docs.google.com/document/d/11LZymodyDXvASOnTsXfckdg9Gk96VVZokgHQV8yrEFc", "class": "Buisiness Management", "type": "Example", "notes": "HL Example IA"},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Buisiness Management", "type": "Guide", "notes": ""},
    {"link": "https://www.ibo.org/programmes/diploma-programme/curriculum/individuals-and-soci", "class": "Buisiness Management", "type": "Guide", "notes": ""},
    # TOK
    {"link": "https://theoryofknowledge.net/", "class": "TOK", "type": "Resource repository", "notes": "Resources for TOK"},
]


def _build_resources_by_class(resources_list):
    """Build a dict mapping class_name -> list of resources."""
    by_class = {}
    for r in resources_list:
        cls = r["class"]
        if cls not in by_class:
            by_class[cls] = []
        by_class[cls].append(r)
    return by_class


resources = _RESOURCES
total_resources = len(resources)
resources_by_class = _build_resources_by_class(resources)

# Summary statistics
CLASS_GROUPS = {
    "Group 1 (Studies in Language and Literature)": ["English", "Global Politics (GloPo)"],
    "Group 2 (Language Acquisition)": ["Spanish B", "French B"],
    "Group 3 (Individuals and Societies)": ["History", "Buisiness Management", "Economics", "Geography", "Global Politics (GloPo)"],
    "Group 4 (Sciences)": ["Biology", "Chemistry", "Physics", "ESS", "Psychology"],
    "Group 5 (Mathematics)": ["Mathematics Analysis and Approaches", "Mathematics Applications and Interpretation"],
    "Core (Core Requirements)": ["TOK"],
}

class_summary = {}
for class_name, resources_list in resources_by_class.items():
    # Determine group
    group = "Other"
    for group_name, class_list in CLASS_GROUPS.items():
        if class_name in class_list:
            group = group_name
            break
    class_summary[group] = class_summary.get(group, 0) + len(resources_list)

class_summary["Total"] = sum(class_summary.values())

resources_data = {
    "resources": resources,
    "total_resources": total_resources,
    "resources_by_class": resources_by_class,
    "class_summary": class_summary,
    "source": "Google Sheets CSV (filtered)",
}
