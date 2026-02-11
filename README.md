# EVERSE Research Software JSON Downloader

Python scripts to download JSON files from EVERSE Research Software GitHub repositories.

## Installation

```bash
 uv pip install . 
```

## Usage

### Download everything at once:
```bash
python download_all.py
```

### Download individual categories:
```bash
# Software tools only
python download_software_tools.py

# Indicators only
python download_indicators.py

# Dimensions only
python download_dimensions.py
```

## Output

All files are downloaded to the `data/` directory

## Unified API files

WIP