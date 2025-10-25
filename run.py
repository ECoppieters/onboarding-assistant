#!/usr/bin/env python3
"""
Run script for Onboarding Assistant
"""

import os
import sys
from pathlib import Path

def main():
    """Run the Onboarding Assistant application."""
    # Add the current directory to Python path
    sys.path.insert(0, str(Path(__file__).parent))
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: Virtual environment not detected.")
        print("   It's recommended to activate your virtual environment first:")
        if os.name == 'nt':
            print("   venv\\Scripts\\activate")
        else:
            print("   source venv/bin/activate")
        print()
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("⚠️  Warning: .env file not found.")
        print("   Creating a basic .env file...")
        with open('.env', 'w') as f:
            f.write("SECRET_KEY=dev-secret-key-change-in-production\n")
            f.write("DATABASE_URL=sqlite:///onboarding.db\n")
            f.write("FLASK_ENV=development\n")
            f.write("FLASK_DEBUG=True\n")
        print("✅ Basic .env file created")
        print()
    
    # Import and run the app
    try:
        from app import app, db
        
        # Initialize database if needed
        with app.app_context():
            db.create_all()
        
        print("🚀 Starting Onboarding Assistant...")
        print("📱 Open your browser and go to: http://localhost:5000")
        print("🛑 Press Ctrl+C to stop the server")
        print()
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except ImportError as e:
        print(f"❌ Error importing app: {e}")
        print("   Make sure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
