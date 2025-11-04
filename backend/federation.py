from typing import List
from enum import Enum

class Result(Enum):
    LOSE = 0
    DRAW = 1
    WIN = 2

class MatchResult:
    def __init__(self, 
        result: Result,
        competition: str = ['UCL', 'UEL', 'UECL']
    ):
        self.result = result
        self.competition = competition
        self.is_main_competition = # true if main competition, false if qualifications
        self.round = 
        self.is_twoleg = True # dwumecz
        self.is_first_game_in_twoleg = False

class Club:
    def __init__(self, club: str, results: List[MatchResult]):
        self.club_name = club
        self.results = results

class Federation:
    def __init__(self, country: str, club_names: List[str], previous_seasons_coeffs: List[float]):
        self.country_name = country
        self.clubs = club_names
        self.coeffs = previous_seasons_coeffs