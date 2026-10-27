# DaVinci Resolve helpers

Small scripts that live outside the main archive pipeline.

## replace_mp4_with_mkv.py

Bulk-replace Media Pool clips that are linked to `.mp4` files with the matching `.mkv` files (same base name, same directory).

Useful when someone imported the wrong container versions into Resolve and the timeline is now pointing at the .mp4s instead of the .mkv masters.

### What it does

- Looks at every clip in the **current Media Pool folder**.
- If the File Path ends in `.mp4` (case-insensitive) **and** a sibling `.mkv` / `.MKV` exists, it calls `MediaPoolItem.ReplaceClip()`.
- Timeline edits, grades, Fusion nodes, markers, etc. stay exactly where they are — only the underlying media path changes.
- Leaves everything else alone.

### How to use

1. **Backup the project** (File → Export Project or just copy the .drp / database). This is not easily undoable.
2. Open the project in DaVinci Resolve.
3. In the Media Pool, click into the bin that contains the bad clips (the script works on the *current* folder).
4. Install the script somewhere Resolve can see it, for example:

   ```text
   # Linux (typical Studio / free install)
   ~/.local/share/DaVinciResolve/Fusion/Scripts/Utility/
   # or the system location
   /opt/resolve/Fusion/Scripts/Utility/
   ```

   Then restart Resolve (or reload scripts).

5. Run it:
   - Workspace → Scripts → Utility → **replace_mp4_with_mkv**
   - or paste it into the Console and execute.

### Notes

- The .mkv must live in the **same folder** as the .mp4 and have the same base name (`Shot_01.mp4` ↔ `Shot_01.mkv`).
- If your masters are in a different folder, edit the path logic in the script before running.
- Works with Resolve’s built-in Python (no extra modules required beyond the Resolve API).
- Check the console output for OK / MISSING / FAIL lines.

### Manual alternative (one clip at a time)

Right-click the clip in the Media Pool → **Clip Operations → Replace Selected Clip…** → pick the .mkv.
