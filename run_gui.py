"""
YouTube Playlist Fetcher - GUI Launcher
Simple launcher script for the GUI version
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from playlist_fetcher_gui import main
    main()
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Please make sure all dependencies are installed:")
    print("pip install google-api-python-client")
    input("Press Enter to exit...")
except Exception as e:
    print(f"An error occurred: {e}")
    input("Press Enter to exit...")
