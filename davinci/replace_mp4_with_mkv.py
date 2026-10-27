#!/usr/bin/env python3
"""
DaVinci Resolve — replace .mp4 Media Pool clips with matching .mkv files.

Someone imported the wrong container versions. This swaps the underlying
file path from .mp4 to the sibling .mkv (same base name, same folder)
while leaving all timeline cuts, grades, Fusion nodes, etc. untouched.

Usage (from inside Resolve):
  1. Open the project.
  2. In the Media Pool, select the bin that contains the bad clips
     (or leave the current folder as the one you want).
  3. Workspace → Scripts → Utility → (or wherever you installed this) →
     replace_mp4_with_mkv
     — or run it from the Console.

The script only touches clips whose File Path ends in .mp4 (case-insensitive)
and where a matching .mkv exists on disk. Everything else is left alone.

Backup the project first. This is not reversible without another replace
or a project restore.
"""

import os
import sys

try:
    import DaVinciResolveScript as dvr
except ImportError:
    print("ERROR: DaVinciResolveScript module not found.")
    print("Make sure Resolve is running and the script is launched from inside it,")
    print("or that RESOLVE_SCRIPT_API / PYTHONPATH are set correctly.")
    sys.exit(1)


def main():
    resolve = dvr.scriptapp("Resolve")
    if not resolve:
        print("ERROR: Could not connect to Resolve. Is it running?")
        return

    pm = resolve.GetProjectManager()
    project = pm.GetCurrentProject()
    if not project:
        print("ERROR: No project open.")
        return

    media_pool = project.GetMediaPool()
    folder = media_pool.GetCurrentFolder()
    if not folder:
        print("ERROR: No current Media Pool folder.")
        return

    clips = folder.GetClipList()
    if not clips:
        print("No clips in the current folder.")
        return

    replaced = 0
    skipped = 0
    missing = 0
    failed = 0

    print(f"Scanning {len(clips)} clips in '{folder.GetName()}'...")

    for clip in clips:
        props = clip.GetClipProperty()
        path = props.get("File Path", "") or ""
        if not path.lower().endswith(".mp4"):
            skipped += 1
            continue

        # Preserve original case of the extension if possible, but prefer .mkv
        base = path[:-4]
        candidates = [
            base + ".mkv",
            base + ".MKV",
            base + ".Mkv",
        ]
        mkv_path = None
        for c in candidates:
            if os.path.exists(c):
                mkv_path = c
                break

        if not mkv_path:
            print(f"  MISSING: {os.path.basename(path)} (no matching .mkv)")
            missing += 1
            continue

        ok = clip.ReplaceClip(mkv_path)
        if ok:
            print(f"  OK: {os.path.basename(path)} → {os.path.basename(mkv_path)}")
            replaced += 1
        else:
            print(f"  FAIL: {os.path.basename(path)}")
            failed += 1

    print()
    print(f"Done. Replaced: {replaced} | Missing MKV: {missing} | Failed: {failed} | Skipped (not .mp4): {skipped}")


if __name__ == "__main__":
    main()
