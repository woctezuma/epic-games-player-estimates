# Epic Games Player Estimates

This repository contains Python code to correlate the numbers of players and ratings on the Epic Games store (EGS).

![Illustration cover][img-cover]

## Requirements

-   Install the latest version of [Python 3.X][python-download-url].
-   Install the required packages:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

The pipeline removes products with broken achievements, keeps the products present in both the achievements and the ratings datasets, and estimates the number of players of each game.

It writes `data/player_estimates.csv` and prints the Pearson and Spearman correlations between the Bayes rating and the estimated number of players.

## Methodology

-   **Player estimate**: the EOS overlay exposes, for each achievement set, the number of players who progressed (`numProgressed`) and the number of completionists (`numCompleted`), as well as the platinum rarity (`platinumRarity.percent`), i.e. the percentage of players who unlocked every achievement. The number of players is estimated as:

    ```text
    estimated players = numCompleted / (platinumRarity.percent / 100)
    ```

    The estimate is `N/A` when the platinum rarity is zero or when the data is invalid (e.g. negative values).

-   **Bayes rating**: a Bayesian average of the Epic Games rating, which makes games with very different numbers of raters comparable:

    ```text
    Bayes rating = (ratingCount * averageRating + m * C) / (ratingCount + m)
    ```

    where `C` is the mean average rating and `m` is the mean number of raters, both computed over all the games in `data/game_ratings.json`.

## Data

### Input files

-   `data/achievements.json`: dictionary keyed by sandbox ID. Each entry contains `productId`, `sandboxId`, `totalAchievements`, `totalProductXP`, `achievementSets` (with `isBase`, `numProgressed`, `numCompleted`, `totalAchievements`, `totalXP`), `platinumRarity` (with `percent`) and the list of `achievements` (each with its `rarity.percent`).
-   `data/game_ratings.json`: dictionary keyed by sandbox ID. Each entry contains `averageRating`, `ratingCount` and `pollResult`.
-   `data/sandbox_ids.json`: dictionary mapping a game slug (e.g. `fall-guys`) to its sandbox ID.

### Output files

-   `data/player_estimates.csv`: one row per game, sorted by estimated number of players (descending). Columns: Game slug, Epic Games rating, Number of raters, Bayes rating, #players (via EOS overlay), #completionists, % of completionists, #players (estimate), #achievements, Max % for an achievement, Total XP. Missing values are written as `N/A`.
-   `data/achievements.csv` and `data/game_ratings.csv`: precomputed snapshots of the input files above; the pipeline does not overwrite them.

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

Continuous integration runs the linter, the formatting check and the tests on every push and pull request (see `.github/workflows/ci.yml`).

## References

- [`woctezuma/epic-games-tracker`][epic-games-tracker]
- [`woctezuma/epic-games-ratings`][epic-games-ratings]
- [`woctezuma/epic-games-achievements`][epic-games-achievements]

<!-- Definitions -->

[img-cover]: <https://github.com/woctezuma/epic-games-player-estimates/wiki/img/cover.png>
[python-download-url]: <https://www.python.org/downloads/>
[epic-games-ratings]: <https://github.com/woctezuma/epic-games-ratings>
[epic-games-achievements]: <https://github.com/woctezuma/epic-games-achievements>
[epic-games-tracker]: <https://github.com/woctezuma/epic-games-tracker>
