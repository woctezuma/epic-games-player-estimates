import pytest

from src.estimates import (
    build_player_estimate_rows,
    compute_bayes_rating,
    compute_rating_statistics,
    correlation_groups,
    estimate_player_count,
    fisher_z_confidence_interval,
    get_base_achievement_set,
    pearson_correlation,
    rank_values,
    spearman_correlation,
)


def make_product(num_progressed, num_completed, platinum_percent, rarity_percents):
    return {
        'totalAchievements': len(rarity_percents),
        'totalProductXP': 1000,
        'platinumRarity': {'percent': platinum_percent},
        'achievementSets': [
            {'isBase': True, 'numProgressed': num_progressed, 'numCompleted': num_completed}
        ],
        'achievements': [
            {'achievement': {'rarity': {'percent': percent}}} for percent in rarity_percents
        ],
    }


def test_get_base_achievement_set_prefers_base():
    product = {
        'achievementSets': [
            {'isBase': False, 'numCompleted': 1},
            {'isBase': True, 'numCompleted': 2},
        ]
    }
    assert get_base_achievement_set(product)['numCompleted'] == 2


def test_get_base_achievement_set_falls_back_to_first():
    product = {'achievementSets': [{'isBase': False, 'numCompleted': 1}]}
    assert get_base_achievement_set(product)['numCompleted'] == 1


def test_get_base_achievement_set_with_no_sets():
    assert get_base_achievement_set({'achievementSets': []}) is None


def test_estimate_player_count():
    assert estimate_player_count(24293, 0.1) == 24293000
    assert estimate_player_count(831, 0.1) == 831000


def test_estimate_player_count_without_completionists():
    assert estimate_player_count(0, 0) is None
    assert estimate_player_count(10, 0) is None


def test_estimate_player_count_with_invalid_data():
    assert estimate_player_count(-29, -0.9) is None
    assert estimate_player_count(-29, 0.9) is None


def test_compute_rating_statistics():
    data = {
        'a': {'averageRating': 4.0, 'ratingCount': 100},
        'b': {'averageRating': 5.0, 'ratingCount': 300},
    }
    mean_rating, mean_count = compute_rating_statistics(data)
    assert mean_rating == 4.5
    assert mean_count == 200


def test_compute_rating_statistics_with_empty_input():
    assert compute_rating_statistics({}) == (0.0, 0.0)


def test_compute_bayes_rating():
    bayes = compute_bayes_rating(4.88, 27406, 4.5338, 9771.85)
    assert round(bayes, 2) == 4.79


def test_compute_bayes_rating_without_ratings():
    assert compute_bayes_rating(4.88, 0, 4.5, 100) == 4.5


def test_compute_bayes_rating_with_zero_denominator():
    assert compute_bayes_rating(0, 0, 0, 0) is None


def test_pearson_correlation_perfect_positive():
    assert pearson_correlation([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)


def test_pearson_correlation_perfect_negative():
    assert pearson_correlation([1, 2, 3], [6, 4, 2]) == pytest.approx(-1.0)


def test_pearson_correlation_with_constant_input():
    assert pearson_correlation([1, 1, 1], [1, 2, 3]) is None
    assert pearson_correlation([1, 2, 3], [1, 1, 1]) is None


@pytest.mark.parametrize('correlation', [pearson_correlation, spearman_correlation])
def test_correlation_with_fewer_than_two_values(correlation):
    assert correlation([], []) is None
    assert correlation([1], [2]) is None


@pytest.mark.parametrize('correlation', [pearson_correlation, spearman_correlation])
def test_correlation_with_mismatched_lengths(correlation):
    with pytest.raises(ValueError, match='same length'):
        correlation([1, 2], [1])


def test_rank_values_with_ties():
    assert rank_values([10, 20, 20, 30]) == [1.0, 2.5, 2.5, 4.0]
    assert rank_values([30, 10, 20]) == [3.0, 1.0, 2.0]


def test_spearman_correlation():
    assert spearman_correlation([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0)
    assert spearman_correlation([1, 2, 3], [30, 20, 10]) == pytest.approx(-1.0)


def test_fisher_z_confidence_interval():
    lower, upper = fisher_z_confidence_interval(0.5, 100)
    assert lower == pytest.approx(0.336, abs=0.001)
    assert upper == pytest.approx(0.634, abs=0.001)


@pytest.mark.parametrize(
    ('correlation', 'sample_size'),
    [(None, 100), (0.5, 3), (1.0, 100), (-1.0, 100)],
)
def test_fisher_z_confidence_interval_when_undefined(correlation, sample_size):
    assert fisher_z_confidence_interval(correlation, sample_size) is None


def test_build_player_estimate_rows():
    achievements = {'sandbox-a': make_product(1000, 10, 1.0, [50, 1.0])}
    ratings = {'sandbox-a': {'averageRating': 4.5, 'ratingCount': 100}}
    rows = build_player_estimate_rows(achievements, ratings, {'sandbox-a': 'game-a'})
    assert len(rows) == 1
    row = rows[0]
    assert row['slug'] == 'game-a'
    assert row['average_rating'] == 4.5
    assert row['rating_count'] == 100
    assert row['bayes_rating'] == 4.5
    assert row['num_players'] == 1000
    assert row['num_completed'] == 10
    assert row['completionist_percent'] == 1.0
    assert row['estimated_players'] == 1000
    assert row['num_achievements'] == 2
    assert row['max_rarity'] == 50
    assert row['total_xp'] == 1000


def test_build_player_estimate_rows_without_estimate():
    achievements = {'sandbox-a': make_product(1000, 0, 0, [50])}
    ratings = {'sandbox-a': {'averageRating': 4.5, 'ratingCount': 100}}
    rows = build_player_estimate_rows(achievements, ratings, {'sandbox-a': 'game-a'})
    assert rows[0]['estimated_players'] is None


def test_build_player_estimate_rows_skips_missing_ratings():
    achievements = {'sandbox-a': make_product(1000, 10, 1.0, [50])}
    assert build_player_estimate_rows(achievements, {}, {'sandbox-a': 'game-a'}) == []


def test_build_player_estimate_rows_uses_sandbox_id_as_fallback_slug():
    achievements = {'sandbox-a': make_product(1000, 10, 1.0, [50])}
    ratings = {'sandbox-a': {'averageRating': 4.5, 'ratingCount': 100}}
    rows = build_player_estimate_rows(achievements, ratings, {})
    assert rows[0]['slug'] == 'sandbox-a'


def test_build_player_estimate_rows_with_zero_bayes_denominator():
    achievements = {'sandbox-a': make_product(1000, 10, 1.0, [50])}
    ratings = {'sandbox-a': {'averageRating': 0, 'ratingCount': 0}}
    rows = build_player_estimate_rows(achievements, ratings, {})
    assert rows[0]['bayes_rating'] is None


def test_build_player_estimate_rows_skips_empty_achievement_sets():
    product = make_product(1000, 10, 1.0, [50])
    product['achievementSets'] = []
    achievements = {'sandbox-a': product}
    ratings = {'sandbox-a': {'averageRating': 4.5, 'ratingCount': 100}}
    assert build_player_estimate_rows(achievements, ratings, {}) == []


def make_row(num_achievements, bayes_rating, estimated_players):
    return {
        'num_achievements': num_achievements,
        'bayes_rating': bayes_rating,
        'estimated_players': estimated_players,
    }


def test_correlation_groups_bucket_rows_by_achievement_count():
    rows = [
        make_row(10, 4.0, 1000),
        make_row(29, 4.5, 2000),
        make_row(30, 3.0, 3000),
        make_row(59, 3.5, 4000),
        make_row(60, 5.0, 5000),
        make_row(122, 2.5, 6000),
    ]
    groups = correlation_groups(rows)
    assert [group['label'] for group in groups] == ['0-29', '30-59', '60+']
    assert [group['sample_size'] for group in groups] == [2, 2, 2]


def test_correlation_groups_perfect_correlation():
    rows = [
        make_row(10, 1.0, 100),
        make_row(20, 2.0, 200),
        make_row(30, 3.0, 300),
        make_row(40, 4.0, 400),
    ]
    groups = correlation_groups(rows, buckets=[('all', 0, None)])
    assert groups[0]['sample_size'] == 4
    assert groups[0]['pearson'] == pytest.approx(1.0)
    assert groups[0]['spearman'] == pytest.approx(1.0)


def test_correlation_groups_skips_incomplete_rows():
    rows = [
        make_row(10, 4.0, 1000),
        make_row(None, 4.0, 1000),
        make_row(20, None, 1000),
        make_row(30, 4.0, None),
    ]
    groups = correlation_groups(rows)
    assert [group['sample_size'] for group in groups] == [1, 0, 0]
    assert groups[0]['pearson'] is None
    assert groups[1]['pearson'] is None
    assert groups[1]['spearman'] is None


def test_correlation_groups_with_no_rows():
    groups = correlation_groups([])
    assert [group['sample_size'] for group in groups] == [0, 0, 0]
    assert all(group['pearson'] is None for group in groups)
