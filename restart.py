#!/usr/bin/env python3
import subprocess
import sys
import os

def restart_app():
    """Restart the voice-to-Q application with session cleanup"""
    try:
        # Kill any existing processes
        subprocess.run(["pkill", "-f", "app.main"], capture_output=True)
        
        # Change to project directory
        os.chdir("/Users/hijaeeun/Dev/poc-workspace/project-javis")
        
        # Activate venv and run
        cmd = "source .venv/bin/activate && python3 -m app.main"
        subprocess.run(cmd, shell=True)
        
    except KeyboardInterrupt:
        print("\n🛑 Application stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    restart_app()
