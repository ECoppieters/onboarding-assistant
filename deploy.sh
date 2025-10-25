#!/bin/bash
echo "🚀 Deployment Script for Onboarding Assistant"
echo "=============================================="

# Check Python version
python_version=$(python3 --version 2>&1)
echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
python -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('✅ Database initialized')
"

# Run tests
echo "Running tests..."
python -m pytest tests/ -v

echo "✅ Deployment complete!"
echo "Run 'source venv/bin/activate && python app.py' to start the application"
