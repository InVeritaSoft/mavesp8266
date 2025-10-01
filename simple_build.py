#!/usr/bin/env python3
"""
Simple MavESP8266 Build Script
Uses subprocess to call PlatformIO commands
"""

import subprocess
import sys
import os
from pathlib import Path

def run_platformio_command(args):
    """Run a PlatformIO command"""
    cmd = ["python", "-m", "platformio"] + args
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Command failed with return code {e.returncode}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False

def main():
    """Main function"""
    print("MavESP8266 Simple Build Script")
    print("=" * 35)
    
    # Check if platformio.ini exists
    if not Path("platformio.ini").exists():
        print("Error: Not in project directory. platformio.ini not found.")
        sys.exit(1)
    
    # Initialize submodules
    print("Initializing git submodules...")
    if not run_platformio_command(["run", "--target", "clean"]):
        print("Warning: Clean failed, continuing...")
    
    # Build all environments
    print("Building firmware...")
    if not run_platformio_command(["run"]):
        print("Build failed!")
        sys.exit(1)
    
    # Find binary files
    print("\nLooking for compiled binaries...")
    pioenvs = Path(".pioenvs")
    if pioenvs.exists():
        for env_dir in pioenvs.iterdir():
            if env_dir.is_dir():
                firmware_bin = env_dir / "firmware.bin"
                if firmware_bin.exists():
                    print(f"✓ Found: {firmware_bin}")
                else:
                    print(f"✗ Missing: {firmware_bin}")
    
    print("\nBuild completed!")

if __name__ == "__main__":
    main()


