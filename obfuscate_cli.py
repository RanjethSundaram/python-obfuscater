#!/usr/bin/env python3
"""
Command-line version of the Python File Obfuscator using PyArmor
This provides a simple command-line interface without GUI dependencies.
"""

import argparse
import sys
import os
import logging
from pathlib import Path
from datetime import datetime

# Add the current directory to the path to import our obfuscator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ofsify_python_scripts import PyArmorObfuscator

def setup_logging(log_file=None):
    """Setup logging configuration."""
    if log_file is None:
        log_file = f"pyarmor_obfuscation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    log_path = os.path.join('logs', log_file)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logging.info(f"Log file: {log_path}")

def progress_callback(percentage, message):
    """Simple progress callback for command line."""
    print(f"[{percentage:3d}%] {message}")

def main():
    """Main function for command-line interface."""
    parser = argparse.ArgumentParser(
        description="Obfuscate Python files using PyArmor with GUI interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python obfuscate_cli.py /path/to/source /path/to/output
  python obfuscate_cli.py "C:\\MyProject" "C:\\MyProject_Obfuscated"
  python obfuscate_cli.py ./src ./dist --log-file custom.log
        """
    )
    
    parser.add_argument(
        'input_dir',
        help='Input directory containing Python scripts to obfuscate'
    )
    
    parser.add_argument(
        'output_dir',
        help='Output directory for obfuscated scripts'
    )
    
    parser.add_argument(
        '--log-file',
        help='Custom log file name (will be placed in logs/ directory)',
        default=None
    )
    
    parser.add_argument(
        '--install-pyarmor',
        action='store_true',
        help='Attempt to install PyArmor if not found'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='PyArmor Python Obfuscator CLI v1.0'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_file)
    
    # Validate input directory
    if not os.path.exists(args.input_dir):
        logging.error(f"Input directory does not exist: {args.input_dir}")
        sys.exit(1)
    
    if not os.path.isdir(args.input_dir):
        logging.error(f"Input path is not a directory: {args.input_dir}")
        sys.exit(1)
    
    # Create obfuscator instance
    obfuscator = PyArmorObfuscator()
    
    # Check PyArmor availability
    if not obfuscator.pyarmor_available:
        if args.install_pyarmor:
            print("PyArmor not found. Attempting to install...")
            if obfuscator.install_pyarmor():
                print("PyArmor installed successfully!")
            else:
                print("Failed to install PyArmor. Please install manually: pip install pyarmor")
                sys.exit(1)
        else:
            print("Error: PyArmor is not installed.")
            print("Please install it using: pip install pyarmor")
            print("Or use --install-pyarmor flag to attempt automatic installation")
            sys.exit(1)
    
    # Run obfuscation
    try:
        logging.info("Starting obfuscation process...")
        logging.info(f"Input directory: {os.path.abspath(args.input_dir)}")
        logging.info(f"Output directory: {os.path.abspath(args.output_dir)}")
        
        processed, errors = obfuscator.obfuscate_project(
            args.input_dir, 
            args.output_dir, 
            progress_callback
        )
        
        print("\n" + "="*60)
        print("OBFUSCATION SUMMARY")
        print("="*60)
        print(f"Successfully processed: {processed} files")
        print(f"Errors: {errors} files")
        if processed + errors > 0:
            success_rate = (processed / (processed + errors)) * 100
            print(f"Success rate: {success_rate:.1f}%")
        print(f"Output directory: {os.path.abspath(args.output_dir)}")
        print("="*60)
        
        if errors == 0:
            logging.info("Obfuscation completed successfully!")
            sys.exit(0)
        else:
            logging.warning(f"Obfuscation completed with {errors} errors")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logging.info("Obfuscation interrupted by user")
        sys.exit(130)
    except Exception as e:
        logging.error(f"Error during obfuscation: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
