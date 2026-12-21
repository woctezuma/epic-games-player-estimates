from src.achievement_filters import has_valid_achievements, list_all_unlock_percentages


def make_product(percents):
    return {
        'achievementSets': [
            {'isBase': True, 'numProgressed': 10, 'numCompleted': 1},
        ],
        'achievements': [{'achievement': {'rarity': {'percent': percent}}} for percent in percents],
    }


def test_list_all_unlock_percentages():
    product = make_product([0.5, 12.3, 91])
    assert list_all_unlock_percentages(product) == [0.5, 12.3, 91]


def test_list_all_unlock_percentages_empty():
    assert list_all_unlock_percentages(make_product([])) == []


def test_has_valid_achievements_with_positive_rarity():
    assert has_valid_achievements(make_product([0, 0.1]))


def test_has_valid_achievements_with_only_zero_rarity():
    assert not has_valid_achievements(make_product([0, 0]))


def test_has_valid_achievements_with_no_achievements():
    assert not has_valid_achievements(make_product([]))


def test_has_valid_achievements_with_no_achievement_sets():
    product = make_product([0.5])
    product['achievementSets'] = []
    assert not has_valid_achievements(product)


def test_has_valid_achievements_with_incomplete_achievement_set():
    product = make_product([0.5])
    del product['achievementSets'][0]['numCompleted']
    assert not has_valid_achievements(product)


def test_has_valid_achievements_with_malformed_data():
    assert not has_valid_achievements({})
