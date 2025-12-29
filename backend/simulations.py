import random

def simulate_with_opta(rank_home, rank_away):
    diffs_in_goals = list(range(6))
    if abs(rank_home - rank_away) < 10:
        if min(rank_home, rank_away) < 20:
            diff_dist_weights = [4, 10, 7, 3, 2, 1]  # heavier weight on 4 and 5
        else:
            diff_dist_weights = [5, 10, 5, 2, 1, 1]
    if abs(rank_home - rank_away) >= 10 and abs(rank_home - rank_away) <= 100:
        if min(rank_home, rank_away) < 20:
            diff_dist_weights = [1, 5, 7, 12, 5, 3] 
        else:
            diff_dist_weights = [2, 3, 5, 8, 5, 2] 
    if abs(rank_home - rank_away) > 100:
        if min(rank_home, rank_away) < 20:
            diff_dist_weights = [1, 7, 15, 7, 5, 2] 
        else:
            diff_dist_weights = [2, 6, 10, 6, 4, 1] 

    random_diff = random.choices(diffs_in_goals, weights=diff_dist_weights, k=1)[0]

    better_team_scores_weights = [2, 6, 12, 12, 8, 8, 2]
    better_team_scores = random.choices(list(range(7)), weights=better_team_scores_weights, k=1)[0]
    worse_team_scores = max(better_team_scores - random_diff, 0)

    home_match_bonus = random.choices(list(range(3)), weights=[10, 5, 1], k=1)[0]

    if rank_home < rank_away:
        return (better_team_scores + home_match_bonus, worse_team_scores)
    else:
        return (worse_team_scores + home_match_bonus, better_team_scores)

def simulate_with_transfermarkt(price_home, price_away):
    diffs_in_goals = random.choices(list(range(6)))
    if abs(price_home - price_away) < 10:
        if min(price_home, price_away) < 20:
            diff_dist_weights = [30, 50, 30, 3, 2, 1]  # heavier weight on 4 and 5
        else:
            diff_dist_weights = [40, 50, 30, 4, 2, 1]
    if abs(price_home - price_away) >= 10 and abs(price_home - price_away) <= 100:
        if min(price_home, price_away) < 20:
            diff_dist_weights = [15, 40, 70, 10, 4, 2] 
        else:
            diff_dist_weights = [25, 30, 50, 10, 5, 2] 
    if abs(price_home - price_away) > 100:
        if min(price_home, price_away) < 20:
            diff_dist_weights = [5, 15, 50, 20, 8, 2] 
        else:
            diff_dist_weights = [15, 30, 50, 20, 10, 2] 

    random_diff = random.choices(diffs_in_goals, weights=diff_dist_weights, k=1)[0]

    better_team_scores_weights = [5, 25, 70, 10, 4, 2, 1]
    better_team_scores = random.choices(list(range(7)), weights=better_team_scores_weights, k=1)[0]
    worse_team_scores = max(better_team_scores - random_diff, 0)

    home_match_bonus = random.choices(list(range(3)), weights=[50, 15, 2], k=1)[0]

    if price_home < price_away:
        return (better_team_scores + home_match_bonus, worse_team_scores)
    else:
        return (worse_team_scores + home_match_bonus, better_team_scores)

def simulate_randomly():
    weights = [50, 80, 60, 40, 5, 2, 1]
    home_score = random.choices(list(range(7)), weights=weights, k=1)[0]
    away_score = random.choices(list(range(7)), weights=weights, k=1)[0]
    home_match_bonus = random.choices(list(range(3)), weights=[10, 5, 1], k=1)[0]

    return (home_score + home_match_bonus, away_score)

def simulate_match(
    powers_home_club,
    powers_away_club,
    simulation_method,
    match
):
    if simulation_method == 'transfermarkt':
        price_home = powers_home_club[1]
        price_away = powers_away_club[1]
        score_home, score_away = simulate_with_transfermarkt(price_home, price_away)
    elif simulation_method == 'opta':
        rank_home = powers_home_club[2]
        rank_away = powers_away_club[2]
        score_home, score_away = simulate_with_opta(rank_home, rank_away)
    elif simulation_method == 'random':
        score_home, score_away = simulate_randomly()

    match['score_home_team'] = score_home
    match['score_away_team'] = score_away
    match['status'] = 'FINISHED'
    return match