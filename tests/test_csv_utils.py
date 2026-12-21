import csv
import io

from src.csv_utils import export_to_csv, to_csv_row, write_as_csv_row


def test_to_csv_row():
    assert to_csv_row(['fall-guys', 24079088, 0.1]) == 'fall-guys,24079088,0.1'
    assert to_csv_row([None]) == 'None'


def test_to_csv_row_quotes_special_characters():
    values = ['slug, with comma', 'say "hello"', 'line 1\nline 2']
    row = to_csv_row(values)
    assert list(csv.reader(io.StringIO(row))) == [values]


def test_to_csv_row_empty():
    assert to_csv_row([]) == ''


def test_write_as_csv_row(tmp_path):
    fname = tmp_path / 'out.csv'
    with open(fname, 'w', encoding='utf8') as f:
        write_as_csv_row(['a', 1], f)
        write_as_csv_row([], f)
    assert fname.read_text(encoding='utf8') == 'a,1\n'


def test_export_to_csv(tmp_path):
    fname = tmp_path / 'out.csv'
    data = [
        {'slug': 'fall-guys', 'players': 24079088},
        {'slug': 'rocket-league', 'players': 19011673},
    ]
    export_to_csv(data, fname, headers=['Game slug', '#players'], fields=['slug', 'players'])
    with open(fname, newline='', encoding='utf8') as f:
        rows = list(csv.reader(f))
    assert rows == [
        ['Game slug', '#players'],
        ['fall-guys', '24079088'],
        ['rocket-league', '19011673'],
    ]


def test_export_to_csv_without_headers(tmp_path):
    fname = tmp_path / 'out.csv'
    export_to_csv([{'a': 1}], fname, fields=['a'])
    assert fname.read_text(encoding='utf8') == '1\n'


def test_export_to_csv_defaults_are_not_shared(tmp_path):
    fname = tmp_path / 'out.csv'
    export_to_csv([], fname)
    export_to_csv([{'a': 1}], fname, fields=['a'])
    assert fname.read_text(encoding='utf8') == '1\n'
