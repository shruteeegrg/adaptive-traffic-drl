"""Spreadsheet import: CSV, pasted Excel text and real .xlsx files; strict, line-numbered errors."""
import io
import zipfile

import pytest

from traffic_drl import tabular


def _xlsx(rows, shared=True):
    """A minimal real .xlsx (zip of XML) holding `rows` in the first sheet, text via shared strings or inline."""
    strings, sheet = [], []
    for r, row in enumerate(rows, start=1):
        cells = []
        for c, v in enumerate(row):
            ref = "ABCDEFGH"[c] + str(r)
            if v == "":
                continue
            if isinstance(v, (int, float)):
                cells.append(f'<c r="{ref}"><v>{v}</v></c>')
            elif shared:
                strings.append(v)
                cells.append(f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>')
            else:
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>')
        sheet.append(f'<row r="{r}">{"".join(cells)}</row>')
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {ns}><sheetData>{"".join(sheet)}</sheetData></worksheet>')
        if shared:
            z.writestr("xl/sharedStrings.xml", f'<sst {ns}>' + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>")
    return buf.getvalue()


TRAFFIC = [["Part of the day", "Hours", "East", "North", "West", "South"],
           ["Night", "22:00-06:00", 40, 60, 40, 60], ["Peak", "07:00-10:00", 200, 400, 200, 400]]


def test_traffic_from_csv_tsv_and_semicolons():
    csv_text = "part of the day,hours,east,north,west,south\nNight,22:00-06:00,40,60,40,60\nPeak,,200,400,200,400\n"
    for text in (csv_text, csv_text.replace(",", "\t"), csv_text.replace(",", ";")):
        rows = tabular.parse_traffic(tabular.read_table(text.encode()))
        assert [r["label"] for r in rows] == ["Night", "Peak"] and rows[0]["rates"] == {"east": 40, "north": 60, "west": 40, "south": 60}
        assert rows[0]["hours"] == "22:00-06:00" and rows[1]["hours"] == ""


@pytest.mark.parametrize("shared", [True, False])
def test_traffic_from_a_real_xlsx_file(shared):
    rows = tabular.parse_traffic(tabular.read_table(_xlsx(TRAFFIC, shared), "traffic.xlsx"))
    assert rows[1]["label"] == "Peak" and rows[1]["rates"]["north"] == 400


def test_traffic_columns_may_come_in_any_order_and_numbers_may_have_thousands_separators():
    text = 'south,west,north,east,name\n"1,200",5,6,7,Rush\n'
    (row,) = tabular.parse_traffic(tabular.read_table(text.encode()))
    assert row["rates"] == {"east": 7, "north": 6, "west": 5, "south": 1200} and row["label"] == "Rush"


@pytest.mark.parametrize("text,fragment", [
    ("part,east,north,west\nA,1,2,3\n", "missing south"),
    ("part,east,north,west,south\nA,1,2,,4\n", "line 2: the west cell is empty"),
    ("part,east,north,west,south\nA,1,x,3,4\n", "line 2, north: 'x' is not a number"),
    ("part,east,north,west,south\nA,-5,2,3,4\n", "outside 0 to 1500"),
    ("part,east,north,west,south\nA,12.5,2,3,4\n", "whole number"),
    ("part,east,north,west,south\nA,2000,2,3,4\n", "outside 0 to 1500"),
    ("part,east,north,west,south\n", "no parts of the day"),
])
def test_traffic_errors_name_the_line_and_the_problem(text, fragment):
    with pytest.raises(tabular.TableError, match=fragment):
        tabular.parse_traffic(tabular.read_table(text.encode()))


def test_too_many_parts_of_the_day_are_refused():
    text = "part,east,north,west,south\n" + "".join(f"P{i},1,1,1,1\n" for i in range(9))
    with pytest.raises(tabular.TableError, match="at most 8"):
        tabular.parse_traffic(tabular.read_table(text.encode()))


def test_counts_in_before_after_columns_and_in_long_form():
    wide = "part of the day,before,after,vehicles per hour after\nMorning rush,14,6,1200\nMorning rush,11,8,\nMidday,9,,\n"
    got = tabular.parse_counts(tabular.read_table(wide.encode()))
    assert got["Morning rush"] == {"before": [14, 11], "after": [6, 8], "vph_after": 1200} and got["Midday"]["before"] == [9]
    long = "part of the day,when,count\nMorning rush,Before,14\nMorning rush,after,6\nMorning rush,After,5\n"
    got = tabular.parse_counts(tabular.read_table(long.encode()))
    assert got["Morning rush"] == {"before": [14], "after": [6, 5], "vph_after": None}


@pytest.mark.parametrize("text,fragment", [
    ("part of the day,before\nA,x\n", "line 2, before: 'x' is not a number"),
    ("part of the day,when,count\nA,later,3\n", "must say before or after"),
    ("part of the day,before,after\n,1,2\n", "part of the day is empty"),
    ("part of the day,before,after\nA,-1,2\n", "outside 0 to 1000"),
    ("when,count\nbefore,2\n", "'part of the day' column"),
    ("part of the day,foo\nA,1\n", "either 'before' and 'after'"),
])
def test_counts_errors_name_the_line_and_the_problem(text, fragment):
    with pytest.raises(tabular.TableError, match=fragment):
        tabular.parse_counts(tabular.read_table(text.encode()))


def test_unreadable_or_hostile_files_are_refused():
    with pytest.raises(tabular.TableError, match="not a real Excel"):
        tabular.read_table(b"PK\x03\x04 nonsense", "x.xlsx")
    with pytest.raises(tabular.TableError, match="too large"):
        tabular.read_table(b"a," * (tabular.MAX_BYTES // 2 + 5))
    bomb = io.BytesIO()
    with zipfile.ZipFile(bomb, "w") as z:
        z.writestr("xl/sharedStrings.xml", '<!DOCTYPE x [<!ENTITY a "aaaa">]><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"/>')
        z.writestr("xl/worksheets/sheet1.xml", "<worksheet/>")
    with pytest.raises(tabular.TableError, match="not allowed"):
        tabular.read_table(bomb.getvalue(), "x.xlsx")


def test_the_templates_parse():
    assert len(tabular.parse_traffic(tabular.read_table(tabular.TRAFFIC_TEMPLATE.encode()))) == 4
    assert tabular.parse_counts(tabular.read_table(tabular.COUNTS_TEMPLATE.encode()))["Morning rush"]["vph_after"] == 1200
