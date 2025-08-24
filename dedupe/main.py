import argparse
from .scanner import scan_directory

def main():
    """
    Main function to parse arguments and initiate the scan.
    """
    parser = argparse.ArgumentParser(description="Music Organizer and Duplicate Finder")
    parser.add_argument("directory", help="The directory to scan for music files.")
    args = parser.parse_args()

    scan_directory(args.directory)

if __name__ == "__main__":
    main()
