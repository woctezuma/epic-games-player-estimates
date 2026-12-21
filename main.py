from pathlib import Path

from src.csv_utils import export_to_csv
from src.data_filters import intersect_sandbox_ids, remove_broken_achievements
from src.data_utils import load_achievements, load_game_ratings, load_sandbox_ids_dict
from src.estimates import (
    build_player_estimate_rows,
    fisher_z_confidence_interval,
    pearson_correlation,
    spearman_correlation,
)

OUTPUT_FNAME = Path(__file__).resolve().parent / 'data' / 'player_estimates.csv'

CSV_HEADERS = [
    'Game slug',
    'Epic Games rating',
    'Number of raters',
    'Bayes rating',
    '#players (via EOS overlay)',
    '#completionists',
    '% of completionists',
    '#players (estimate)',
    '#achievements',
    'Max % for an achievement',
    'Total XP',
]

CSV_FIELDS = [
    'slug',
    'average_rating',
    'rating_count',
    'bayes_rating',
    'num_players',
    'num_completed',
    'completionist_percent',
    'estimated_players',
    'num_achievements',
    'max_rarity',
    'total_xp',
]


def format_correlation(correlation, sample_size):
    value = 'N/A' if correlation is None else f'{correlation:.3f}'
    interval = fisher_z_confidence_interval(correlation, sample_size)
    if interval is None:
        return f'{value} (n = {sample_size})'
    lower, upper = interval
    return f'{value} (95% CI [{lower:.3f}, {upper:.3f}]; n = {sample_size})'


def main(output_fname=OUTPUT_FNAME, verbose=True):
    achievement_data = load_achievements()
    game_rating_data = load_game_ratings()
    sandbox_ids_dict = load_sandbox_ids_dict()
    slug_by_sandbox = {sandbox_id: slug for slug, sandbox_id in sandbox_ids_dict.items()}

    achievement_data = remove_broken_achievements(achievement_data, verbose=verbose)
    achievement_data = intersect_sandbox_ids(achievement_data, game_rating_data, verbose=verbose)

    rows = build_player_estimate_rows(achievement_data, game_rating_data, slug_by_sandbox)

    def sort_key(row):
        estimate = row['estimated_players']
        return estimate if estimate is not None else -1

    rows.sort(key=sort_key, reverse=True)

    csv_rows = [
        {key: 'N/A' if value is None else value for key, value in row.items()} for row in rows
    ]
    export_to_csv(csv_rows, output_fname, headers=CSV_HEADERS, fields=CSV_FIELDS)

    estimable_rows = [row for row in rows if row['estimated_players'] is not None]
    correlation_rows = [row for row in estimable_rows if row['bayes_rating'] is not None]
    bayes_ratings = [row['bayes_rating'] for row in correlation_rows]
    estimated_players = [row['estimated_players'] for row in correlation_rows]

    if verbose:
        print(f'#products = {len(rows)} written to {output_fname}')
        print(f'#products with a player estimate = {len(estimable_rows)}')
        pearson = pearson_correlation(bayes_ratings, estimated_players)
        spearman = spearman_correlation(bayes_ratings, estimated_players)
        print(
            'Pearson correlation (Bayes rating vs. estimated players) = '
            f'{format_correlation(pearson, len(correlation_rows))}'
        )
        print(
            'Spearman correlation (Bayes rating vs. estimated players) = '
            f'{format_correlation(spearman, len(correlation_rows))}'
        )

    return rows


if __name__ == '__main__':
    main()
