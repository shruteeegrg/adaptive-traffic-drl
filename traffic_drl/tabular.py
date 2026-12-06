"""Reading spreadsheets: traffic per part of the day, and counts taken after a change.

Officials keep numbers in Excel, so both of these accept what Excel produces: a .xlsx file, a CSV or TSV file, or text
pasted from a sheet. Everything here is plain Python (no spreadsheet library) and is strict: a row that cannot be read
is reported with its line number and nothing is guessed.

Traffic table, one row per part of the day (header row required, any order, any capitalisation):

    part of the day | hours (optional) | east | north | west | south

Counts table, either of

    part of the day | before | after [| vehicles per hour after]     one count per cell, one pair per row
    part of the day | when | count                                   when is "before" or "after"
"""

import csv
import io
import re
import xml.etree.ElementTree as ET
import zipfile

MAX_BYTES = 2_000_000          # a count sheet is tiny; anything bigger is not one
MAX_UNZIPPED = 10_000_000
MAX_ROWS = 5000

APPROACHES = ("east", "north", "west", "south")
NAME_WORDS = ("part of the day", "part", "period", "label", "name", "time of day")
HOURS_WORDS = ("hours", "time", "times")
BEFORE_WORDS = ("before", "before the change", "counts before")
AFTER_WORDS = ("after", "after the change", "counts after")
VPH_WORDS = ("vehicles per hour after", "vehicles/hour after", "vph after", "vehicles per hour")
WHEN_WORDS = ("when", "before or after", "moment")
COUNT_WORDS = ("count", "counts", "stopped vehicles", "vehicles stopped", "value")


class TableError(ValueError):
    """The sheet cannot be used; the message says which line and what to fix."""


def _norm(text) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower().replace("_", " "))


# ---------------------------------------------------------------------------------------------------- reading files
def _col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def _xlsx_rows(data: bytes) -> list:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise TableError("this file is not a real Excel (.xlsx) file; save it again from Excel, or use CSV")
    if sum(i.file_size for i in z.infolist()) > MAX_UNZIPPED:
        raise TableError("the Excel file is too large to be a count sheet")

    def parse(name):
        raw = z.read(name)
        if b"<!DOCTYPE" in raw[:2000] or b"<!ENTITY" in raw:
            raise TableError("the Excel file contains something that is not allowed")
        return ET.fromstring(raw)

    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in parse("xl/sharedStrings.xml").findall("m:si", ns):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    sheets = sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
    if not sheets:
        raise TableError("the Excel file has no sheet")
    rows = []
    for row in parse(sheets[0]).iter("{%s}row" % ns["m"]):
        cells = {}
        for c in row.findall("m:c", ns):
            kind, v = c.get("t"), c.find("m:v", ns)
            if kind == "inlineStr":
                text = "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"]))
            elif v is None or v.text is None:
                text = ""
            elif kind == "s":
                text = shared[int(v.text)]
            else:
                text = v.text
            if text != "":
                cells[_col(c.get("r"))] = text
        rows.append([cells.get(i, "") for i in range(max(cells) + 1)] if cells else [])
        if len(rows) > MAX_ROWS:
            raise TableError("the sheet has too many rows")
    return rows


def read_table(data: bytes, filename: str = "") -> list:
    """Rows (lists of text) from an .xlsx, .csv or .tsv file, or pasted text. Blank rows are dropped."""
    if len(data) > MAX_BYTES:
        raise TableError("the file is too large to be a count sheet")
    if data[:2] == b"PK" or filename.lower().endswith(".xlsx"):
        rows = _xlsx_rows(data)
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
        sample = text[:4000]
        delim = max(",;\t", key=sample.count) if any(d in sample for d in ",;\t") else ","
        rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    rows = [[c.strip() for c in r] for r in rows]
    return [r for r in rows if any(r)]


def _header(rows: list):
    if not rows:
        raise TableError("the sheet is empty")
    return [_norm(c) for c in rows[0]], rows[1:]


def _find(head: list, words: tuple):
    for w in words:
        if w in head:
            return head.index(w)
    return None


def _number(text: str, where: str, whole: bool = False) -> float:
    t = text.replace(",", "").strip() if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", text.strip()) else text.strip()
    try:
        value = float(t)
    except ValueError:
        raise TableError(f"{where}: '{text}' is not a number")
    if value != value or value in (float("inf"), float("-inf")):
        raise TableError(f"{where}: '{text}' is not a number")
    if whole and value != int(value):
        raise TableError(f"{where}: {text} must be a whole number")
    return value


# ---------------------------------------------------------------------------------------------------- traffic table
def parse_traffic(rows: list, max_rate: float = 1500.0, max_parts: int = 8, roads: tuple = APPROACHES) -> list:
    """[{"label", "hours", "rates": {one number per road}}] from the traffic table; `roads` are the roads of the junction
    (east, north, west, south for a four-way junction; east, west, south for a T)."""
    head, body = _header(rows)
    cols = {a: _find(head, (a, f"{a} vehicles per hour", f"{a} veh/h", f"{a} vph")) for a in roads}
    missing = [a for a, i in cols.items() if i is None]
    if missing:
        raise TableError(f"line 1: the heading row needs a column for each road; missing {', '.join(missing)}. "
                         "Use: part of the day, hours, " + ", ".join(roads))
    name_i, hours_i = _find(head, NAME_WORDS), _find(head, HOURS_WORDS)
    if not body:
        raise TableError("the sheet has a heading row but no parts of the day under it")
    if len(body) > max_parts:
        raise TableError(f"the sheet has {len(body)} parts of the day; at most {max_parts} are allowed")
    out = []
    for n, r in enumerate(body, start=2):
        cell = lambda i: r[i] if i is not None and i < len(r) else ""   # noqa: E731
        rates = {}
        for a, i in cols.items():
            text = cell(i)
            if text == "":
                raise TableError(f"line {n}: the {a} cell is empty (type 0 if no vehicles use that road)")
            v = _number(text, f"line {n}, {a}", whole=True)
            if not 0 <= v <= max_rate:
                raise TableError(f"line {n}, {a}: {text} is outside 0 to {max_rate:g} vehicles per hour")
            rates[a] = int(v)
        out.append({"label": cell(name_i) or f"Part {n - 1}", "hours": cell(hours_i), "rates": rates})
    return out


# ---------------------------------------------------------------------------------------------------- counts table
def parse_counts(rows: list, max_count: float = 1000.0) -> dict:
    """{part of the day: {"before": [..], "after": [..], "vph_after": number or None}} from the counts table."""
    head, body = _header(rows)
    name_i = _find(head, NAME_WORDS)
    if name_i is None:
        raise TableError("line 1: the heading row needs a 'part of the day' column")
    before_i, after_i = _find(head, BEFORE_WORDS), _find(head, AFTER_WORDS)
    when_i, count_i = _find(head, WHEN_WORDS), _find(head, COUNT_WORDS)
    vph_i = _find(head, VPH_WORDS)
    if before_i is None and after_i is None and (when_i is None or count_i is None):
        raise TableError("line 1: the heading row needs either 'before' and 'after' columns, or 'when' and 'count' columns")
    out = {}
    for n, r in enumerate(body, start=2):
        cell = lambda i: r[i] if i is not None and i < len(r) else ""   # noqa: E731
        part = cell(name_i)
        if not part:
            raise TableError(f"line {n}: the part of the day is empty")
        slot = out.setdefault(part, {"before": [], "after": [], "vph_after": None})

        def add(side, text):
            if text == "":
                return
            v = _number(text, f"line {n}, {side}")
            if not 0 <= v <= max_count:
                raise TableError(f"line {n}, {side}: a count of {text} is outside 0 to {max_count:g}")
            slot[side].append(v)

        if when_i is not None and count_i is not None and before_i is None and after_i is None:
            when = _norm(cell(when_i))
            if when not in ("before", "after"):
                raise TableError(f"line {n}: 'when' must say before or after, not '{cell(when_i)}'")
            add(when, cell(count_i))
        else:
            add("before", cell(before_i))
            add("after", cell(after_i))
        if vph_i is not None and cell(vph_i) != "":
            slot["vph_after"] = _number(cell(vph_i), f"line {n}, vehicles per hour after")
    if not out:
        raise TableError("the sheet has a heading row but no counts under it")
    return out


# ---------------------------------------------------------------------------------------------------- templates
TRAFFIC_TEMPLATE = ("part of the day,hours,east,north,west,south\n"
                    "Night,22:00-06:00,40,60,40,60\nMorning rush,07:00-10:00,200,400,200,400\n"
                    "Midday,10:00-16:00,150,250,150,250\nEvening rush,16:00-19:00,350,250,350,250\n")
TRAFFIC_TEMPLATE_T = ("part of the day,hours,east,west,south\n"
                      "Night,22:00-06:00,40,40,30\nMorning rush,07:00-10:00,300,280,200\n"
                      "Midday,10:00-16:00,200,200,150\nEvening rush,16:00-19:00,280,320,180\n")
COUNTS_TEMPLATE = ("part of the day,before,after,vehicles per hour after\n"
                   "Morning rush,14,6,1200\nMorning rush,11,8,\nMorning rush,16,5,\nMorning rush,9,7,\nMorning rush,13,6,\n")
