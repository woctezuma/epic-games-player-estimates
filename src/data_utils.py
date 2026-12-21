from pathlib import Path

from src.json_utils import load_json

DATA_FOLDER = Path(__file__).resolve().parent.parent / 'data'
ACHIEVEMENT_FNAME = 'achievements.json'
GAME_RATING_FNAME = 'game_ratings.json'
SANDBOX_IDS_FNAME = 'sandbox_ids.json'


def load_achievements(data_folder=DATA_FOLDER):
    return load_json(data_folder / ACHIEVEMENT_FNAME)


def load_game_ratings(data_folder=DATA_FOLDER):
    return load_json(data_folder / GAME_RATING_FNAME)


def load_sandbox_ids_dict(data_folder=DATA_FOLDER):
    return load_json(data_folder / SANDBOX_IDS_FNAME)
