import json

from src.json_utils import load_json, save_json


def test_save_and_load_json_roundtrip(tmp_path):
    fname = tmp_path / 'data.json'
    data = {'b': 1, 'a': [1, 2, 3]}
    save_json(data, fname)
    assert load_json(fname) == data


def test_save_json_prettify(tmp_path):
    fname = tmp_path / 'data.json'
    data = {'b': 1, 'a': 2}
    save_json(data, fname, prettify=True)
    assert fname.read_text(encoding='utf8') == json.dumps(data, indent=4, sort_keys=True)


def test_save_json_compact(tmp_path):
    fname = tmp_path / 'data.json'
    save_json({'a': 1}, fname, prettify=False)
    assert fname.read_text(encoding='utf8') == '{"a": 1}'
