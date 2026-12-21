"""The public pages. Each view gathers data (using stats/services) and hands it to a template.

Views stay short: no football maths here.
"""

from .home import index
from .matches import match_detail, results_and_fixtures
from .standings import standings
from .teams import team_detail

__all__ = ["index", "match_detail", "results_and_fixtures", "standings", "team_detail"]
