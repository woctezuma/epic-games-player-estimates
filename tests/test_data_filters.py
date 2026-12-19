from src.data_filters import intersect_sandbox_ids, remove_broken_achievements


def make_product(percents):
    return {
        'achievements': [{'achievement': {'rarity': {'percent': percent}}} for percent in percents]
    }


def test_remove_broken_achievements():
    data = {
        'valid': make_product([0.5]),
        'zero-rarity': make_product([0]),
        'empty': make_product([]),
    }
    filtered = remove_broken_achievements(data, verbose=False)
    assert filtered == {'valid': data['valid']}


def test_remove_broken_achievements_keeps_input_untouched():
    data = {'valid': make_product([0.5]), 'broken': make_product([0])}
    remove_broken_achievements(data, verbose=False)
    assert sorted(data) == ['broken', 'valid']


def test_intersect_sandbox_ids():
    achievements = {
        'a': make_product([0.5]),
        'b': make_product([0.5]),
        'c': make_product([0.5]),
    }
    ratings = {'a': {}, 'c': {}}
    filtered = intersect_sandbox_ids(achievements, ratings, verbose=False)
    assert sorted(filtered) == ['a', 'c']


def test_intersect_sandbox_ids_with_no_match():
    achievements = {'a': make_product([0.5])}
    assert intersect_sandbox_ids(achievements, {}, verbose=False) == {}
