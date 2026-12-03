import requests
import sqlite3
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path


class TableReader(HTMLParser):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.cells = []
        self.parts = []
        self.in_row = False
        self.in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cells = []
            self.in_row = True
        elif tag in ("td", "th") and self.in_row:
            self.parts = []
            self.in_cell = True

    def handle_data(self, text):
        if self.in_cell:
            self.parts.append(text)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.in_cell:
            self.cells.append("".join(self.parts).strip())
            self.in_cell = False

        elif tag == "tr" and self.in_row:
            if len(self.cells) == 3:
                x_text, char, y_text = self.cells
                try:
                    x = int(x_text)
                    y = int(y_text)
                    self.db.execute(
                        "INSERT OR REPLACE INTO grid VALUES (?, ?, ?)",
                        (x, y, char)
                    )
                except ValueError:
                    pass
            self.in_row = False


def write_spaces(n):
    chunk = " " * 4096
    while n > 0:
        count = min(n, 4096)
        sys.stdout.write(chunk[:count])
        n -= count


def decode_input(url, width=120, height=40, start_x=0, start_y=0):

    if width <= 0 or height <= 0:
        raise ValueError("Width and height must be positive.")

    end_x = start_x + width - 1
    end_y = start_y + height - 1

    with tempfile.TemporaryDirectory() as folder:
        with sqlite3.connect(str(Path(folder) / "grid.db")) as db:
            db.execute(
                "CREATE TABLE grid "
                "(x INTEGER, y INTEGER, char TEXT, PRIMARY KEY (x, y))"
            )
            db.execute(
                "CREATE INDEX by_row ON grid (y DESC, x ASC)"
            )

            parser = TableReader(db)

            with requests.get(url, stream=True, timeout=30) as response:
                response.raise_for_status()
                response.encoding = "utf-8"

                for chunk in response.iter_content(
                    chunk_size=65536, decode_unicode=True
                ):
                    parser.feed(chunk)

            parser.close()
            db.commit()

            if not db.execute(
                "SELECT 1 FROM grid LIMIT 1"
            ).fetchone():
                raise ValueError("No table data found.")

            rows = iter(db.execute(
                """
                SELECT x, y, char
                FROM grid
                WHERE x BETWEEN ? AND ?
                  AND y BETWEEN ? AND ?
                ORDER BY y DESC, x ASC
                """,
                (start_x, end_x, start_y, end_y)
            ))

            current = next(rows, None)

            for y in range(end_y, start_y - 1, -1):
                x_position = start_x

                while current is not None and current[1] == y:
                    x, _, char = current
                    write_spaces(x - x_position)
                    sys.stdout.write(char)
                    x_position = x + 1
                    current = next(rows, None)

                write_spaces(end_x + 1 - x_position)
                sys.stdout.write("\n")


decode_input(
    "",
    width=120,
    height=40,
    start_x=0,
    start_y=0
)
