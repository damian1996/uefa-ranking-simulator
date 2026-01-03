import pandas as pd

# Bonus points table from image (league phase ranking → bonus)
BONUS_POINTS = {
    "UCL": {
        1: 12.000, 2: 11.750, 3: 11.500, 4: 11.250, 5: 11.000, 6: 10.750,
        7: 10.500, 8: 10.250, 9: 10.000, 10: 9.750, 11: 9.500, 12: 9.250,
        13: 9.000, 14: 8.750, 15: 8.500, 16: 8.250, 17: 8.000, 18: 7.750,
        19: 7.500, 20: 7.250, 21: 7.000, 22: 6.750, 23: 6.500, 24: 6.250,
        25: 6.000, 26: 6.000, 27: 6.000, 28: 6.000, 29: 6.000, 30: 6.000,
        31: 6.000, 32: 6.000, 33: 6.000, 34: 6.000, 35: 6.000, 36: 6.000
    },
    "UEL": {
        1: 6.000, 2: 5.750, 3: 5.500, 4: 5.250, 5: 5.000, 6: 4.750,
        7: 4.500, 8: 4.250, 9: 4.000, 10: 3.750, 11: 3.500, 12: 3.250,
        13: 3.000, 14: 2.750, 15: 2.500, 16: 2.250, 17: 2.000, 18: 1.750,
        19: 1.500, 20: 1.250, 21: 1.000, 22: 0.750, 23: 0.500, 24: 0.250,
        25: 0.000, 26: 0.000, 27: 0.000, 28: 0.000, 29: 0.000, 30: 0.000,
        31: 0.000, 32: 0.000, 33: 0.000, 34: 0.000, 35: 0.000, 36: 0.000
    },
    "UECL": {
        1: 4.000, 2: 3.750, 3: 3.500, 4: 3.250, 5: 3.000, 6: 2.750,
        7: 2.500, 8: 2.250, 9: 2.000, 10: 1.875, 11: 1.750, 12: 1.625,
        13: 1.500, 14: 1.375, 15: 1.250, 16: 1.125, 17: 1.000, 18: 0.875,
        19: 0.750, 20: 0.625, 21: 0.500, 22: 0.375, 23: 0.250, 24: 0.125,
        25: 0.000, 26: 0.000, 27: 0.000, 28: 0.000, 29: 0.000, 30: 0.000,
        31: 0.000, 32: 0.000, 33: 0.000, 34: 0.000, 35: 0.000, 36: 0.000
    }
}

result_to_points = {
    'WIN': 2,
    'DRAW': 1,
    'LOSS': 0
}

points_for_league_phase = {
    'UCL': 6,
    'UEL': 0,
    'UECL': 0
}

group_matches_per_comp = {
    'UCL': 8,
    'UEL': 8,
    'UECL': 6
}

def calculate_bonus_points(competition, rank):
    """Bonus points from league phase ranking."""
    bonus_points = BONUS_POINTS.get(competition, {}).get(rank, 0.0)
    if competition == 'UCL':
        bonus_points -= 6
    
    return bonus_points

def knockout_bonus(competition, rounds_progressed):
    """
    Bonus for reaching R16, QF, SF, Final.
    UCL: +1.5 per round
    UEL: +1.0 per round
    UECL: +0.5 per round
    """
    bonus_map = {"UCL": 1.5, "UEL": 1.0, "UECL": 0.5}
    return rounds_progressed * bonus_map.get(competition, 0)

def compute_points_per_club(matches, group_stats = None):
    full_points = 0.0
    for m in matches:
        full_points += result_to_points[m.get('result')] / (1.0 if m.get('phase') == 'TOURNAMENT' else 2.0)

    is_group_reached = any([m.get('phase') == 'TOURNAMENT' for m in matches])
    tournament_comp = next((m.get('competition') for m in matches if m.get('phase') == 'TOURNAMENT'), None)
    full_points += points_for_league_phase.get(tournament_comp) if is_group_reached else 0.0

    if group_stats:
        if group_stats['played'] == group_matches_per_comp[group_stats['competition_name']]:
            full_points += calculate_bonus_points(tournament_comp, group_stats['pos'])

    return full_points

# def compute_season_coefficient(competition, wins, draws, rank, rounds_progressed=0):
#     """Compute a club's total season coefficient."""
#     base_points = calculate_match_points(wins, draws)
#     league_bonus = calculate_bonus_points(competition, rank)
#     knockout_pts = knockout_bonus(competition, rounds_progressed)
#     return base_points + league_bonus + knockout_pts

# def compute_multi_season_coefficient(seasons, assoc_coefficient, period=5):
#     """
#     Compute 5-season (sporting) or 10-season (revenue) coefficient.
#     seasons: list of season coefficients
#     assoc_coefficient: association total for same period
#     period: 5 or 10
#     """
#     club_total = sum(seasons)
#     assoc_minimum = 0.2 * assoc_coefficient
#     return max(club_total, assoc_minimum)

# if __name__ == "__main__":
#     # Example: UCL club, 2023/24 season
#     coef_2024 = compute_season_coefficient(
#         c="UCL",
#         wins=5,
#         draws=2,
#         rank=3,
#         rounds_progressed=2  # reached semi-final
#     )

#     print(f"2023/24 season coefficient: {coef_2024:.3f}")

#     # Example: 5-year sporting coefficient
#     five_seasons = [coef_2024, 12.5, 10.2, 8.8, 9.4]
#     association_5yr = 55.0
#     sporting_coef = compute_multi_season_coefficient(five_seasons, association_5yr, period=5)
#     print(f"5-season sporting coefficient: {sporting_coef:.3f}")

#     # Example: 10-year revenue coefficient
#     ten_seasons = five_seasons + [11.2, 10.8, 9.0, 7.5, 8.3]
#     association_10yr = 108.0
#     revenue_coef = compute_multi_season_coefficient(ten_seasons, association_10yr, period=10)
#     print(f"10-season revenue coefficient: {revenue_coef:.3f}")