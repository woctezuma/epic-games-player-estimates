from src.achievement_filters import get_invalid_achievement_reason


def remove_broken_achievements(achievement_data, verbose=True):
    if verbose:
        print(f'#products = {len(achievement_data)} with achievements')

    filtered_data = {}
    exclusion_counts = {}
    for sandbox_id, product_data in achievement_data.items():
        reason = get_invalid_achievement_reason(product_data)
        if reason is None:
            filtered_data[sandbox_id] = product_data
        else:
            exclusion_counts[reason] = exclusion_counts.get(reason, 0) + 1

    if verbose:
        print(f'#products = {len(filtered_data)} with functional achievements')
        for reason, count in sorted(exclusion_counts.items()):
            print(f'#products excluded ({reason}) = {count}')

    return filtered_data


def intersect_sandbox_ids(achievement_data, game_rating_data, verbose=True):
    filtered_data = {k: v for k, v in achievement_data.items() if k in game_rating_data}
    if verbose:
        print(f'#products = {len(filtered_data)} after intersection with ratings')

    return filtered_data
