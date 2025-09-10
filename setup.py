#!/usr/bin/env python3
import subprocess
import sys
import os

def install_dependencies():
    venv_path = "venv"
    
    if not os.path.exists(venv_path):
        print("Creating virtual environment...")
        try:
            subprocess.check_call([sys.executable, "-m", "venv", venv_path])
            print("✓ Virtual environment created")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to create virtual environment: {e}")
            return False
    
    if sys.platform.startswith('win'):
        pip_path = os.path.join(venv_path, "Scripts", "pip")
        python_path = os.path.join(venv_path, "Scripts", "python")
    else:
        pip_path = os.path.join(venv_path, "bin", "pip")
        python_path = os.path.join(venv_path, "bin", "python")
    
    try:
        subprocess.check_call([pip_path, "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False
    return True

def create_launcher():
    venv_path = "venv"
    
    if sys.platform.startswith('win'):
        python_path = os.path.join(venv_path, "Scripts", "python")
        batch_content = f"""@echo off
cd /d "{os.path.abspath('.')}"
"{python_path}" minimirror.py
pause
"""
        with open("MiniMirror.bat", "w") as f:
            f.write(batch_content)
        print("✓ Windows launcher created: MiniMirror.bat")
    else:
        python_path = os.path.join(venv_path, "bin", "python")
        launcher_content = f"""#!/bin/bash
cd "{os.path.abspath('.')}"
"{python_path}" minimirror.py
"""
        with open("launch.sh", "w") as f:
            f.write(launcher_content)
        os.chmod("launch.sh", 0o755)
        print("✓ Launcher created: launch.sh")

def main():
    print("MiniMirror Setup")
    print("================")
    
    print("\n1. Installing dependencies...")
    if not install_dependencies():
        sys.exit(1)
    
    print("\n2. Creating launcher...")
    create_launcher()
    
    print("\n✓ Setup complete!")
    print("\nTo run MiniMirror:")
    if sys.platform.startswith('win'):
        print("  - Double-click MiniMirror.bat")
        print("  - Or run: venv\\Scripts\\python minimirror.py")
    else:
        print("  - Run: ./launch.sh")
        print("  - Or run: venv/bin/python minimirror.py")

if __name__ == "__main__":
    main()