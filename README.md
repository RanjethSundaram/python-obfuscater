# Python File Obfuscator (PyArmor)

A comprehensive Python application that obfuscates Python files using PyArmor with both GUI and command-line interfaces. The tool maintains original folder structure and provides detailed logging of all operations.

## Features

- ✅ **Dual Interface**: Both GUI and command-line interfaces available
- ✅ **PyArmor Integration**: Uses PyArmor 9.x for professional-grade obfuscation
- ✅ **Recursive Processing**: Automatically finds all Python files in subdirectories
- ✅ **Structure Preservation**: Maintains exact folder structure in output directory
- ✅ **Non-destructive**: Original files remain completely untouched
- ✅ **Comprehensive Logging**: Logs all operations with timestamps to both console and file
- ✅ **Progress Tracking**: Real-time progress updates in both GUI and CLI
- ✅ **Error Handling**: Robust error handling with detailed error messages
- ✅ **Runtime Files**: Automatically includes PyArmor runtime files
- ✅ **File Copying**: Copies non-Python files to maintain complete project structure

## Prerequisites

1. **Python 3.6+** installed
2. **PyArmor** package installed:
   ```bash
   pip install pyarmor
   ```

**Important Note**: This script is designed for **PyArmor 8.0+** (including 9.x) which uses the new `gen` command syntax. If you have an older version of PyArmor, please update to the latest version for best compatibility.

## Available Interfaces

### 1. GUI Interface

**File**: `ofsify_python_scripts.py`

Launch the GUI application:
```bash
python ofsify_python_scripts.py
```

**GUI Features**:
- User-friendly graphical interface
- Directory browsing with file dialogs
- Real-time progress bar and status updates
- Built-in PyArmor installation capability
- Integrated log viewer
- Help documentation

### 2. Command-Line Interface

**File**: `obfuscate_cli.py`

**Basic Usage**:
```bash
python obfuscate_cli.py <input_directory> <output_directory>
```

**Examples**:
```bash
# Basic obfuscation
python obfuscate_cli.py "C:\MyProject" "C:\MyProject_Obfuscated"

# With custom log file
python obfuscate_cli.py "./src" "./dist" --log-file "custom.log"

# Auto-install PyArmor if needed
python obfuscate_cli.py "./src" "./dist" --install-pyarmor
```

**CLI Options**:
```bash
python obfuscate_cli.py [-h] [--log-file LOG_FILE] [--install-pyarmor] [--version] input_dir output_dir

positional arguments:
  input_dir            Input directory containing Python scripts to obfuscate
  output_dir           Output directory for obfuscated scripts

options:
  -h, --help           show this help message and exit
  --log-file LOG_FILE  Custom log file name (will be placed in logs/ directory)
  --install-pyarmor    Attempt to install PyArmor if not found
  --version            show program's version number and exit
```

## Directory Structure Example

**Before obfuscation:**
```
MyProject/
├── main.py
├── config.json
├── utils/
│   ├── __init__.py
│   ├── helpers.py
│   └── database.py
├── tests/
│   ├── test_main.py
│   └── test_utils.py
└── docs/
    └── README.txt
```

**After obfuscation:**
```
MyProject_Obfuscated/
├── main.py          (obfuscated)
├── config.json      (copied as-is)
├── utils/
│   ├── __init__.py   (obfuscated)
│   ├── helpers.py    (obfuscated)
│   └── database.py   (obfuscated)
├── tests/
│   ├── test_main.py  (obfuscated)
│   └── test_utils.py (obfuscated)
└── docs/
    └── README.txt    (copied as-is)
```

## Logging

The script generates detailed logs including:

- Start and end timestamps
- PyArmor version information
- Total files found and processed
- Individual file processing status
- Error messages for failed files
- Final summary with success rate
- Output directory location

### Sample Log Output
```
2025-09-09 10:30:15,123 - INFO - Starting obfuscation process...
2025-09-09 10:30:15,124 - INFO - Source directory: C:\MyProject
2025-09-09 10:30:15,125 - INFO - Output directory: C:\MyProject_Obfuscated
2025-09-09 10:30:15,130 - INFO - PyArmor version: Pyarmor 9.1.8 (trial)
2025-09-09 10:30:15,145 - INFO - Found 8 Python files to obfuscate
2025-09-09 10:30:15,150 - INFO - Processing [1/8]: main.py
2025-09-09 10:30:16,200 - INFO - ✓ Successfully obfuscated: main.py
...
2025-09-09 10:30:20,500 - INFO - ============================================================
2025-09-09 10:30:20,501 - INFO - OBFUSCATION SUMMARY
2025-09-09 10:30:20,502 - INFO - ============================================================
2025-09-09 10:30:20,503 - INFO - Total Python files found: 8
2025-09-09 10:30:20,504 - INFO - Successfully processed: 8
2025-09-09 10:30:20,505 - INFO - Failed: 0
2025-09-09 10:30:20,506 - INFO - Success rate: 100.0%
2025-09-09 10:30:20,507 - INFO - Output directory: C:\MyProject_Obfuscated
2025-09-09 10:30:20,508 - INFO - Log file: obfuscation_20250909_103015.log
```

## Excluded Directories

The script automatically skips the following directories to avoid issues:
- `.git` - Git repository files
- `__pycache__` - Python cache files
- `.venv`, `venv`, `env` - Virtual environment directories

## Error Handling

The script handles various error scenarios:
- Missing or invalid source directory
- PyArmor installation issues
- Individual file obfuscation failures
- Permission errors
- Disk space issues

## Command Line Options

```bash
python ofsify_python_scripts.py [-h] [--log-file LOG_FILE] [--version] source_dir output_dir

positional arguments:
  source_dir           Source directory containing Python scripts to obfuscate
  output_dir           Output directory for obfuscated scripts

options:
  -h, --help           show this help message and exit
  --log-file LOG_FILE  Path to log file (default: obfuscation_YYYYMMDD_HHMMSS.log)
  --version            show program's version number and exit
```

## License

This script is provided as-is for educational and legitimate obfuscation purposes. Please ensure you comply with PyArmor's licensing terms and any applicable software licenses.

## Notes

- The trial version of PyArmor has some limitations (as shown in the version check)
- For production use, consider purchasing a PyArmor license
- Always test obfuscated code in your target environment before deployment
- Keep backups of your original source code
