#!/usr/bin/env python3
"""
GitHub Setup Helper for Smart Summarizer
This script helps you set up your GitHub repository
"""

import os
import subprocess
import sys

def check_git_installed():
    """Check if git is installed"""
    try:
        subprocess.run(['git', '--version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def initialize_git_repo():
    """Initialize git repository"""
    print("🔧 Initializing Git repository...")
    
    # Check if already a git repo
    if os.path.exists('.git'):
        print("✅ Git repository already initialized")
        return True
    
    try:
        subprocess.run(['git', 'init'], check=True)
        print("✅ Git repository initialized successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error initializing git: {e}")
        return False

def add_files():
    """Add files to git"""
    print("📁 Adding files to git...")
    
    try:
        subprocess.run(['git', 'add', '.'], check=True)
        print("✅ Files added to git")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error adding files: {e}")
        return False

def commit_changes():
    """Commit changes"""
    print("💾 Committing changes...")
    
    try:
        subprocess.run(['git', 'commit', '-m', 'Initial commit: Smart Summarizer App'], check=True)
        print("✅ Changes committed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error committing changes: {e}")
        return False

def setup_remote():
    """Setup remote repository"""
    print("\n🔗 Setting up remote repository...")
    print("Please follow these steps:")
    print("1. Go to https://github.com/new")
    print("2. Create a new repository (e.g., 'smart-summarizer')")
    print("3. Copy the repository URL")
    print("4. Run these commands:")
    print("   git remote add origin YOUR_REPO_URL")
    print("   git branch -M main")
    print("   git push -u origin main")

def main():
    """Main setup function"""
    print("🚀 Smart Summarizer - GitHub Setup Helper")
    print("=" * 50)
    
    # Check if git is installed
    if not check_git_installed():
        print("❌ Git is not installed. Please install Git first:")
        print("   - Windows: https://git-scm.com/download/win")
        print("   - Mac: brew install git")
        print("   - Linux: sudo apt-get install git")
        return False
    
    print("✅ Git is installed")
    
    # Initialize git repo
    if not initialize_git_repo():
        return False
    
    # Add files
    if not add_files():
        return False
    
    # Commit changes
    if not commit_changes():
        return False
    
    # Setup remote
    setup_remote()
    
    print("\n🎉 Git setup completed!")
    print("\n📋 Next steps:")
    print("1. Create GitHub repository at https://github.com/new")
    print("2. Add remote: git remote add origin YOUR_REPO_URL")
    print("3. Push to GitHub: git push -u origin main")
    print("4. Deploy to Streamlit Cloud: https://share.streamlit.io")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
