def list_all_unlock_percentages(achievement_data):
    return [e['achievement']['rarity']['percent'] for e in achievement_data['achievements']]


def get_base_achievement_set(product_data):
    achievement_sets = product_data.get('achievementSets', [])
    base_sets = [s for s in achievement_sets if s.get('isBase')]
    if base_sets:
        return base_sets[0]
    return achievement_sets[0] if achievement_sets else None


def get_invalid_achievement_reason(achievement_data):
    try:
        rarity_list = list_all_unlock_percentages(achievement_data)
        if not rarity_list:
            return 'no achievements'
        if max(rarity_list) <= 0:
            return 'no positive achievement rarity'
    except (KeyError, TypeError):
        return 'malformed achievements'

    try:
        base_set = get_base_achievement_set(achievement_data)
    except (AttributeError, TypeError):
        return 'malformed achievement sets'

    if base_set is None:
        return 'no achievement sets'
    if any(key not in base_set for key in ('numProgressed', 'numCompleted')):
        return 'incomplete base achievement set'
    return None


def has_valid_achievements(achievement_data):
    return get_invalid_achievement_reason(achievement_data) is None
