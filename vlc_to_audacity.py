#!/usr/bin/env python3
"""
vlc_to_audacity.py

Export VLC for Android bookmarks (stored in vlc_media.db) into an
Audacity-importable label track (.txt, tab-separated).

Usage:
    python3 vlc_to_audacity.py vlc_media.db --list
        -> lists every media file that has bookmarks, with its media_id

    python3 vlc_to_audacity.py vlc_media.db --media-id 3342 -o labels.txt
        -> exports bookmarks for that media_id to labels.txt

    python3 vlc_to_audacity.py vlc_media.db --filename "episode_12" -o labels.txt
        -> exports bookmarks for the media whose filename contains this substring
           (case-insensitive, handy when you don't know the id)

Then in Audacity: File > Import > Labels... and select the output file.
"""

import argparse
import sqlite3
import sys


def list_bookmarked_media(cur):
    cur.execute("""
        SELECT m.id_media, m.filename, COUNT(b.id_bookmark) as n
        FROM Media m
        JOIN Bookmark b ON b.media_id = m.id_media
        GROUP BY m.id_media
        ORDER BY n DESC
    """)
    rows = cur.fetchall()
    if not rows:
        print("No bookmarked media found in this database.")
        return
    print(f"{'media_id':>8}  {'#bookmarks':>10}  filename")
    for media_id, filename, n in rows:
        print(f"{media_id:>8}  {n:>10}  {filename}")


def resolve_media_id(cur, args):
    if args.media_id is not None:
        return args.media_id
    if args.filename:
        cur.execute(
            "SELECT id_media, filename FROM Media WHERE filename LIKE ?",
            (f"%{args.filename}%",),
        )
        matches = cur.fetchall()
        if not matches:
            sys.exit(f"No media found matching filename '{args.filename}'")
        if len(matches) > 1:
            print("Multiple matches found, please use --media-id instead:")
            for mid, fn in matches:
                print(f"  {mid}: {fn}")
            sys.exit(1)
        return matches[0][0]
    sys.exit("Must provide --media-id or --filename (or use --list)")


def export_labels(cur, media_id, out_path, skip_keywords):
    cur.execute(
        "SELECT time, name FROM Bookmark WHERE media_id = ? ORDER BY time ASC",
        (media_id,),
    )
    rows = cur.fetchall()
    if not rows:
        sys.exit(f"No bookmarks found for media_id {media_id}")

    skipped = 0
    written = 0
    with open(out_path, "w", encoding="utf-8") as f:
        for time_ms, name in rows:
            label = (name or "").strip()
            if skip_keywords and any(
                kw.lower() in label.lower() for kw in skip_keywords
            ):
                skipped += 1
                continue
            seconds = time_ms / 1000.0
            # Point label: start == end. Audacity accepts this as a single marker.
            f.write(f"{seconds:.6f}\t{seconds:.6f}\t{label}\n")
            written += 1

    print(f"Wrote {written} labels to {out_path}")
    if skipped:
        print(f"Skipped {skipped} bookmarks matching filter keywords: {skip_keywords}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db_path", help="Path to vlc_media.db")
    parser.add_argument("--list", action="store_true", help="List bookmarked media and exit")
    parser.add_argument("--media-id", type=int, help="VLC media_id to export")
    parser.add_argument("--filename", help="Substring match on filename instead of media-id")
    parser.add_argument("-o", "--output", default="labels.txt", help="Output label file path")
    parser.add_argument(
        "--skip",
        nargs="*",
        default=[],
        help="Bookmark labels containing any of these substrings (case-insensitive) "
             "will be excluded, e.g. --skip remove delete 'cut here'",
    )
    args = parser.parse_args()

    conn = sqlite3.connect(args.db_path)
    cur = conn.cursor()

    if args.list:
        list_bookmarked_media(cur)
        return

    media_id = resolve_media_id(cur, args)
    export_labels(cur, media_id, args.output, args.skip)


if __name__ == "__main__":
    main()
