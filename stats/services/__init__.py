"""The "brain" of the site: plain Python functions that do the football maths.

- standings.py     league table: points, goal difference, form, table position
- scoring.py       match scores worked out from goal events, events per side
- leaderboards.py  top scorers, assists, clean sheets, squad goal counts

Views (pages), the admin and signals call these functions. Keeping the logic
here means there is ONE place to fix or test each rule, and any future frontend
or API can reuse it.
"""
