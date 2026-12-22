How to repeat the measurement (Python 3, Windows)

1. pip install opencv-python-headless numpy pillow
2. Open a terminal in this folder.
3. python 1_measure.py out
   Finds the card edges and printed frames in the 1200 dpi scans.
   Prints the border widths and percentages and writes out/m.json.
4. python 2_draw_lines.py out out
   Draws the alignment images into the out folder.

The untouched 1200 dpi scans are in scans/. The files ending in _hq are the ones used in the report.
Step 4 also needs the earlier, lower-resolution front scan (red_mew_front.png). It is not in this repo; ask the seller for it.
The scripts were written by Claude, an AI assistant, at the seller's request.
The left border of the green frame is too faint for 1_measure.py to detect.
Its value (about 151 px, 3.20 mm) comes from separate colour profiles of the same scan.
