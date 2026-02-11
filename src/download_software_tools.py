"""
Download software tools JSON files from EVERSE TechRadar repository
"""

from pathlib import Path

from github_downloader import download_json_files_from_repo


def main():
    """Download software tools JSON files"""
    api_url = "https://api.github.com/repos/EVERSE-ResearchSoftware/TechRadar/contents/data/software-tools"
    base_dir = Path(__file__).resolve().parent.parent
    output_dir = base_dir / "data" / "software-tools"

    print("Downloading Software Tools...")
    download_json_files_from_repo(api_url, output_dir)


if __name__ == "__main__":
    main()
