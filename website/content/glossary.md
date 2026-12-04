# Glossary

Plain-language definitions for every term the website uses. On the site, these appear when a reader hovers over or
taps a term. Each entry: the term, a one-sentence definition, and an example or note where it helps.

## Basketball

**Points per game (PPG)**
A player's average points in the games he played. *Example: Michael Jordan scored 30.1 points per game in 1991-92.*

**Regular season**
The 82 games every team plays from October to April. Its results decide who reaches the playoffs.

**Playoffs**
The knockout tournament after the regular season. The best 16 teams play best-of-seven series; the last team standing
is the champion.

**Series**
A run of games between the same two playoff teams; the first to win four games goes through. (Before 2003, first-round
series were best-of-five.)

**Round**
One stage of the playoffs: first round, conference semifinals, conference finals, and the NBA Finals.

**Conference**
The NBA's two halves, East and West. Each sends eight teams to the playoffs, and their winners meet in the Finals.

**Champion**
The team that wins the NBA Finals, the last playoff series of the season.

**Roster**
The players on a team. In this project, a player counts as on the roster only if he played at least 60% of his team's
games, so short-term signings and long-injured players don't count.

**Defense**
Everything a team does to stop the other team scoring.

**Defensive rating**
Points a team allows per 100 *possessions*. Lower is better. Using possessions makes fast and slow teams comparable.

**Possession**
One turn with the ball, ending in a shot, a turnover or a foul. A game has about 100 possessions per team.

**Point margin**
How many points a team won or lost a game by. *Example: winning 110–104 is a margin of +6.*

**Blowout**
A game won by a big margin. Coaches often rest their best players for the last minutes.

**Back-to-back**
Games on two days in a row. Teams sometimes rest stars in one of them.

**Tanking**
Losing on purpose late in the season, usually to get a better pick in the next draft of young players.

**Era**
A period of NBA history. The game has changed over time: for example, teams scored less in the early 2000s than today.

## The project's ideas

**Star**
In this project, one of the league's top 10 scorers by points per game that season. The project also checked other
definitions (top 5, top 15, and players far above the league average) with the same results.

**Two-star team (superteam)**
A team with two of the league's top 10 scorers at the same time. *Examples: Shaquille O'Neal and Kobe Bryant's Lakers;
LeBron James and Dwyane Wade's Heat.*

**Balanced team**
A team that spreads its scoring evenly, so its top five scorers score similar amounts. *Example: the 1989-90 Pistons.*

**Concentrated team**
A team that relies on one or two players for much of its scoring. *Example: the 1991-92 Bulls with Michael Jordan.*

**Scoring spread**
How uneven a team's scoring is among its top five scorers. Low = balanced, high = concentrated. Technically, the
standard deviation of their points per game.

**Total scoring talent**
The combined points per game of a team's top five scorers. Used to compare teams of similar overall quality.

**Season Success Score**
One number for how good a team's season was: its regular-season win percentage, plus a bonus for each playoff series
won and an extra bonus for the title. It lets the project credit a strong team that lost in the playoffs, instead of
only counting champions.

**Title odds**
A team's estimated chance of winning this season's championship. All 30 teams' chances add up to 100%.

**Snapshot**
What a team looked like at the same early point of a past season (here, about 20 games in). The title odds are learned
from snapshots, so this season's early numbers are compared with other early numbers.

## Statistics

**Average / above average**
The project compares each team with the other teams of the same season, so a high-scoring era doesn't distort
the comparison.

**Standard deviation (SD)**
A measure of how spread out numbers are. "One SD better than average" means clearly better than a typical team, but
not extreme.

**Regression**
A statistical method that measures the effect of one thing while holding others fixed. *Example: the effect of having
a star, among teams with the same talent and defense.*

**Holding fixed / at equal talent**
Comparing like with like: teams that are the same on talent and defense, so any remaining difference comes from how
they spread their scoring.

**Confidence range**
The range in which the true value most likely lies. A narrow range means a precise result; a range that includes
zero means the result could be no effect at all.

**Statistically clear (significant)**
A result too large to be explained by chance alone.

**Association vs cause**
Two things that go together (association) don't necessarily mean one causes the other. Stars and winning go
together, but good teams also tend to have better coaches and more money. Chapter 11's star-absence test is the
project's closest look at cause.

**Robustness check**
Repeating an analysis with different reasonable choices (other seasons, definitions or weights) to see if the answer
changes. A result is trusted only if it survives them.

**Replication**
Repeating the analysis on new data it has never seen. Here, the seasons 1983-84 to 1995-96.

**Backtest**
Testing a prediction model on past seasons it didn't learn from, to see how well it would have predicted them.
