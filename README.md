# Study Hub

A comprehensive web application for International Baccalaureate (IB) students to access subject resources, study materials, and practice papers.



## Overview

**Study Hub** is a Flask-based web application designed to centralize IB subject resources in one convenient location. The application organizes resources by subject, level, and type, making it easy for students to find formula booklets, past papers, revision guides, and other study materials.

Currently supports over 20 IB subjects across:
- **Group 1**: Language and Literature (English A: Literature, English A: Language and Literature, Spanish B, French B)
- **Group 2**: Language Acquisition
- **Group 3**: Individuals and Societies (History HL/SL)
- **Group 4**: Sciences (Physics, Chemistry, Biology)
- **Group 5**: Mathematics (Analysis and Approaches, Applications and Interpretation)

## Features

- 📚 **Comprehensive resource catalog** organized by subject, group, and level
- 📄 **Formula booklets** for Mathematics and Sciences
- 📝 **Past papers** (2020-2025) for all subjects
- 📖 **Revision guides** and study notes
- 🎥 **Video tutorials** and problem-solving resources
- 📐 **Internal Assessment guides** and templates
- 🔍 **Search-friendly** organization by group number


5. **Access the app**
   https://unai-study-hub.vercel.app/



### Accessing Resources

Click on any subject to view its detailed resource list. Resources are organized by type:
- **PDF** - Downloadable documents and booklets
- **Archive** - Past papers and question banks
- **Notes** - Study guides and revision notes
- **Video** - Tutorial lectures and problem-solving sessions
- **Exam** - Mock exams and practice tests
- **Guide** - IA guides and methodological resources

### Searching

Use the search functionality to find specific resources across all subjects, or filter by:
- Group number (1-5)
- Subject name
- Resource type



### Customizing Resources

Modify the `resources` arrays in each subject to add, remove, or update resources. Each resource entry includes:
- `title`: Display name of the resource
- `url`: Link to the resource (use `#` as placeholder or actual URL)
- `type`: Category of resource (PDF, Archive, Notes, Video, Exam, Guide)



