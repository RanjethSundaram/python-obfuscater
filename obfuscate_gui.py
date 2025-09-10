#!/usr/bin/env python3
"""
Python File Obfuscator using PyArmor
A tool to obfuscate Python files using PyArmor while maintaining folder structure.
Includes logging, progress tracking, and a simple GUI interface.
"""

import os
import shutil
import logging
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import tempfile


class PyArmorObfuscator:
    """PyArmor-based obfuscator class."""
    
    def __init__(self):
        self.pyarmor_available = self.check_pyarmor_installation()
        
    def check_pyarmor_installation(self):
        """Check if PyArmor is installed and accessible."""
        try:
            result = subprocess.run(['pyarmor', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                version_info = result.stdout.strip()
                logging.info(f"PyArmor found: {version_info}")
                
                # Check if this is PyArmor 8.0+ which uses 'gen' command
                if "Pyarmor 8." in version_info or "Pyarmor 9." in version_info:
                    logging.info("Using PyArmor 8.0+ syntax with 'gen' command")
                else:
                    logging.warning("Detected older PyArmor version. This script is optimized for PyArmor 8.0+")
                
                return True
            else:
                logging.error("PyArmor is installed but not working properly")
                return False
        except subprocess.TimeoutExpired:
            logging.error("PyArmor command timed out")
            return False
        except FileNotFoundError:
            logging.error("PyArmor not found. Please install it using: pip install pyarmor")
            return False
        except Exception as e:
            logging.error(f"Error checking PyArmor installation: {e}")
            return False
    
    def install_pyarmor(self):
        """Attempt to install PyArmor using pip."""
        try:
            logging.info("Attempting to install PyArmor...")
            result = subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyarmor'], 
                                  capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                logging.info("PyArmor installed successfully")
                self.pyarmor_available = self.check_pyarmor_installation()
                return True
            else:
                logging.error(f"Failed to install PyArmor: {result.stderr}")
                return False
        except Exception as e:
            logging.error(f"Error installing PyArmor: {e}")
            return False
    
    def obfuscate_project(self, input_dir, output_dir, progress_callback=None):
        """Obfuscate entire project using PyArmor."""
        if not self.pyarmor_available:
            raise Exception("PyArmor is not available. Please install it first.")
        
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        # Create output directory
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Find all Python files for progress tracking
        python_files = list(input_path.rglob('*.py'))
        total_files = len(python_files)
        
        if total_files == 0:
            raise Exception("No Python files found in the input directory")
        
        logging.info(f"Found {total_files} Python files to obfuscate")
        
        processed_files = 0
        error_files = 0
        
        try:
            if progress_callback:
                progress_callback(0, "Initializing PyArmor obfuscation...")
            
            # Process files individually for better control and compatibility
            for i, python_file in enumerate(python_files):
                try:
                    relative_path = python_file.relative_to(input_path)
                    output_file_path = output_path / relative_path
                    
                    # Ensure output directory exists
                    output_file_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    if progress_callback:
                        progress = int((i / total_files) * 90)  # Reserve 10% for final steps
                        progress_callback(progress, f"Obfuscating {relative_path}...")
                    
                    logging.info(f"Obfuscating [{i+1}/{total_files}]: {relative_path}")
                    
                    # Create temporary directory for this file
                    with tempfile.TemporaryDirectory() as temp_dir:
                        temp_path = Path(temp_dir)
                        
                        # PyArmor gen command for PyArmor 8.0+ (new syntax)
                        cmd = [
                            'pyarmor',
                            'gen',
                            '-O', str(temp_path),
                            str(python_file)
                        ]
                        
                        result = subprocess.run(
                            cmd,
                            capture_output=True,
                            text=True,
                            timeout=60  # 1 minute per file
                        )
                        
                        if result.returncode == 0:
                            # Find the obfuscated file
                            obfuscated_file = None
                            
                            # Check for direct file output
                            direct_output = temp_path / python_file.name
                            if direct_output.exists():
                                obfuscated_file = direct_output
                            else:
                                # Search recursively for the obfuscated file
                                for temp_file in temp_path.rglob('*.py'):
                                    if temp_file.name == python_file.name:
                                        obfuscated_file = temp_file
                                        break
                            
                            if obfuscated_file and obfuscated_file.exists():
                                # Copy obfuscated file to output location
                                shutil.copy2(obfuscated_file, output_file_path)
                                processed_files += 1
                                logging.info(f"[SUCCESS] Successfully obfuscated: {relative_path}")
                                
                                # Copy runtime files if they exist (only need to do this once)
                                if i == 0:  # First file
                                    runtime_files = ['pyarmor_runtime_000000', 'license.bin', 'License.lic']
                                    for runtime_file in runtime_files:
                                        for runtime_path in temp_path.rglob(runtime_file + '*'):
                                            runtime_dest = output_path / runtime_path.name
                                            if runtime_path.is_file() and not runtime_dest.exists():
                                                shutil.copy2(runtime_path, runtime_dest)
                                                logging.info(f"Copied runtime file: {runtime_path.name}")
                            else:
                                error_files += 1
                                logging.error(f"[ERROR] Obfuscated file not found for: {relative_path}")
                        else:
                            error_files += 1
                            error_msg = result.stderr.strip() or result.stdout.strip()
                            logging.error(f"[ERROR] PyArmor failed for {relative_path}: {error_msg}")
                            
                except Exception as e:
                    error_files += 1
                    logging.error(f"[ERROR] Error processing {relative_path}: {e}")
            
            # Copy non-Python files to maintain directory structure
            if progress_callback:
                progress_callback(95, "Copying non-Python files...")
            
            for item in input_path.rglob('*'):
                if item.is_file() and not item.name.endswith('.py') and not item.name.startswith('.'):
                    try:
                        relative_path = item.relative_to(input_path)
                        output_item_path = output_path / relative_path
                        output_item_path.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item, output_item_path)
                    except Exception as e:
                        logging.warning(f"Failed to copy {item}: {e}")
            
            if progress_callback:
                success_rate = (processed_files / total_files * 100) if total_files > 0 else 0
                progress_callback(100, f"Completed! {processed_files}/{total_files} files obfuscated ({success_rate:.1f}%)")
            
            logging.info(f"Obfuscation completed. Processed: {processed_files}, Errors: {error_files}")
            return processed_files, error_files
                
        except subprocess.TimeoutExpired:
            raise Exception("PyArmor obfuscation timed out")
        except Exception as e:
            logging.error(f"Error during PyArmor obfuscation: {e}")
            raise


class ObfuscatorGUI:
    """GUI interface for the PyArmor obfuscator."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Python File Obfuscator (PyArmor)")
        self.root.geometry("800x700")
        
        self.input_dir = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.obfuscator = PyArmorObfuscator()
        
        self.setup_gui()
        self.setup_logging()
        self.check_pyarmor_status()
        
    def setup_gui(self):
        """Setup the GUI components."""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Python File Obfuscator (PyArmor)", 
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # PyArmor status
        self.status_frame = ttk.LabelFrame(main_frame, text="PyArmor Status", padding="10")
        self.status_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        self.status_label = ttk.Label(self.status_frame, text="Checking PyArmor installation...")
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        self.install_button = ttk.Button(self.status_frame, text="Install PyArmor", 
                                       command=self.install_pyarmor, state='disabled')
        self.install_button.grid(row=0, column=1, padx=(10, 0))
        
        # Input directory selection
        ttk.Label(main_frame, text="Input Directory:").grid(row=2, column=0, sticky=tk.W, pady=5)
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Entry(input_frame, textvariable=self.input_dir, width=70).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(input_frame, text="Browse", command=self.browse_input_dir).grid(row=0, column=1, padx=(5, 0))
        
        # Output directory selection
        ttk.Label(main_frame, text="Output Directory:").grid(row=4, column=0, sticky=tk.W, pady=5)
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Entry(output_frame, textvariable=self.output_dir, width=70).grid(row=0, column=0, sticky=(tk.W, tk.E))
        ttk.Button(output_frame, text="Browse", command=self.browse_output_dir).grid(row=0, column=1, padx=(5, 0))
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Obfuscation Options", padding="10")
        options_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=20)
        
        ttk.Label(options_frame, text="• PyArmor provides professional-grade obfuscation").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(options_frame, text="• Protects against reverse engineering").grid(row=1, column=0, sticky=tk.W)
        ttk.Label(options_frame, text="• Maintains original folder structure").grid(row=2, column=0, sticky=tk.W)
        ttk.Label(options_frame, text="• Runtime license protection available").grid(row=3, column=0, sticky=tk.W)
        
        # Progress bar
        ttk.Label(main_frame, text="Progress:").grid(row=7, column=0, sticky=tk.W, pady=(20, 5))
        self.progress_var = tk.StringVar(value="Ready to start...")
        ttk.Label(main_frame, textvariable=self.progress_var).grid(row=8, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='determinate')
        self.progress_bar.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=10, column=0, columnspan=2, pady=20)
        
        self.start_button = ttk.Button(button_frame, text="Start Obfuscation", 
                                     command=self.start_obfuscation, state='disabled')
        self.start_button.grid(row=0, column=0, padx=5)
        
        ttk.Button(button_frame, text="Clear Log", command=self.clear_log).grid(row=0, column=1, padx=5)
        
        ttk.Button(button_frame, text="Help", command=self.show_help).grid(row=0, column=2, padx=5)
        
        # Log display
        ttk.Label(main_frame, text="Log:").grid(row=11, column=0, sticky=tk.W, pady=(20, 5))
        self.log_text = scrolledtext.ScrolledText(main_frame, height=12, width=90)
        self.log_text.grid(row=12, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(12, weight=1)
        input_frame.columnconfigure(0, weight=1)
        output_frame.columnconfigure(0, weight=1)
        self.status_frame.columnconfigure(0, weight=1)
        
    def setup_logging(self):
        """Setup logging configuration."""
        # Create logs directory if it doesn't exist
        os.makedirs('logs', exist_ok=True)
        
        # Setup file logging
        log_filename = f"logs/pyarmor_obfuscation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        # Custom handler to display logs in GUI
        self.gui_handler = GUILogHandler(self.log_text)
        logging.getLogger().addHandler(self.gui_handler)
        
        logging.info("PyArmor Obfuscator GUI started")
        self.log_text.insert(tk.END, f"Log file: {log_filename}\n")
        
    def check_pyarmor_status(self):
        """Check and display PyArmor installation status."""
        if self.obfuscator.pyarmor_available:
            self.status_label.config(text="✓ PyArmor is installed and ready")
            self.start_button.config(state='normal')
            self.install_button.config(state='disabled')
        else:
            self.status_label.config(text="✗ PyArmor is not installed")
            self.start_button.config(state='disabled')
            self.install_button.config(state='normal')
            
    def install_pyarmor(self):
        """Install PyArmor in a separate thread."""
        self.install_button.config(state='disabled', text="Installing...")
        
        def install_thread():
            success = self.obfuscator.install_pyarmor()
            self.root.after(0, lambda: self.installation_complete(success))
            
        thread = threading.Thread(target=install_thread)
        thread.daemon = True
        thread.start()
        
    def installation_complete(self, success):
        """Handle PyArmor installation completion."""
        if success:
            messagebox.showinfo("Success", "PyArmor installed successfully!")
            self.check_pyarmor_status()
        else:
            messagebox.showerror("Error", "Failed to install PyArmor. Please install manually:\npip install pyarmor")
            self.install_button.config(state='normal', text="Install PyArmor")
        
    def browse_input_dir(self):
        """Browse for input directory."""
        directory = filedialog.askdirectory()
        if directory:
            self.input_dir.set(directory)
            
    def browse_output_dir(self):
        """Browse for output directory."""
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir.set(directory)
            
    def clear_log(self):
        """Clear the log display."""
        self.log_text.delete(1.0, tk.END)
        
    def show_help(self):
        """Show help information."""
        help_text = """PyArmor Python Obfuscator Help

ABOUT PYARMOR:
PyArmor is a command line tool used to protect Python scripts. It obfuscates code by converting Python bytecode to special format, and encrypts the obfuscated code.

FEATURES:
• Professional-grade obfuscation
• Runtime protection against reverse engineering
• License management capabilities
• Cross-platform support
• Maintains original functionality

USAGE:
1. Ensure PyArmor is installed (use Install button if needed)
2. Select input directory containing Python files
3. Select output directory for obfuscated files
4. Click "Start Obfuscation"

REQUIREMENTS:
• PyArmor package (pip install pyarmor)
• Python 3.6+ recommended

For more information, visit: https://github.com/dashingsoft/pyarmor
"""
        messagebox.showinfo("Help", help_text)
        
    def start_obfuscation(self):
        """Start the obfuscation process in a separate thread."""
        if not self.input_dir.get() or not self.output_dir.get():
            messagebox.showerror("Error", "Please select both input and output directories")
            return
            
        if not os.path.exists(self.input_dir.get()):
            messagebox.showerror("Error", "Input directory does not exist")
            return
            
        if not self.obfuscator.pyarmor_available:
            messagebox.showerror("Error", "PyArmor is not available. Please install it first.")
            return
            
        self.start_button.config(state='disabled')
        self.progress_bar['value'] = 0
        
        # Start obfuscation in a separate thread
        thread = threading.Thread(target=self.obfuscate_files)
        thread.daemon = True
        thread.start()
        
    def progress_callback(self, percentage, message):
        """Callback function for progress updates."""
        self.root.after(0, lambda: self.progress_bar.config(value=percentage))
        self.root.after(0, lambda: self.progress_var.set(message))
        
    def obfuscate_files(self):
        """Main obfuscation process using PyArmor."""
        try:
            input_path = self.input_dir.get()
            output_path = self.output_dir.get()
            
            processed, errors = self.obfuscator.obfuscate_project(
                input_path, output_path, self.progress_callback
            )
            
            # Final update
            success_msg = f"Obfuscation completed successfully!\nProcessed: {processed} files\nErrors: {errors}"
            
            self.root.after(0, lambda: messagebox.showinfo("Success", success_msg))
            logging.info(f"Obfuscation completed. Processed: {processed} files, Errors: {errors}")
                
        except Exception as e:
            error_msg = f"Error during obfuscation: {str(e)}"
            logging.error(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
            self.root.after(0, lambda: self.progress_var.set("Error occurred during obfuscation"))
            
        finally:
            self.root.after(0, lambda: self.start_button.config(state='normal'))


class GUILogHandler(logging.Handler):
    """Custom logging handler to display logs in GUI."""
    
    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget
        
    def emit(self, record):
        msg = self.format(record)
        def append():
            self.text_widget.insert(tk.END, msg + '\n')
            self.text_widget.see(tk.END)
        self.text_widget.after(0, append)


def main():
    """Main function to run the application."""
    root = tk.Tk()
    app = ObfuscatorGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        logging.info("Application terminated by user")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        messagebox.showerror("Error", f"Unexpected error: {e}")


if __name__ == "__main__":
    main()