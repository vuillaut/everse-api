"""
Download indicators JSON files from EVERSE indicators repository
"""

from pathlib import Path

from github_downloader import download_json_files_from_repo


def main():
    """Download indicators JSON files"""
    api_url = "https://api.github.com/repos/EVERSE-ResearchSoftware/indicators/contents/indicators"
    base_dir = Path(__file__).resolve().parent.parent
    output_dir = base_dir / "data" / "indicators"

    print("Downloading Indicators...")
    download_json_files_from_repo(api_url, output_dir)


if __name__ == "__main__":
    main()
