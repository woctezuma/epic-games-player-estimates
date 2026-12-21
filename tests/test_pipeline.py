import csv

from main import CSV_HEADERS, format_correlation, main


def test_format_correlation_includes_interval_and_sample_size():
    formatted = format_correlation(0.5, 100)
    assert formatted.startswith('0.500 (95% CI [')
    assert formatted.endswith(']; n = 100)')


def test_main_pipeline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output_fname = tmp_path / 'player_estimates.csv'

    rows = main(output_fname=output_fname, verbose=False)

    assert len(rows) > 0
    estimable_rows = [row for row in rows if row['estimated_players'] is not None]
    assert 0 < len(estimable_rows) < len(rows)

    estimates = [row['estimated_players'] for row in rows]
    assert estimates == sorted(
        estimates, key=lambda estimate: estimate if estimate is not None else -1, reverse=True
    )

    for row in estimable_rows:
        expected = round(row['num_completed'] / (row['completionist_percent'] / 100))
        assert row['estimated_players'] == expected

    with open(output_fname, newline='', encoding='utf8') as f:
        csv_rows = list(csv.reader(f))
    assert csv_rows[0] == CSV_HEADERS
    assert len(csv_rows) == len(rows) + 1


def test_main_pipeline_spot_check(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output_fname = tmp_path / 'player_estimates.csv'

    rows = main(output_fname=output_fname, verbose=False)

    row_by_slug = {row['slug']: row for row in rows}
    fall_guys = row_by_slug['fall-guys']
    assert fall_guys['num_players'] == 24079088
    assert fall_guys['num_completed'] == 24293
    assert fall_guys['estimated_players'] == 24293000


def test_main_pipeline_handles_empty_input(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr('main.load_achievements', lambda: {})
    monkeypatch.setattr('main.load_game_ratings', lambda: {})
    monkeypatch.setattr('main.load_sandbox_ids_dict', lambda: {})

    rows = main(output_fname=tmp_path / 'empty.csv', verbose=True)

    assert rows == []
    output = capsys.readouterr().out
    assert '#products with a player estimate = 0' in output
    assert 'Pearson correlation (Bayes rating vs. estimated players) = N/A (n = 0)' in output
    assert 'Spearman correlation (Bayes rating vs. estimated players) = N/A (n = 0)' in output
