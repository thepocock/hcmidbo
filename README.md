# Unicode Grid Decoder

A published Google Doc contains a table of Unicode characters and their x and y coordinates. The challenge is to reconstruct a hidden message from those rows. Placing each character at its assigned position and filling the gaps with spaces reveals letters that can be read in the terminal.

The Python script streams the document over HTTP, parses the HTML table as it arrives, and stores the characters in a temporary SQLite database keyed by coordinate. An indexed query retrieves the selected region in display order, reading each row from left to right and the grid from top to bottom.

Storing only occupied coordinates keeps a sparse grid compact even when characters are far apart. The decoder generates the intervening spaces as it prints, so it can display a small window into a much larger grid without constructing the entire grid in memory.

## Running the Decoder

The script requires Python 3 and the `requests` package. To install the dependency, run `python3 -m pip install requests`.

At the bottom of `decode.py`, replace the empty string in the `decode_input(...)` call with the published Google Doc URL. The source table must contain three columns in this order: x coordinate, character, and y coordinate.

By default, the script displays a window 120 columns wide and 40 rows high, starting at (0, 0) in the lower-left corner. Adjust `width`, `height`, `start_x`, and `start_y` in the same call to change the region displayed.

From the directory containing the script, run:

```bash
python3 decode.py
```
