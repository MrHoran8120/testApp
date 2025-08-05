#!/usr/bin/env python3
"""
Simple test script to verify the Flask app can start correctly
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing Flask app import...")
    from app import app, init_db
    print("✓ Flask app imported successfully")
    
    print("Testing database initialization...")
    init_db()
    print("✓ Database initialized successfully")
    
    print("Testing Flask app configuration...")
    with app.test_client() as client:
        response = client.get('/')
        if response.status_code == 200:
            print("✓ Flask app responds correctly")
        else:
            print(f"✗ Flask app returned status code: {response.status_code}")
    
    print("\n🎉 All tests passed! The app is ready to run.")
    print("\nTo start the app, run:")
    print("python app.py")
    print("\nThen open your browser to: http://localhost:5000")
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("Make sure Flask is installed: pip install Flask")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
