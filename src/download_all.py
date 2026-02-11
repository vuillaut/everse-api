"""
Download JSON files from EVERSE Research Software repositories
Downloads software tools, indicators, and dimensions data
"""

from pathlib import Path

from github_downloader import download_json_files_from_repo


def main():
    """Download JSON files from all three EVERSE repositories"""
    base_dir = Path(__file__).resolve().parent.parent / "data"

    # Define the endpoints and their output directories
    endpoints = [
        {
            "name": "Software Tools",
            "url": "https://api.github.com/repos/EVERSE-ResearchSoftware/TechRadar/contents/data/software-tools",
            "output_dir": base_dir / "software-tools",
        },
        {
            "name": "Indicators",
            "url": "https://api.github.com/repos/EVERSE-ResearchSoftware/indicators/contents/indicators",
            "output_dir": base_dir / "indicators",
        },
        {
            "name": "Dimensions",
            "url": "https://api.github.com/repos/EVERSE-ResearchSoftware/indicators/contents/dimensions",
            "output_dir": base_dir / "dimensions",
        },
    ]

    total_files = 0

    print("=" * 70)
    print("EVERSE Research Software - JSON Downloader")
    print("=" * 70)

    # Download from each endpoint
    for endpoint in endpoints:
        print(f"\n{'=' * 70}")
        print(f"Processing: {endpoint['name']}")
        print(f"{'=' * 70}")

        try:
            files_downloaded = download_json_files_from_repo(endpoint["url"], endpoint["output_dir"])
            total_files += files_downloaded
        except Exception as e:
            print(f"Error downloading {endpoint['name']}: {e}")

    print("=" * 70)
    print(f"Total files downloaded: {total_files}")
    print("=" * 70)


if __name__ == "__main__":
    main()
