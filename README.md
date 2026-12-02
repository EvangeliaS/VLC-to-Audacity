# VLC-to-Audacity

Export bookmarks from **VLC for Android** into an **Audacity label track**, so the cue points you set while listening show up at the same timestamps when you edit.

I built this for editing a podcast: I listen on my phone, bookmark the parts to cut or fix ("remove from here", "to here", "fix the stutter"), and then want those markers in Audacity instead of re-finding them by hand.

## How it works

VLC for Android keeps bookmarks in an internal SQLite database, with no built-in export. This script reads the `Bookmark` and `Media` tables from a dump of that database and writes an Audacity-compatible label file (tab-separated: `start`, `end`, `label`). Bookmarks are point labels, so start and end are the same value.

- Bookmark times are stored in milliseconds and converted to seconds.
- Labels are written in UTF-8, so non-Latin text (e.g. Greek) is preserved.
- Labels are sorted by time.

## Usage

### 1. Dump the VLC database from your phone

In VLC for Android: **Settings → Advanced → Dump media database**. This copies `vlc_media.db` to the root of internal storage. Transfer it to your computer.

### 2. List media that have bookmarks

```
python vlc_to_audacity.py vlc_media.db --list
```

```
media_id  #bookmarks  filename
    4003          12  pod test.mp3
    4782          12  05-30-2026 17.22.mp3
```

### 3. Export labels for one file

By media id:

```
python vlc_to_audacity.py vlc_media.db --media-id 4003 -o labels.txt
```

Or by filename substring (case-insensitive):

```
python vlc_to_audacity.py vlc_media.db --filename "pod test" -o labels.txt
```

Optionally drop bookmarks whose label contains certain words:

```
python vlc_to_audacity.py vlc_media.db --media-id 4003 -o labels.txt --skip remove delete
```

### 4. Import into Audacity

Open the matching audio file, then **File → Import → Labels...** and choose the output file.

**Tip:** turn on **Tracks → Sync-Lock Tracks** before cutting audio, so labels after a deletion shift with the audio.

## Notes and limitations

- Timestamps assume the audio in Audacity starts at the same `0:00` as the file you bookmarked in VLC. If the file was trimmed or re-encoded in between, labels will be offset.
- The database schema was inspected from the VLC for Android version I use. VLC may change table or column names between versions.
- Only VLC for Android's media database is supported, not desktop VLC.

## Requirements

Python 3.8+ with the standard library only (`sqlite3`, `argparse`).

## License

MIT
