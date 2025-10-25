# Onboarding Assistant

A comprehensive onboarding assistant application designed to help new employees get up to speed quickly and efficiently.

## 🚀 Features

- **User Authentication**: Secure login and registration system
- **Task Management**: Create, track, and complete onboarding tasks
- **Progress Monitoring**: Visual dashboard with completion statistics
- **Responsive Design**: Modern, mobile-friendly interface
- **Task Categories**: Organize tasks by type (Paperwork, Training, IT Setup, etc.)
- **Priority Levels**: Set task priorities (Low, Medium, High)
- **Real-time Updates**: Dynamic progress tracking

## 🛠️ Quick Start

### Option 1: Automated Setup (Recommended)
```bash
# Run the setup script
python3 setup.py

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate    # On Windows

# Run the application
python run.py
```

### Option 2: Manual Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate    # On Windows

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

### Access the Application
Open your browser and navigate to: **http://localhost:5000**

## 📁 Project Structure

```
onboarding-assistant/
├── app.py                 # Main Flask application
├── run.py                 # Application runner script
├── setup.py               # Automated setup script
├── requirements.txt       # Python dependencies
├── env.example            # Environment variables template
├── .gitignore            # Git ignore file
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Home page
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── dashboard.html    # User dashboard
│   └── tasks.html        # Task management page
├── static/               # Static assets
│   ├── css/
│   │   └── style.css     # Custom styles
│   └── js/
│       └── main.js       # JavaScript functionality
├── src/                  # Source code directory
│   ├── models/           # Data models
│   ├── services/         # Business logic
│   └── utils/            # Utility functions
└── tests/                # Test files
    └── test_app.py       # Application tests
```

## 🎯 Usage

1. **Register**: Create a new account or login with existing credentials
2. **Dashboard**: View your onboarding progress and statistics
3. **Create Tasks**: Add new onboarding tasks with categories and priorities
4. **Track Progress**: Mark tasks as complete and monitor your progress
5. **Organize**: Use categories to organize different types of onboarding activities

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
# or
python tests/test_app.py
```

## 🔧 Configuration

Copy `env.example` to `.env` and customize the settings:
```bash
cp env.example .env
```

Key environment variables:
- `SECRET_KEY`: Flask secret key (change in production!)
- `DATABASE_URL`: Database connection string
- `FLASK_ENV`: Environment (development/production)
- `FLASK_DEBUG`: Debug mode (True/False)

## 🚀 Deployment

For production deployment:

1. Set `FLASK_ENV=production` and `FLASK_DEBUG=False`
2. Use a strong, unique `SECRET_KEY`
3. Configure a production database (PostgreSQL, MySQL, etc.)
4. Set up a WSGI server (Gunicorn, uWSGI)
5. Use a reverse proxy (Nginx, Apache)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues or have questions:
1. Check the documentation
2. Run the test suite to identify problems
3. Create an issue with detailed information about the problem

---

**Happy Onboarding! 🎉**
