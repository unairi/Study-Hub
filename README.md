# Study Hub

A comprehensive web application for International Baccalaureate (IB) students to access subject resources, study materials, and practice papers.

![Study Hub Banner](https://images.unsplash.com/photo-1506744038136-46273834b7fb?w=800&h=400&fit=crop)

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

## Installation

### Prerequisites

- Python 3.12 or higher
- pip (Python package manager)

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/study-hub.git
   cd study-hub
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the app**
   Open your browser and visit `http://localhost:5000`

## Project Structure

```
Study-Hub-Project/
├── app.py              # Main Flask application with all IB subject data
├── requirements.txt    # Python dependencies
├── pyproject.toml     # Project configuration
├── vercel.json        # Vercel deployment config
├── .python-version    # Python version specification
├── uv.lock            # uv.lock file for uv package manager
├── .gitignore         # Git ignore patterns
├── static/            # Static assets (CSS, JS, images)
├── templates/         # HTML templates
│   └── base.html      # Base template
├── public/            # Public assets
├── blueprints/        # Flask blueprints for modular routing
├── design_inspiration_analysis.md  # Design documentation
└── README.md          # This file
```

## Usage

### Navigating the Dashboard

Upon launching the app, you'll see a dashboard displaying all available IB subjects. Each subject card shows:
- Subject name and icon
- Group number
- Resource categories available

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

## Configuration

### Adding New Subjects

To add a new subject, edit `app.py` and add a new entry to the `CORE_SUBJECTS` list following the existing structure:

```python
{
    'name': 'Your Subject Name',
    'icon': '🎯',
    'group': 'X',
    'resources': [
        {'title': 'Resource Title', 'url': '#', 'type': 'PDF'},
        # ... more resources
    ]
}
```

### Customizing Resources

Modify the `resources` arrays in each subject to add, remove, or update resources. Each resource entry includes:
- `title`: Display name of the resource
- `url`: Link to the resource (use `#` as placeholder or actual URL)
- `type`: Category of resource (PDF, Archive, Notes, Video, Exam, Guide)

## Deployment

### Vercel

This project is configured for easy deployment on Vercel. The `vercel.json` file contains the necessary configuration.

1. Push to GitHub
2. Connect your repository to Vercel
3. Deploy automatically

### Docker (Optional)

```bash
# Build the Docker image
docker build -t study-hub .

# Run the container
docker run -p 5000:5000 study-hub
```

## Contributing

We welcome contributions! Here's how you can help:

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/AmazingFeature`)
3. **Commit your changes** (`git commit -m 'Add some AmazingFeature'`)
4. **Push to the branch** (`git push origin feature/AmazingFeature`)
5. **Open a Pull Request**

### Guidelines

- Follow the existing code style
- Keep the IB curriculum framework in mind
- Ensure resources are accurate and up-to-date
- Update the README as needed

## License

This project is open source and available under the [MIT License](LICENSE).

## Acknowledgments

- IB Students and Educators for the curriculum framework
- Open source contributors to Flask and related packages
- Design inspiration from various educational platforms

---

*Study Hub - Making IB education accessible to everyone*