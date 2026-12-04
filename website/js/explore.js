/* Chapter 14: team, player and champion lookups. explore.json is loaded only when the chapter comes into view. */

const Explore = (() => {
  let data = null, site = null, tab = 'teams';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const balanceText = { balanced: 'Balanced scoring', middle: 'Scoring in between', concentrated: 'Concentrated scoring' };
  const root = () => document.getElementById('explore');

  async function init(siteData) {
    site = siteData;
    try {
      const res = await fetch('data/explore.json');
      data = await res.json();
    } catch (err) {
      root().innerHTML = '<p class="sub">Could not load the lookup data.</p>';
      return;
    }
    document.querySelectorAll('.tabs button').forEach(b => b.addEventListener('click', () => {
      document.querySelectorAll('.tabs button').forEach(x => x.classList.toggle('on', x === b));
      tab = b.dataset.tab;
      render();
    }));
    render();
  }

  function render() {
    if (tab === 'teams') teams();
    else if (tab === 'players') players();
    else champions();
  }

  /* ---------- teams ---------- */
  function teams() {
    const rows = data.teams; // [season, team, wins, losses, result, balance, def_rank, n_teams, top_scorers]
    const seasons = [...new Set(rows.map(r => r[0]))].sort().reverse();
    root().innerHTML = `
      <div class="controls">
        <select id="ex-season" aria-label="Season">${seasons.map(s => `<option>${s}</option>`).join('')}</select>
        <select id="ex-team" aria-label="Team"></select>
      </div>
      <div id="ex-team-card" class="result-card"></div>`;
    const seasonSel = document.getElementById('ex-season'), teamSel = document.getElementById('ex-team');
    const fillTeams = () => {
      const list = rows.filter(r => r[0] === seasonSel.value).sort((a, b) => a[1].localeCompare(b[1]));
      const keep = teamSel.value;
      teamSel.innerHTML = list.map(r => `<option>${esc(r[1])}</option>`).join('');
      if (list.some(r => r[1] === keep)) teamSel.value = keep;
      showTeam();
    };
    const showTeam = () => {
      const r = rows.find(x => x[0] === seasonSel.value && x[1] === teamSel.value);
      if (!r) return;
      const [season, team, w, l, result, balance, defRank, n, scorers] = r;
      document.getElementById('ex-team-card').innerHTML = `
        <h4>${esc(team)}</h4>
        <div class="meta">${season} · ${w}-${l} · ${esc(result)}</div>
        <p><span class="pill">${balanceText[balance] || balance}</span><span class="pill">Defense rank ${defRank} of ${n}</span></p>
        <div class="table-wrap"><table>
          <thead><tr><th>Top scorers</th><th class="num">Points per game</th><th class="num">League rank</th></tr></thead>
          <tbody>${scorers.map(([name, ppg, rank]) => `<tr><td>${esc(name)}</td><td class="num">${ppg.toFixed(1)}</td><td class="num">${rank ? `#${rank}` : '–'}</td></tr>`).join('')}</tbody>
        </table></div>`;
    };
    seasonSel.addEventListener('change', fillTeams);
    teamSel.addEventListener('change', showTeam);
    fillTeams();
  }

  /* ---------- players ---------- */
  function players() {
    const names = Object.keys(data.players);
    root().innerHTML = `
      <div class="controls"><input id="ex-player" type="search" placeholder="Type a player's name, e.g. Jordan" autocomplete="off" aria-label="Player name"></div>
      <div id="ex-matches" class="tabs"></div>
      <div id="ex-player-card" class="result-card"></div>`;
    const input = document.getElementById('ex-player');
    const matches = document.getElementById('ex-matches');
    input.addEventListener('input', () => {
      const q = input.value.trim().toLowerCase();
      if (q.length < 2) { matches.innerHTML = ''; return; }
      const found = names.filter(n => n.toLowerCase().includes(q)).slice(0, 8);
      matches.innerHTML = found.length
        ? found.map(n => `<button type="button" data-name="${esc(n)}">${esc(n)}</button>`).join('')
        : '<span class="sub">No player found. Only players who played 60% of a season are listed.</span>';
      matches.querySelectorAll('button').forEach(b => b.addEventListener('click', () => showPlayer(b.dataset.name)));
    });
    showPlayer('Michael Jordan');
  }

  function showPlayer(name) {
    const seasons = data.players[name];
    if (!seasons) return;
    const best = seasons.reduce((a, b) => (b[3] > a[3] ? b : a));
    const top10 = seasons.filter(s => s[4] && s[4] <= 10).length;
    document.getElementById('ex-player-card').innerHTML = `
      <h4>${esc(name)}</h4>
      <div class="meta">${seasons.length} qualifying season${seasons.length === 1 ? '' : 's'} · best ${best[3].toFixed(1)} points per game (${best[0]})</div>
      <p><span class="pill">Top-10 scorer in ${top10} season${top10 === 1 ? '' : 's'}</span></p>
      <div class="table-wrap"><table>
        <thead><tr><th>Season</th><th>Team</th><th class="num">Games</th><th class="num">Points per game</th><th class="num">League rank</th></tr></thead>
        <tbody>${seasons.map(([season, teams, games, ppg, rank]) => `<tr><td>${season}</td><td>${esc(teams)}</td><td class="num">${games}</td><td class="num">${ppg.toFixed(1)}</td><td class="num">${rank ? `#${rank}` : '–'}</td></tr>`).join('')}</tbody>
      </table></div>`;
  }

  /* ---------- champions ---------- */
  function champions() {
    const rows = [...site.champions].reverse();
    root().innerHTML = `
      <p class="sub">Every champion since 1983-84. "Star" = had one of the league's top 10 scorers.</p>
      <div class="table-wrap"><table>
        <thead><tr><th>Season</th><th>Champion</th><th>Record</th><th>Top scorer</th><th class="num">PPG</th><th>Star?</th><th class="num">Defense rank</th></tr></thead>
        <tbody>${rows.map(c => `<tr><td>${c.season}</td><td>${esc(c.team)}</td><td>${c.record}</td><td>${esc(c.top_scorer)}</td>
          <td class="num">${c.top_scorer_ppg.toFixed(1)}</td><td>${c.stars >= 2 ? 'Two' : c.star ? 'Yes' : 'No'}</td><td class="num">${c.def_rank}</td></tr>`).join('')}</tbody>
      </table></div>`;
  }

  return { init };
})();
