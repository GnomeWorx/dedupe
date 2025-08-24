from collections import defaultdict

# Defines the quality hierarchy for file formats. Higher is better.
QUALITY_ORDER = {
    'flac': 5,
    'aiff': 4,
    'wav': 3,
    'm4a': 2,
    'mp3': 1,
}


def find_duplicates(audio_files):
    """
    Identifies duplicate audio files based on artist, album, and title.

    Args:
        audio_files: A list of file information dictionaries from the scanner.

    Returns:
        A tuple containing two lists: (uniques, duplicates).
        'uniques' is a list of file_info dicts for non-duplicate tracks.
        'duplicates' is a list of dicts, where each dict represents a
        duplicate set and has 'best' and 'duplicates' keys.
    """
    song_groups = defaultdict(list)
    uniques = []

    # Group files by artist, album, and title.
    for file_info in audio_files:
        # Normalize metadata for more reliable matching.
        artist = file_info.get('artist', 'Unknown Artist').lower().strip()
        album = file_info.get('album', 'Unknown Album').lower().strip()
        title = file_info.get('title', 'Unknown Title').lower().strip()

        # Skip files with insufficient metadata for duplicate checking.
        if 'unknown' in artist or 'unknown' in album or 'unknown' in title:
            uniques.append(file_info)
            continue

        song_groups[(artist, album, title)].append(file_info)

    duplicates_found = []

    # Identify and sort duplicate groups.
    for key, files in song_groups.items():
        if len(files) > 1:
            # Sort by quality score, then by bitrate as a tie-breaker.
            files.sort(
                key=lambda x: (QUALITY_ORDER.get(x['format'], 0), x.get('bitrate', 0)),
                reverse=True
            )
            best_file = files[0]
            duplicate_files = files[1:]
            duplicates_found.append({'best': best_file, 'duplicates': duplicate_files})
            # The best file from a duplicate set is also added to the "uniques" list
            # as it's the one that should be kept.
            uniques.append(best_file)
        elif len(files) == 1:
            uniques.append(files[0])

    return uniques, duplicates_found
