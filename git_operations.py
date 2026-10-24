#!/usr/bin/env python3
"""Git operations helper script."""

import subprocess
import sys


def run_command(cmd, cwd="."):
    """Run command and return output."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )
        print(f"Command: {cmd}")
        print(f"Exit code: {result.returncode}")
        if result.stdout:
            print(f"Output:\n{result.stdout}")
        if result.stderr:
            print(f"Stderr:\n{result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"Error running {cmd}: {e}")
        return False


if __name__ == "__main__":
    cwd = r"E:\AI-Based Health Assistant"
    
    print("=" * 60)
    print("PUSHING TO REMOTE")
    print("=" * 60)
    
    # Push to remote
    if run_command("git push -u origin project-setup", cwd):
        print("\n✅ Push successful")
    else:
        print("\n⚠️ Push failed or in progress")
    
    print("\n" + "=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    
    # Verify
    run_command("git status", cwd)
    run_command("git branch -a", cwd)
    run_command("git log --oneline --decorate -5", cwd)
