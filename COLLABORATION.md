# 🤝 Collaboration Guide

## Project Overview
This is a modular screen recording application with UI element capture capabilities.

## 🏗️ Architecture
- **Frontend**: Flask web application with Bootstrap UI
- **Backend**: Modular recording service with platform-specific APIs
- **Database**: SQLite with user authentication
- **Platform Support**: macOS (primary), Windows, Linux (extensible)

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Git
- Platform-specific dependencies (see requirements.txt)

### Setup
1. Clone the repository
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run the application: `python app.py`

### Platform-Specific Setup

#### macOS
- Install Xcode Command Line Tools: `xcode-select --install`
- Install pyobjc frameworks: `pip install pyobjc-framework-Quartz`
- Grant Accessibility permissions in System Preferences

#### Windows
- Install pywin32: `pip install pywin32`
- Run as Administrator for accessibility permissions

#### Linux
- Install pyatspi: `pip install pyatspi`
- Grant accessibility permissions

## 🔧 Development Workflow

### Branch Strategy
- `main`: Production-ready code
- `develop`: Integration branch
- `feature/*`: Feature branches
- `hotfix/*`: Critical fixes

### Testing
- Run tests: `python -m pytest tests/`
- Test specific platform: `python demo_recording.py`
- Web interface: `http://localhost:5000`

## 📁 Project Structure
```
onboarding-assistant/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── src/
│   ├── services/         # Recording services
│   ├── routes/          # Flask routes
│   └── config/          # Configuration
├── templates/           # HTML templates
├── static/              # CSS/JS assets
└── tests/               # Test files
```

## 🐛 Known Issues
- macOS: Company MDM policies may block accessibility permissions
- Windows: Requires Administrator privileges
- Linux: May need additional accessibility packages

## 🤝 Collaboration Tips
1. Always test on your target platform
2. Document platform-specific issues
3. Use feature branches for new functionality
4. Test both mock and real services
5. Update documentation for new features

## 📞 Support
- Check platform-specific README files
- Review test files for examples
- Use mock services for development without permissions
