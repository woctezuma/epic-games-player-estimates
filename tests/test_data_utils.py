import json

from src.data_utils import load_achievements, load_game_ratings, load_sandbox_ids_dict


def write_json(tmp_path, name, data):
    data_folder = tmp_path / 'data'
    data_folder.mkdir(exist_ok=True)
    (data_folder / name).write_text(json.dumps(data), encoding='utf8')


def test_load_achievements(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    expected = {'sandbox': {'totalAchievements': 35}}
    write_json(tmp_path, 'achievements.json', expected)
    assert load_achievements() == expected


def test_load_game_ratings(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    expected = {'sandbox': {'averageRating': 4.82, 'ratingCount': 152}}
    write_json(tmp_path, 'game_ratings.json', expected)
    assert load_game_ratings() == expected


def test_load_sandbox_ids_dict(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    expected = {'grime': '3bb4afc31dd241c787bad056e9b8dbf9'}
    write_json(tmp_path, 'sandbox_ids.json', expected)
    assert load_sandbox_ids_dict() == expected
