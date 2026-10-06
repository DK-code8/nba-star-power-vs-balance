"""
Test script for nba_api (wraps stats.nba.com, the NBA's own stats site).
Pulls league scoring leaders for a season - exactly what we need
to rank players and identify "top 5/10/15 scorers" per season.
"""

from nba_api.stats.endpoints import leagueleaders

# Custom headers - stats.nba.com sometimes blocks requests that don't
# look like they're coming from a real browser, especially from outside the US.
custom_headers = {
    'Host': 'stats.nba.com',
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
        '(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
    ),
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Accept-Language': 'en-US,en;q=0.9',
}


def get_scoring_leaders(season: str = "2024-25"):
    """
    season format is 'YYYY-YY', e.g. '2024-25' for the 2024-2025 season.
    """
    leaders = leagueleaders.LeagueLeaders(
        season=season,
        stat_category_abbreviation='PTS',
        headers=custom_headers,
        timeout=30,
    )

    df = leaders.get_data_frames()[0]
    print(f"Pulled {len(df)} players for {season} season, sorted by points.")
    print(df[['RANK', 'PLAYER', 'TEAM', 'GP', 'PTS']].head(15))

    return df


if __name__ == "__main__":
    get_scoring_leaders("2024-25")
