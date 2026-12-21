import math

from src.achievement_filters import get_base_achievement_set, list_all_unlock_percentages


def estimate_player_count(num_completed, completionist_percent):
    if num_completed < 0 or completionist_percent <= 0:
        return None
    return round(num_completed / (completionist_percent / 100))


def compute_rating_statistics(game_rating_data):
    entries = list(game_rating_data.values())
    if not entries:
        return 0.0, 0.0
    mean_rating = sum(e['averageRating'] for e in entries) / len(entries)
    mean_count = sum(e['ratingCount'] for e in entries) / len(entries)
    return mean_rating, mean_count


def compute_bayes_rating(average_rating, rating_count, mean_rating, mean_count):
    denominator = rating_count + mean_count
    if denominator <= 0:
        return None
    return (rating_count * average_rating + mean_count * mean_rating) / denominator


def pearson_correlation(xs, ys):
    if len(xs) != len(ys):
        raise ValueError('xs and ys must have the same length')
    n = len(xs)
    if n < 2:
        return None
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    covariance = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    variance_x = sum((x - mean_x) ** 2 for x in xs)
    variance_y = sum((y - mean_y) ** 2 for y in ys)
    if variance_x == 0 or variance_y == 0:
        return None
    return covariance / (variance_x * variance_y) ** 0.5


def rank_values(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        average_rank = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = average_rank
        i = j + 1
    return ranks


def spearman_correlation(xs, ys):
    return pearson_correlation(rank_values(xs), rank_values(ys))


def fisher_z_confidence_interval(correlation, sample_size):
    if correlation is None or sample_size <= 3 or abs(correlation) >= 1:
        return None
    z_score = math.atanh(correlation)
    margin = 1.959963984540054 / math.sqrt(sample_size - 3)
    return math.tanh(z_score - margin), math.tanh(z_score + margin)


ACHIEVEMENT_COUNT_BUCKETS = [('0-29', 0, 30), ('30-59', 30, 60), ('60+', 60, None)]


def correlation_groups(rows, buckets=ACHIEVEMENT_COUNT_BUCKETS):
    groups = []
    for label, lower, upper in buckets:
        group_rows = [
            row
            for row in rows
            if row['estimated_players'] is not None
            and row['bayes_rating'] is not None
            and row['num_achievements'] is not None
            and lower <= row['num_achievements']
            and (upper is None or row['num_achievements'] < upper)
        ]
        bayes_ratings = [row['bayes_rating'] for row in group_rows]
        estimated_players = [row['estimated_players'] for row in group_rows]
        groups.append(
            {
                'label': label,
                'sample_size': len(group_rows),
                'pearson': pearson_correlation(bayes_ratings, estimated_players),
                'spearman': spearman_correlation(bayes_ratings, estimated_players),
            }
        )
    return groups


def build_player_estimate_rows(achievement_data, game_rating_data, slug_by_sandbox):
    mean_rating, mean_count = compute_rating_statistics(game_rating_data)
    rows = []
    for sandbox_id, product_data in achievement_data.items():
        rating_data = game_rating_data.get(sandbox_id)
        if rating_data is None:
            continue
        base_set = get_base_achievement_set(product_data)
        if base_set is None:
            continue
        num_completed = base_set['numCompleted']
        completionist_percent = product_data['platinumRarity']['percent']
        rarity_list = list_all_unlock_percentages(product_data)
        bayes_rating = compute_bayes_rating(
            rating_data['averageRating'],
            rating_data['ratingCount'],
            mean_rating,
            mean_count,
        )
        rows.append(
            {
                'slug': slug_by_sandbox.get(sandbox_id, sandbox_id),
                'average_rating': rating_data['averageRating'],
                'rating_count': rating_data['ratingCount'],
                'bayes_rating': round(bayes_rating, 2) if bayes_rating is not None else None,
                'num_players': base_set['numProgressed'],
                'num_completed': num_completed,
                'completionist_percent': completionist_percent,
                'estimated_players': estimate_player_count(num_completed, completionist_percent),
                'num_achievements': product_data['totalAchievements'],
                'max_rarity': max(rarity_list) if rarity_list else None,
                'total_xp': product_data['totalProductXP'],
            }
        )
    return rows
