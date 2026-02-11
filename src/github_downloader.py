"""
GitHub JSON Downloader - Reusable module for downloading JSON files from GitHub API
"""

import requests
import json
import os
import re
from pathlib import Path
from typing import List, Dict, Optional, Callable


def fetch_directory_contents(api_url: str) -> List[Dict]:
    """
    Fetch directory contents from GitHub API.

    Args:
        api_url: GitHub API URL for the directory

    Returns:
        List of file/directory metadata dictionaries
    """
    print(f"Fetching directory contents from: {api_url}")

    response = requests.get(api_url)
    response.raise_for_status()

    return response.json()


def download_json_file(download_url: str, save_path: str) -> None:
    """
    Download a JSON file from a URL and save it locally.

    Args:
        download_url: URL to download the file from
        save_path: Local path where the file should be saved
    """
    print(f"  Downloading: {download_url}")

    response = requests.get(download_url)
    response.raise_for_status()

    # Parse and re-save to ensure valid JSON formatting
    json_data = response.json()

    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)

    print(f"  Saved to: {save_path}")


def download_markdown_file(download_url: str, save_path: str) -> None:
    """
    Download a markdown file from a URL and save it locally.

    Args:
        download_url: URL to download the file from
        save_path: Local path where the file should be saved

    Example:
        download_url = "https://raw.githubusercontent.com/EVERSE-ResearchSoftware/TechRadar/main/README.md"
        save_path = "downloads/README.md"
    """
    print(f"  Downloading: {download_url}")

    response = requests.get(download_url)
    response.raise_for_status()

    with open(save_path, "w", encoding="utf-8") as f:
        f.write(response.text)

    print(f"  Saved to: {save_path}")


def download_files_from_repo(
    api_url: str,
    output_dir: str | Path,
    pattern: str = r".*",
    download_func: Optional[Callable[[str, str], None]] = None,
) -> int:
    """
    Download files from a GitHub repository directory matching a regex pattern.

    Args:
        api_url: GitHub API URL for the directory
        output_dir: Local directory to save files
        pattern: Regex pattern to filter filenames (default: '.*')
        download_func: Function to use for downloading each file (default: download_markdown_file)

    Returns:
        Number of files downloaded
    """
    if download_func is None:
        download_func = download_markdown_file

    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Fetch directory contents
    contents = fetch_directory_contents(api_url)

    # Filter for files matching the pattern
    regex = re.compile(pattern)
    matched_files = [item for item in contents if item["type"] == "file" and regex.search(item["name"])]

    if not matched_files:
        print(f"No files found matching pattern: '{pattern}'")
        return 0

    print(f"\nFound {len(matched_files)} file(s) matching pattern: '{pattern}'")

    # Download each file
    for item in matched_files:
        file_name = item["name"]
        download_url = item["download_url"]
        save_path = Path(output_dir) / file_name

        download_func(download_url, save_path)

    print(f"\nCompleted! Downloaded {len(matched_files)} file(s) to '{output_dir}'\n")
    return len(matched_files)


def download_json_files_from_repo(api_url: str, output_dir: str | Path, file_extension: str = ".json") -> int:
    """
    Download all JSON files from a GitHub repository directory.

    Args:
        api_url: GitHub API URL for the directory
        output_dir: Local directory to save files
        file_extension: File extension to filter (default: '.json')

    Returns:
        Number of files downloaded
    """
    pattern = f".*\\{file_extension}$"
    return download_files_from_repo(api_url, output_dir, pattern, download_json_file)


def download_markdown_files_from_repo(api_url: str, output_dir: str | Path, file_extension: str = ".md") -> int:
    """
    Download all markdown files from a GitHub repository directory.

    Args:
        api_url: GitHub API URL for the directory
        output_dir: Local directory to save files
        file_extension: File extension to filter (default: '.md')

    Returns:
        Number of files downloaded
    """
    pattern = f".*\\{file_extension}$"
    return download_files_from_repo(api_url, output_dir, pattern, download_markdown_file)
