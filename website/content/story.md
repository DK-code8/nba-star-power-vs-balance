# Story script: Star Power vs Balance

The text of the website, chapter by chapter, written for readers who don't follow basketball.
Every number comes from the project's notebooks; the source is listed under each chapter.

Each chapter has:
- **Point:** the one thing the reader should take away.
- **Text:** what the reader reads. Short paragraphs, no jargon without a glossary link (terms in *italics* link to [glossary.md](glossary.md)).
- **Guess first** (some chapters): a question the reader answers before the reveal.
- **Visual:** what to draw, and the data behind it.

---

## Chapter 1 · Superteam or squad?

**Point:** There are two ways to build a basketball team, and this project asks which one wins.

**Text:**

In 1992, the Chicago Bulls won the NBA championship with Michael Jordan scoring 30 points a game, more than a quarter
of the team's points. Two years earlier, the Detroit Pistons won it with no player scoring more than 18.5. Their points
came from everyone.

Two champions, two opposite recipes. One team built around a superstar. One team where everybody chipped in.

So which recipe wins more often? Is it better to have a *star*, or a *balanced* team?

This site follows 43 seasons of NBA basketball to find out. Scroll on. No basketball knowledge needed.

**Visual:** Two teams side by side, each shown as five bars: the points per game of its top five scorers.
The Bulls' bars drop steeply after Jordan; the Pistons' bars are almost level.

| 1991-92 Bulls | PPG | 1989-90 Pistons | PPG |
|---|---|---|---|
| Michael Jordan | 30.1 | Isiah Thomas | 18.4 |
| Scottie Pippen | 21.0 | Joe Dumars | 17.8 |
| Horace Grant | 14.2 | James Edwards | 14.5 |
| B.J. Armstrong | 9.9 | Mark Aguirre | 14.1 |
| Bill Cartwright | 8.0 | Bill Laimbeer | 12.1 |

Source: `player_team_seasons` in `data/nba.db`.

---

## Chapter 2 · Basketball in 60 seconds

**Point:** Five ideas are all you need for the rest of the story.

**Text:** Five flip cards, one idea each:

1. **Points.** Teams score by putting the ball through the hoop. A player's *points per game* is his average per game, and the best scorers average around 30.
2. **The season.** Each of the 30 teams plays 82 games in the *regular season*. The best 16 go on to the *playoffs*.
3. **The playoffs.** Teams face each other in *series*: first to win four games goes through. Win four series in a row and you're the *champion*.
4. **Stars vs balance.** A *star* here means one of the league's top 10 scorers. A *balanced* team spreads its scoring evenly; a *concentrated* team relies on one or two players.
5. **Defense.** Scoring is only half the game. *Defense* is stopping the other team from scoring.

**Visual:** Five flip cards; front = the word, back = the plain definition plus a tiny picture.

---

## Chapter 3 · The data

**Point:** This isn't an opinion: it's built on every game from 43 seasons.

**Text:**

Everything here comes from the NBA's own statistics website. It covers every season from 1983-84 to 2025-26: the
records, playoff results and scoring of every team and player.

The numbers are checked against NBA history. Every champion and every scoring leader matches the record books.

**Visual:** Counters that tick up as the reader scrolls:

| Counter | Value |
|---|---|
| Seasons | 43 |
| Team-seasons | 1,223 |
| Players | 3,584 |
| Games | 49,117 |
| Player-games | 1,013,007 |

Source: row counts in `data/nba.db`.

---

## Chapter 4 · A first look

**Point:** Champions usually have a star. But that alone proves less than it seems.

**Guess first:** *"Out of every 4 champions, how many had one of the league's top 10 scorers?"* (answer: 3)

**Text:**

Since 1983, three out of four champions (74%) had a top-10 scorer on the roster. Among all other teams, fewer than
one in three did (31%).

Case closed? Not yet. The next chapter explains why this comparison is unfair.

**Visual:** A grid of 43 squares, one per champion, filling in season by season; squares with a top-10 scorer are
coloured, the rest grey. Beside it, a smaller bar: 31% of other teams.

Source: `team_season_features` (notebook 01; 77% vs 30% for 1996-2026, 69% vs 36% for 1983-96).

---

## Chapter 5 · The trap

**Point:** Teams with stars are usually just better teams. To be fair, compare teams with the same overall talent.

**Text:**

Imagine comparing restaurants with a celebrity chef to restaurants without one. The celebrity-chef places probably
get better reviews. But they may also have bigger budgets, better locations and better staff. Is it the chef, or
everything else?

Basketball has the same problem. Teams with a top-10 scorer also have more scoring talent around him, and they win
57% of their games against 47% for other teams. Comparing them with everyone else mostly shows that good teams have
good players.

So the fair question is: **take two teams with the same total talent and the same defense. One relies on a star, the
other spreads its scoring. Which does better?**

**Visual:** A scatter plot of all teams: total talent (left to right) vs success (bottom to top). Star teams light
up and sit mostly to the right, showing that talent, not the star, explains much of the gap. Then the plot
"slices" one narrow band of equal talent, to show the fair comparison.

Source: notebook 01 and `team_season_features` (talent: star teams +0.70 SD vs −0.32 SD; win%: 56.8% vs 46.9%, 1996-2026).

---

## Chapter 6 · The fair comparison

**Point:** At equal talent and defense, a team with a star does better, worth about 7 extra wins a season.

**Guess first:** *"Two teams, same talent, same defense. One has a star, the other is balanced. Which does better?"*
(Star / Balanced / No difference)

**Text:**

To compare like with like, the project uses a statistical method called *regression*. It works out the effect of
one thing (having a star) while holding others (talent and defense) fixed.

The answer: **the team built around a star does better.** One top-10 scorer is worth about 7 extra wins' worth of
success over a season, counting both the regular season and the playoffs.

The same holds the other way round. At equal talent, the more a team's scoring is *concentrated* in one or two
players, the better it does. Balance never came out ahead, in any version of the analysis.

**Visual:** Seven basketball icons dropping into a "wins" column, labelled "what a star adds". A second, small
chart: success rising from balanced to concentrated teams at equal talent.

Source: notebook 02 (+0.085 Season Success Score for one top-10 scorer, 1996-2026; about 7 wins).

---

## Chapter 7 · Stars shine in the playoffs

**Point:** Stars add only a couple of wins in the regular season. Their real value shows in the playoffs.

**Text:**

Where does the star's advantage come from? Mostly not the regular season: there, a star adds only about 2 wins.

The difference shows in the playoffs. Take two teams with the same regular-season record. The one with a star wins
more playoff series, about one extra series for every three teams. In the playoffs, coaches shorten their
rotations, stars play more minutes, and the ball goes to the best player when it matters.

**Visual:** Two panels side by side, the same teams in each: a small gap in regular-season wins, a large gap in
playoff series won.

Source: notebook 02 (regular season +0.025 win%, about 2 wins; playoffs +0.29 series at the same record).

---

## Chapter 8 · The two-star myth

**Point:** Two top scorers sounds like a winning formula, but it only worked for a few legendary teams.

**Guess first:** *"Teams with two of the league's top 10 scorers: how many titles did they win?"*

**Text:**

If one star helps, surely two help more? At first the numbers said yes, by a lot.

Then a closer look. Since 1996, 19 teams had two top-10 scorers. Nine came from three franchises: the Lakers (Shaq
and Kobe), the Heat (LeBron and Wade) and the Warriors (Curry with Thompson, then Durant). Those nine won **6 titles**.
The other ten won **none**.

Before 1996 it was the same: six teams had two top-10 scorers, and none won the title.

So "get two stars" isn't a formula. A handful of historic duos won; most two-star teams didn't.

**Visual:** A timeline of the 25 two-star teams since 1983; dots for the Lakers, Heat and Warriors duos in colour
(trophies on the 6 titles), all others grey with no trophies.

Source: notebooks 03 and 05.

---

## Chapter 9 · Defense, the quiet king

**Point:** Defense matters more than anything else in the analysis.

**Text:**

Every model in this project found the same thing: defense is the single biggest factor in success. Being one step
better than average at defense is worth more than twice the same step in scoring talent.

Champions prove it. Of the 43 champions since 1983, **39 had one of the league's 10 best defenses**, and 26 had one
of the top 5. That's how balanced teams like the Pistons and the Spurs won titles without a scoring star.

**Visual:** All 43 champions placed by their defense rank (1 = best) as dots on a scale from 1 to 30; nearly all
cluster at the left.

Source: notebook 02 (defense +0.17 per SD vs talent +0.07), `team_season_features` (defense ranks of champions).

---

## Chapter 10 · Back to the 1980s

**Point:** The answer holds in an earlier era too, except for the two-star part.

**Text:**

A good scientific result should hold up on data it has never seen. The main analysis used 1996 to 2026, so the
project repeated it on 13 earlier seasons, 1983 to 1996: Magic and Bird, the Bad Boys Pistons, Jordan's first titles.

The core answer held: concentrated scoring beat balance by the same amount, and defense was again the biggest
factor. The one-star advantage pointed the same way but was smaller and less certain in that shorter era. The
two-star advantage didn't exist at all.

**Visual:** The same small chart for both eras side by side, showing each effect's size, so readers can see that
the bars match except for "two stars".

Source: notebook 05.

---

## Chapter 11 · When the star sits

**Point:** Stars raise a team's ceiling; balance raises its floor.

**Text:**

So far, every comparison was between different teams. But stars sometimes miss games through injury or rest, while
everything else stays the same: same team, same coach, same season. That's the closest thing to an experiment the
data allows.

When a team's top scorer is out, it loses each game by about 2.7 points more, and its chance of winning drops from
51% to 43%. If he's a top-10 scorer, the drop is bigger: 3.9 points, against 2.1 for a non-star.

But here balance strikes back. Without their top scorer, **balanced teams lose only 1.6 points a game. Concentrated
teams lose 3.8**, more than twice as much.

So star power is real: it lifts a team higher. But it makes the team fragile. Balance is insurance.

**Visual:** A team toggle: "Star playing / Star out". Flipping it shows the drop in win chance for a balanced team
(small drop) and a concentrated team (large drop), side by side.

Source: notebook 06 (about 84,000 games, 1983-2026).

---

## Chapter 12 · The verdict

**Point:** Star power wins more, especially in the playoffs, but defense matters most and balance protects.

**Text:**

So, does star power or balance win championships?

- **Star power, mostly.** At equal talent and defense, teams built around a star do better, worth about 7 wins.
- **Especially in the playoffs**, where stars play the most.
- **But defense matters most.** Almost every champion had a top-10 defense.
- **Two stars is not a formula.** It worked for a few legendary duos, not in general.
- **Balance is insurance.** Balanced teams cope far better when their best player is out.

In short: **star power raises the ceiling; balance raises the floor.**

**Visual:** One summary graphic, a "recipe card" listing the five findings with an icon each.

---

## Chapter 13 · This season

**Point:** The same lessons give each team's chances of winning this season's title.

**Text:**

The 2026-27 season is underway. To estimate each team's chances, the model learned from what every past team looked
like at the same early point of its season, and which of them went on to win.

Tested on 30 past seasons, it gave the eventual champion a 27% chance on average, against 3% for a random guess. Its
favourite won the title 14 times out of 30.

As of 30 November 2026, the **San Antonio Spurs** are the steadiest favourite, at 20–23% in every version of the
model. The **Los Angeles Lakers** could be anywhere from 10% to 44%. Luka Dončić is scoring so much that history
can't tell how much that will help.

These odds will change as the season goes on.

**Visual:** The title-odds chart from notebook 04: each team's chance with its uncertainty range.

Source: notebook 04 (`figures/04_title_odds_2026_27.png`).

---

## Chapter 14 · Explore

**Point:** Look up any team, player or champion yourself.

**Text:** Three lookups:
- **Teams:** pick a team and a season: record, playoff result, top scorers, whether it was balanced or concentrated.
- **Players:** search a player: scoring by season and league rank.
- **Champions:** every champion since 1983-84 with its star(s), defense rank and recipe.

**Visual:** Search boxes with result cards.

---

## How the project was done (expandable footnote)

For readers who want the method: data from stats.nba.com via `nba_api`, stored in SQLite with features built in SQL;
regressions with era adjustment, standard errors clustered by season, and leave-one-season-out validation; seven
robustness checks, an earlier-era replication, a last-season star test, and a within-team star-absence analysis.
Link to the GitHub repository and the notebooks.
