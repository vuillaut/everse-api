"""
Download tasks markdown files from EVERSE RSQKit repository
"""

from pathlib import Path

from github_downloader import download_markdown_files_from_repo


def main():
    """Download tasks markdown files"""
    api_url = "https://api.github.com/repos/EVERSE-ResearchSoftware/RSQKit/contents/pages/tasks"
    base_dir = Path(__file__).resolve().parent.parent
    output_dir = base_dir / "data" / "tasks"

    print("Downloading Tasks...")
    download_markdown_files_from_repo(api_url, output_dir)


if __name__ == "__main__":
    main()
