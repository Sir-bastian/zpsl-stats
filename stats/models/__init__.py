"""The database tables for ZPSL Stats Hub, one file per model.

Models only describe *what is stored* and basic rules about it (validation).
Calculations (league table, scores, leaderboards) live in stats/services/.
"""

from .match import Match
from .match_event import MatchEvent
from .player import Player
from .team import Team

__all__ = ["Match", "MatchEvent", "Player", "Team"]
