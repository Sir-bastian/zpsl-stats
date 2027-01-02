"""The database tables for ZPSL Stats Hub, one file per model.

Models only describe *what is stored* and basic rules about it (validation).
Calculations (league table, scores, leaderboards) live in stats/services/.
"""

from .competition import Competition
from .match import Match
from .match_event import MatchEvent
from .match_source import MatchSource
from .player import Player
from .point_deduction import PointDeduction
from .season import Season
from .season_team import SeasonTeam
from .team import Team

__all__ = [
    "Competition",
    "Match",
    "MatchEvent",
    "MatchSource",
    "Player",
    "PointDeduction",
    "Season",
    "SeasonTeam",
    "Team",
]
