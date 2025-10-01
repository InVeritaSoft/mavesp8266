#!/usr/bin/env python3
"""
MavESP8266 Firmware Build Script
Compiles the ESP8266 firmware using PlatformIO Python API
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, cwd=None):
    """Run a command and return the result"""
    print(f"Running: {command}")
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd, 
            capture_output=True, 
            text=True, 
            check=True
        )
        print(result.stdout)
        return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        print(f"STDOUT: {e.stdout}")
        print(f"STDERR: {e.stderr}")
        return None

def check_platformio():
    """Check if PlatformIO is installed and accessible"""
    try:
        result = subprocess.run(
            ["python", "-m", "platformio", "--version"], 
            capture_output=True, 
            text=True, 
            check=True
        )
        print(f"PlatformIO version: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("PlatformIO not found. Please install it with: pip install platformio")
        return False

def initialize_submodules():
    """Initialize git submodules"""
    print("Initializing git submodules...")
    result = run_command("git submodule update --init")
    return result is not None

def clean_build():
    """Clean previous build files"""
    print("Cleaning previous build files...")
    result = run_command("python -m platformio run -t clean")
    return result is not None

def build_firmware(environment=None):
    """Build the firmware for specified environment or all environments"""
    if environment:
        print(f"Building firmware for environment: {environment}")
        result = run_command(f"python -m platformio run -e {environment}")
    else:
        print("Building firmware for all environments...")
        result = run_command("python -m platformio run")
    
    return result is not None

def find_binary_files():
    """Find all compiled binary files"""
    binary_files = []
    pioenvs_dir = Path(".pioenvs")
    
    if pioenvs_dir.exists():
        for env_dir in pioenvs_dir.iterdir():
            if env_dir.is_dir():
                firmware_bin = env_dir / "firmware.bin"
                if firmware_bin.exists():
                    binary_files.append(firmware_bin)
                    print(f"Found binary: {firmware_bin}")
    
    return binary_files

def copy_binaries_to_output(binary_files):
    """Copy binary files to an output directory"""
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    copied_files = []
    for binary_file in binary_files:
        env_name = binary_file.parent.name
        output_file = output_dir / f"mavesp8266_{env_name}.bin"
        shutil.copy2(binary_file, output_file)
        copied_files.append(output_file)
        print(f"Copied: {binary_file} -> {output_file}")
    
    return copied_files

def main():
    """Main function"""
    print("MavESP8266 Firmware Build Script")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("platformio.ini").exists():
        print("Error: platformio.ini not found. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Check PlatformIO installation
    if not check_platformio():
        sys.exit(1)
    
    # Initialize submodules
    if not initialize_submodules():
        print("Warning: Failed to initialize submodules. Build may fail.")
    
    # Clean previous builds
    clean_build()
    
    # Get environment from command line argument or build all
    environment = None
    if len(sys.argv) > 1:
        environment = sys.argv[1]
        print(f"Building for specific environment: {environment}")
    
    # Build firmware
    if not build_firmware(environment):
        print("Build failed!")
        sys.exit(1)
    
    # Find and copy binary files
    binary_files = find_binary_files()
    if not binary_files:
        print("No binary files found!")
        sys.exit(1)
    
    copied_files = copy_binaries_to_output(binary_files)
    
    print("\n" + "=" * 40)
    print("Build completed successfully!")
    print(f"Binary files created: {len(copied_files)}")
    for file in copied_files:
        print(f"  - {file}")
    print("\nYou can now flash these .bin files to your ESP8266 device.")

if __name__ == "__main__":
    main()


