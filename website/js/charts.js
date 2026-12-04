/* Chapter charts, drawn with D3 from data/site.json.
   Every chart is drawn at its container's real width (re-drawn on resize), so text stays readable on phones. */

const Charts = (() => {
  const tip = document.getElementById('tooltip');
  const fmtPct = d3.format('.0%');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function moveTip(event) {
    const r = tip.getBoundingClientRect();
    let left = event.clientX + 14;
    if (left + r.width > window.innerWidth - 8) left = event.clientX - r.width - 14;
    tip.style.left = `${Math.max(8, left)}px`;
    tip.style.top = `${Math.max(8, event.clientY - r.height - 12)}px`;
  }
  function showTip(event, html) { tip.innerHTML = html; tip.classList.add('show'); moveTip(event); }
  function hideTip() { tip.classList.remove('show'); }
  function bindTip(selection, html) {
    selection
      .on('mouseenter', (e, d) => showTip(e, html(d)))
      .on('mousemove', moveTip)
      .on('mouseleave', hideTip)
      .on('click', (e, d) => { e.stopPropagation(); showTip(e, html(d)); });
  }
  document.addEventListener('click', hideTip);
  window.addEventListener('scroll', hideTip, { passive: true });

  function svgFor(el, height, label) {
    el.innerHTML = '';
    const width = el.clientWidth;
    const svg = d3.select(el).append('svg')
      .attr('width', width).attr('height', height)
      .attr('viewBox', `0 0 ${width} ${height}`)
      .attr('role', 'img').attr('aria-label', label);
    return { svg, width };
  }

  const lastName = n => n.split(' ').slice(1).join(' ') || n;

  /* ---------- Chapter 1: two champions' top five scorers ---------- */
  function ch1(el, data, animate) {
    el.innerHTML = '';
    const wrap = d3.select(el).append('div')
      .style('display', 'grid').style('gap', '20px')
      .style('grid-template-columns', 'repeat(auto-fit, minmax(260px, 1fr))');
    const teams = [data.chapter1.bulls, data.chapter1.pistons];
    const max = d3.max(teams.flatMap(t => t.players.map(p => p.ppg)));
    // build both panels first, so each one measures its real width
    const holders = teams.map(team => {
      const panel = wrap.append('div');
      panel.append('div').style('font-weight', '700').style('margin-bottom', '6px').text(`${team.team}, ${team.season}`);
      return panel.append('div').node();
    });
    teams.forEach((team, t) => {
      const holder = holders[t];
      const rowH = 30, h = team.players.length * rowH + 4;
      const { svg, width } = svgFor(holder, h, `${team.team} top five scorers`);
      const left = 118, right = 44;
      const x = d3.scaleLinear([0, max], [0, width - left - right]);
      const g = svg.selectAll('g').data(team.players).join('g').attr('transform', (d, i) => `translate(0,${i * rowH})`);
      g.append('text').attr('x', left - 8).attr('y', rowH / 2 + 4).attr('text-anchor', 'end').text(d => lastName(d.name));
      g.append('rect').attr('x', left).attr('y', 6).attr('height', rowH - 12).attr('rx', 4)
        .style('fill', 'var(--accent)')
        .attr('width', animate ? 0 : d => x(d.ppg))
        .transition().duration(animate ? 900 : 0).delay((d, i) => (animate ? i * 90 : 0))
        .attr('width', d => x(d.ppg));
      g.append('text').attr('class', 'value').attr('x', d => left + x(d.ppg) + 6).attr('y', rowH / 2 + 4).text(d => d.ppg.toFixed(1));
      g.append('title').text(d => `${d.name}: ${d.ppg} points per game`);
    });
  }

  /* ---------- Chapter 4: one square per champion ---------- */
  function ch4(el, data, animate) {
    const champs = data.champions;
    const width = el.clientWidth;
    const cols = width < 520 ? 7 : 11;
    const gap = 6, size = Math.min(56, (width - gap * (cols - 1)) / cols);
    const rows = Math.ceil(champs.length / cols);
    const { svg } = svgFor(el, rows * (size + gap), 'Every champion since 1983-84; coloured squares had a top-10 scorer');
    const cell = svg.selectAll('g').data(champs).join('g')
      .attr('transform', (d, i) => `translate(${(i % cols) * (size + gap)},${Math.floor(i / cols) * (size + gap)})`);
    cell.append('rect').attr('width', size).attr('height', size).attr('rx', 6)
      .style('fill', d => (d.star ? 'var(--accent)' : 'var(--muted)'))
      .style('opacity', animate ? 0 : 1)
      .transition().duration(animate ? 300 : 0).delay((d, i) => (animate ? i * 45 : 0))
      .style('opacity', 1);
    cell.append('text').attr('x', size / 2).attr('y', size / 2 + 4).attr('text-anchor', 'middle')
      .style('fill', d => (d.star ? '#fff' : 'var(--text)')).style('font-size', `${Math.max(10, size / 4.2)}px`).style('font-weight', 600)
      .style('pointer-events', 'none')
      .text(d => `'${d.season.slice(-2)}`);
    bindTip(cell, d => `<b>${d.season.slice(0, 2)}${d.season.slice(-2)} · ${esc(d.team)}</b> (${d.record})<br>` +
      `Top scorer: ${esc(d.top_scorer)}, ${d.top_scorer_ppg} ppg` +
      (d.top_scorer_rank ? ` (#${d.top_scorer_rank} in the league)` : '') +
      `<br>${d.star ? 'Had a top-10 scorer' : 'No top-10 scorer'}`);
  }

  /* ---------- Chapter 5: talent vs success scatter, three steps ---------- */
  const BAND = [0.5, 1.5];
  function ch5(el, data, step) {
    const pts = data.scatter.points; // [talent_z, success, star, season, team]
    const width = el.clientWidth;
    const height = Math.round(Math.min(width * 0.72, window.innerHeight * 0.52));
    const m = { top: 10, right: 12, bottom: 40, left: 44 };
    const { svg } = svgFor(el, height, 'Scatter of team talent against season success');
    const x = d3.scaleLinear([-3, 3], [m.left, width - m.right]);
    const y = d3.scaleLinear([0, 1.75], [height - m.bottom, m.top]);

    if (step === 2) {
      svg.append('rect').attr('x', x(BAND[0])).attr('width', x(BAND[1]) - x(BAND[0]))
        .attr('y', m.top).attr('height', height - m.top - m.bottom).style('fill', 'var(--accent-wash)');
    }
    svg.append('g').selectAll('line').data(y.ticks(4)).join('line').attr('class', 'gridline')
      .attr('x1', m.left).attr('x2', width - m.right).attr('y1', d => y(d)).attr('y2', d => y(d));
    svg.append('g').selectAll('text').data(y.ticks(4)).join('text')
      .attr('x', m.left - 6).attr('y', d => y(d) + 4).attr('text-anchor', 'end').text(d => d);
    svg.append('g').selectAll('text').data([-2, 0, 2]).join('text')
      .attr('x', d => x(d)).attr('y', height - m.bottom + 16).attr('text-anchor', 'middle')
      .text(d => (d === 0 ? 'average' : d < 0 ? 'less talent' : 'more talent'));
    svg.append('text').attr('x', m.left).attr('y', height - 4).text('Total scoring talent →');
    svg.append('text').attr('text-anchor', 'middle')
      .attr('transform', `translate(12,${(m.top + height - m.bottom) / 2}) rotate(-90)`).text('Season success →');

    const inBand = d => d[0] >= BAND[0] && d[0] <= BAND[1];
    const dots = svg.append('g').selectAll('circle').data(pts).join('circle')
      .attr('cx', d => x(Math.max(-3, Math.min(3, d[0])))).attr('cy', d => y(d[1])).attr('r', width < 500 ? 2.6 : 3.4)
      .style('fill', d => (step >= 1 && d[2] ? 'var(--accent)' : 'var(--muted)'))
      .style('opacity', d => (step === 2 && !inBand(d) ? 0.08 : step >= 1 && d[2] ? 0.9 : 0.55));
    dots.sort((a, b) => a[2] - b[2]);
    bindTip(dots, d => `<b>${esc(d[4])}</b>, ${d[3]}<br>Success score ${d[1].toFixed(2)}<br>${d[2] ? 'Had a top-10 scorer' : 'No top-10 scorer'}`);

    const note = document.getElementById('ch5-band-note');
    if (step === 2) {
      const band = pts.filter(inBand);
      const meanOf = star => d3.mean(band.filter(d => d[2] === star), d => d[1]);
      const withStar = meanOf(1), without = meanOf(0);
      [[withStar, 'var(--accent)', 'with a star'], [without, 'var(--muted-strong)', 'without']].forEach(([v, c, label]) => {
        svg.append('line').attr('x1', x(BAND[0])).attr('x2', x(BAND[1])).attr('y1', y(v)).attr('y2', y(v))
          .style('stroke', c).style('stroke-width', 3);
        svg.append('text').attr('x', x(BAND[1]) + 6).attr('y', y(v) + 4).attr('class', 'label-strong').text(`${label}: ${v.toFixed(2)}`);
      });
      if (note) {
        note.textContent = withStar > without
          ? `Yes. Among these similar teams, the ones with a star average a success score of ${withStar.toFixed(2)}, against ${without.toFixed(2)} without one. The next chapter measures this properly.`
          : `Among these similar teams the gap disappears: ${withStar.toFixed(2)} with a star, ${without.toFixed(2)} without.`;
      }
    } else if (note) {
      note.textContent = '';
    }
  }

  /* ---------- Chapter 6: seven wins, and success by balance ---------- */
  function ch6Wins(el, data, animate) {
    const n = Math.round(data.main_models.one_star_wins);
    const r = 13, gap = 8;
    const { svg } = svgFor(el, 2 * r + 8, `${n} extra wins`);
    const ball = svg.selectAll('g').data(d3.range(n)).join('g')
      .attr('transform', i => `translate(${r + 2 + i * (2 * r + gap)},${r + 4})`);
    ball.append('circle').attr('r', r).style('fill', 'var(--accent)');
    ball.append('path').attr('d', `M${-r} 0H${r}M0 ${-r}V${r}`).style('stroke', 'rgba(255,255,255,0.7)').style('stroke-width', 1.4);
    ball.style('opacity', animate ? 0 : 1).attr('transform', (i) => `translate(${r + 2 + i * (2 * r + gap)},${animate ? -20 : r + 4})`)
      .transition().duration(animate ? 500 : 0).delay(i => (animate ? 200 + i * 140 : 0)).ease(d3.easeBounceOut)
      .style('opacity', 1).attr('transform', i => `translate(${r + 2 + i * (2 * r + gap)},${r + 4})`);
  }

  function ch6Balance(el, data, animate) {
    const rows = data.main_models.adjusted_by_balance.map(d => ({ ...d, wins: d.adjusted_success * 82 }));
    const names = { balanced: 'Balanced teams', middle: 'In between', concentrated: 'Concentrated teams' };
    const rowH = 40, m = { top: 6, bottom: 26 };
    const width = el.clientWidth, left = width < 500 ? 118 : 150, right = 70;
    const { svg } = svgFor(el, rows.length * rowH + m.top + m.bottom, 'Wins above or below expectation by scoring balance');
    const ext = d3.max(rows, d => Math.abs(d.wins)) * 1.1;
    const x = d3.scaleLinear([-ext, ext], [left, width - right]);
    svg.append('line').attr('class', 'axis-line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', rows.length * rowH + m.top);
    svg.append('text').attr('x', x(0)).attr('y', rows.length * rowH + m.top + 18).attr('text-anchor', 'middle').text('as expected');
    const g = svg.selectAll('g.row').data(rows).join('g').attr('class', 'row')
      .attr('transform', (d, i) => `translate(0,${m.top + i * rowH})`);
    g.append('text').attr('x', left - 10).attr('y', rowH / 2 + 4).attr('text-anchor', 'end').attr('class', 'label-strong').text(d => names[d.group]);
    g.append('rect').attr('y', 8).attr('height', rowH - 16).attr('rx', 4)
      .style('fill', d => (d.group === 'concentrated' ? 'var(--accent)' : 'var(--muted)'))
      .attr('x', x(0)).attr('width', 0)
      .transition().duration(animate ? 800 : 0)
      .attr('x', d => Math.min(x(0), x(d.wins))).attr('width', d => Math.abs(x(d.wins) - x(0)));
    g.append('text').attr('class', 'value').attr('y', rowH / 2 + 4)
      .attr('x', d => (d.wins >= 0 ? x(d.wins) + 6 : x(d.wins) - 6)).attr('text-anchor', d => (d.wins >= 0 ? 'start' : 'end'))
      .text(d => `${d.wins >= 0 ? '+' : '−'}${Math.abs(d.wins).toFixed(1)} wins`);
    bindTip(g, d => `<b>${names[d.group]}</b> (${d.teams} team-seasons)<br>${d.wins >= 0 ? '+' : '−'}${Math.abs(d.wins).toFixed(1)} wins compared with what their talent and defense predict`);
  }

  /* ---------- Chapter 7: icon arrays ---------- */
  function ch7(regularEl, playoffEl, data) {
    const extra = Math.round(data.main_models.regular_season_wins);
    const perRow = 21, r = 5, gap = 4;
    const { svg } = svgFor(regularEl, Math.ceil(82 / perRow) * (2 * r + gap), `${extra} of 82 games`);
    svg.selectAll('circle').data(d3.range(82)).join('circle')
      .attr('cx', i => r + (i % perRow) * (2 * r + gap)).attr('cy', i => r + Math.floor(i / perRow) * (2 * r + gap)).attr('r', r)
      .style('fill', i => (i < extra ? 'var(--accent)' : 'var(--muted)'));

    const teams = Math.round(1 / data.main_models.playoff_series.estimate);
    const R = 16;
    const p = svgFor(playoffEl, 2 * R + 6, `One extra series won for every ${teams} star teams`).svg;
    const icon = p.selectAll('g').data(d3.range(teams)).join('g').attr('transform', i => `translate(${R + 2 + i * (2 * R + 12)},${R + 3})`);
    icon.append('circle').attr('r', R).style('fill', i => (i === 0 ? 'var(--accent)' : 'var(--muted)'));
    icon.append('text').attr('text-anchor', 'middle').attr('y', 5).style('fill', '#fff').style('font-weight', 700)
      .text(i => (i === 0 ? '+1' : ''));
  }

  /* ---------- Chapter 8: two-star teams on a timeline ---------- */
  function ch8(el, data, animate) {
    const teams = data.two_star_teams.map(d => ({ ...d, year: +d.season.slice(0, 4) + 1 }));
    const width = el.clientWidth, m = { left: 16, right: 16 };
    const height = 190, base = 130;
    const { svg } = svgFor(el, height, 'Two-star teams since 1983-84');
    const x = d3.scaleLinear([1984, 2026], [m.left, width - m.right]);
    const stackIndex = new Map();
    teams.forEach(d => { const k = d.year; d.stack = stackIndex.get(k) || 0; stackIndex.set(k, d.stack + 1); });
    svg.append('line').attr('class', 'axis-line').attr('x1', m.left).attr('x2', width - m.right).attr('y1', base + 14).attr('y2', base + 14);
    svg.append('g').selectAll('text').data(d3.range(1985, 2027, width < 500 ? 10 : 5)).join('text')
      .attr('x', d => x(d)).attr('y', base + 32).attr('text-anchor', 'middle').text(d => d);
    const dot = svg.append('g').selectAll('g').data(teams).join('g')
      .attr('transform', d => `translate(${x(d.year)},${base - d.stack * 20})`);
    dot.append('circle').attr('r', 7)
      .style('fill', d => (d.superteam_franchise ? 'var(--accent)' : 'var(--muted)'))
      .style('opacity', animate ? 0 : 1).transition().duration(animate ? 400 : 0).delay((d, i) => (animate ? i * 60 : 0)).style('opacity', 1);
    bindTip(dot, d => `<b>${d.season} · ${esc(d.team)}</b><br>${d.players.map(esc).join(' & ')}<br>${d.champion ? '🏆 Won the title' : esc(d.result)}`);
    // trophies sit above the whole column of that season, on their own layer, so a stacked dot can't cover them
    const columnTop = year => base - (stackIndex.get(year) - 1) * 20;
    svg.append('g').selectAll('text').data(teams.filter(d => d.champion)).join('text')
      .attr('x', d => x(d.year)).attr('y', d => columnTop(d.year) - 14).attr('text-anchor', 'middle')
      .style('font-size', '15px').style('pointer-events', 'none').text('🏆');

    // Name each title-winning duo once, above its trophies. Neighbouring labels lean away from each other;
    // on narrow screens there's no room, and the paragraph under the chart names them instead.
    if (width >= 600) {
      const groups = d3.groups(teams.filter(d => d.champion), d => d.team)
        .map(([team, rows]) => ({ rows, first: d3.min(rows, r => r.year), last: d3.max(rows, r => r.year) }))
        .sort((a, b) => a.first - b.first);
      groups.forEach((g, i) => {
        const names = [...new Set(g.rows.flatMap(r => r.players.map(lastName)))];
        const prev = groups[i - 1], next = groups[i + 1];
        const closeNext = next && next.first - g.last < 6, closePrev = prev && g.first - prev.last < 6;
        const anchor = closeNext ? 'end' : closePrev ? 'start' : 'middle';
        const xPos = anchor === 'end' ? x(g.last) + 8 : anchor === 'start' ? x(g.first) - 8 : x((g.first + g.last) / 2);
        const top = d3.min(g.rows, r => columnTop(r.year)) - 34;
        svg.append('text').attr('x', xPos).attr('y', top).attr('text-anchor', anchor).attr('class', 'label-strong')
          .style('font-size', '12px').text(names.join(' & '));
      });
    }
  }

  /* ---------- Chapter 9: champions by defense rank ---------- */
  function ch9(el, data, animate) {
    const champs = data.champions;
    const width = el.clientWidth, m = { left: 12, right: 12 };
    const maxRank = d3.max(champs, d => d.def_rank);
    const x = d3.scaleLinear([0.5, Math.max(30, maxRank) + 0.5], [m.left, width - m.right]);
    const r = Math.max(4, Math.min(8, (x(2) - x(1)) / 2 - 1));
    const counts = new Map();
    champs.forEach(d => { d.stack = counts.get(d.def_rank) || 0; counts.set(d.def_rank, d.stack + 1); });
    const tallest = d3.max([...counts.values()]);
    const base = tallest * (2 * r + 2) + 30;
    const { svg } = svgFor(el, base + 40, 'Champions placed by defense rank');
    svg.append('rect').attr('x', x(0.5)).attr('width', x(10.5) - x(0.5)).attr('y', 0).attr('height', base + 6)
      .style('fill', 'var(--accent-wash)');
    svg.append('text').attr('x', x(0.5) + 6).attr('y', 16).attr('class', 'label-strong').text('Top 10 defenses');
    svg.append('line').attr('class', 'axis-line').attr('x1', m.left).attr('x2', width - m.right).attr('y1', base + 6).attr('y2', base + 6);
    svg.append('g').selectAll('text').data([1, 5, 10, 15, 20, 25, 30]).join('text')
      .attr('x', d => x(d)).attr('y', base + 24).attr('text-anchor', 'middle').text(d => d);
    svg.append('text').attr('x', width - m.right).attr('y', base + 38).attr('text-anchor', 'end').text('defense rank (1 = best) →');
    const dot = svg.append('g').selectAll('circle').data(champs).join('circle')
      .attr('cx', d => x(d.def_rank)).attr('cy', d => base - r - 2 - d.stack * (2 * r + 2)).attr('r', r)
      .style('fill', d => (d.def_rank <= 10 ? 'var(--accent)' : 'var(--muted-strong)'))
      .style('opacity', animate ? 0 : 1);
    dot.transition().duration(animate ? 400 : 0).delay((d, i) => (animate ? i * 30 : 0)).style('opacity', 1);
    bindTip(dot, d => `<b>${d.season} · ${esc(d.team)}</b><br>Defense rank ${d.def_rank} of ${d.n_teams}`);
    const top10 = champs.filter(d => d.def_rank <= 10).length;
    const label = document.getElementById('ch9-count');
    if (label) label.textContent = `${top10} of ${champs.length}`;
  }

  /* ---------- Chapter 10: effects in both eras ---------- */
  function ch10(el, data, animate) {
    const eras = data.era_effects;
    const rows = [['one_star', 'One top-10 scorer'], ['two_stars', 'Two top-10 scorers'],
                  ['spread_per_sd', 'More concentrated scoring'], ['defense_per_sd', 'Better defense']];
    const width = el.clientWidth, left = width < 500 ? 132 : 190, right = 16, rowH = 54;
    const height = rows.length * rowH + 34;
    const { svg } = svgFor(el, height, 'Effects in 1983-1996 and 1996-2026');
    const all = rows.flatMap(([k]) => ['early', 'main'].flatMap(e => [eras[e][k].low, eras[e][k].high]));
    const x = d3.scaleLinear([Math.min(0, d3.min(all)) - 0.02, d3.max(all) + 0.02], [left, width - right]);
    svg.append('line').attr('class', 'axis-line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', rows.length * rowH);
    svg.append('text').attr('x', x(0)).attr('y', rows.length * rowH + 16).attr('text-anchor', 'middle').text('no effect');
    svg.append('text').attr('x', width - right).attr('y', rows.length * rowH + 30).attr('text-anchor', 'end').text('more success →');
    const styles = { early: ['var(--accent-soft)', -9], main: ['var(--accent)', 9] };
    rows.forEach(([key, label], i) => {
      const yMid = i * rowH + rowH / 2;
      svg.append('text').attr('x', left - 12).attr('y', yMid + 4).attr('text-anchor', 'end').attr('class', 'label-strong').text(label);
      Object.entries(styles).forEach(([era, [color, dy]]) => {
        const e = eras[era][key];
        const g = svg.append('g').datum({ era, e, label });
        g.append('line').attr('y1', yMid + dy).attr('y2', yMid + dy).style('stroke', color).style('stroke-width', 3)
          .attr('x1', x(e.estimate)).attr('x2', x(e.estimate))
          .transition().duration(animate ? 700 : 0).attr('x1', x(e.low)).attr('x2', x(e.high));
        g.append('circle').attr('cx', x(e.estimate)).attr('cy', yMid + dy).attr('r', 6).style('fill', color);
        g.append('rect').attr('class', 'hit').attr('x', x(e.low) - 4).attr('width', x(e.high) - x(e.low) + 8).attr('y', yMid + dy - 9).attr('height', 18);
        bindTip(g, d => `<b>${d.label}</b>, ${eras[d.era].seasons}<br>${d.e.estimate >= 0 ? '+' : ''}${d.e.estimate.toFixed(3)} success score<br>Range ${d.e.low.toFixed(3)} to ${d.e.high.toFixed(3)}`);
      });
    });
  }

  /* ---------- Chapter 11: points lost when the top scorer is out ---------- */
  function ch11(el, data, out, animate) {
    const a = data.absences;
    const rows = [
      { key: 'balanced', label: 'Balanced team', d: a.by_balance.balanced },
      { key: 'middle', label: 'In between', d: a.by_balance.middle },
      { key: 'concentrated', label: 'Concentrated team', d: a.by_balance.concentrated, accent: true },
      { gap: true },
      { key: 'not_top10', label: 'He is not a top-10 scorer', d: a.by_star.not_top10 },
      { key: 'top10', label: 'He is a top-10 scorer', d: a.by_star.top10, accent: true },
    ];
    const width = el.clientWidth, left = width < 500 ? 150 : 200, right = 70, rowH = 38;
    const { svg } = svgFor(el, rows.length * rowH + 20, 'Points lost per game when the top scorer is out');
    const x = d3.scaleLinear([-4.6, 0], [left, width - right]);
    svg.append('line').attr('class', 'axis-line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', rows.length * rowH);
    rows.forEach((row, i) => {
      if (row.gap) return;
      const y = i * rowH;
      svg.append('text').attr('x', left - 10).attr('y', y + rowH / 2 + 4).attr('text-anchor', 'end').attr('class', 'label-strong').text(row.label);
      const v = out ? row.d.estimate : 0;
      const bar = svg.append('rect').attr('y', y + 8).attr('height', rowH - 16).attr('rx', 4)
        .style('fill', row.accent ? 'var(--accent)' : 'var(--muted)').datum(row)
        .attr('x', x(0)).attr('width', 0);
      bar.transition().duration(animate ? 700 : 0).attr('x', x(v)).attr('width', x(0) - x(v));
      svg.append('text').attr('class', 'value').attr('x', x(0) + 8).attr('y', y + rowH / 2 + 4)
        .text(out ? `−${Math.abs(row.d.estimate).toFixed(1)} pts` : 'no change');
      bindTip(bar, r => `<b>${r.label}</b><br>${r.d.estimate.toFixed(1)} points per game when the top scorer is out<br>Win chance ${(r.d.win_prob * 100).toFixed(0)} points lower<br>${r.d.team_seasons} team-seasons, ${r.d.games_missed} games missed`);
    });
    svg.append('text').attr('x', left).attr('y', rows.length * rowH + 14).text('← points lost per game');
  }

  /* ---------- Chapter 13: title odds ---------- */
  function ch13(el, data, animate) {
    const t = data.title_odds;
    const teams = t.teams.slice(0, 10);
    const width = el.clientWidth, left = width < 500 ? 150 : 210, right = 52, rowH = 34;
    const { svg } = svgFor(el, teams.length * rowH + 30, 'Title odds for the top ten teams');
    const max = d3.max(teams, d => Math.max(d.high, d.no_star));
    const x = d3.scaleLinear([0, Math.ceil(max * 10) / 10], [left, width - right]);
    const ticks = x.ticks(width < 500 ? 3 : 5);
    svg.append('g').selectAll('line').data(ticks).join('line').attr('class', 'gridline')
      .attr('x1', d => x(d)).attr('x2', d => x(d)).attr('y1', 0).attr('y2', teams.length * rowH);
    svg.append('g').selectAll('text').data(ticks).join('text')
      .attr('x', d => x(d)).attr('y', teams.length * rowH + 18).attr('text-anchor', 'middle').text(fmtPct);
    const g = svg.selectAll('g.team').data(teams).join('g').attr('class', 'team')
      .attr('transform', (d, i) => `translate(0,${i * rowH})`);
    g.append('text').attr('x', left - 10).attr('y', rowH / 2 + 4).attr('text-anchor', 'end').attr('class', 'label-strong')
      .text(d => (width < 500 ? d.team.split(' ').slice(-1)[0] : d.team) + ` (${d.record})`);
    g.append('line').attr('y1', rowH / 2).attr('y2', rowH / 2).style('stroke', 'var(--accent-soft)').style('stroke-width', 6).style('stroke-linecap', 'round')
      .attr('x1', d => x(d.odds)).attr('x2', d => x(d.odds))
      .transition().duration(animate ? 700 : 0).attr('x1', d => x(d.low)).attr('x2', d => x(d.high));
    g.append('circle').attr('cx', d => x(d.no_star)).attr('cy', rowH / 2).attr('r', 6)
      .style('fill', 'var(--surface)').style('stroke', 'var(--text-2)').style('stroke-width', 2);
    g.append('circle').attr('cx', d => x(d.odds)).attr('cy', rowH / 2).attr('r', 7).style('fill', 'var(--accent)');
    g.append('text').attr('class', 'value').attr('x', d => x(Math.max(d.high, d.no_star)) + 10).attr('y', rowH / 2 + 4).text(d => fmtPct(d.odds));
    g.append('rect').attr('class', 'hit').attr('x', 0).attr('width', width).attr('y', 2).attr('height', rowH - 4);
    bindTip(g, d => `<b>${esc(d.team)}</b> (${d.record})<br>Main model: ${fmtPct(d.odds)} (80% range ${fmtPct(d.low)}–${fmtPct(d.high)})<br>Without the star term: ${fmtPct(d.no_star)}<br>Top scorer: ${esc(d.top_scorer || '–')}${d.top_scorer_ppg ? `, ${d.top_scorer_ppg} ppg` : ''}`);

    const title = document.getElementById('ch13-title');
    if (title) title.textContent = `${t.season} title odds after about 20 games`;
    const sub = document.getElementById('ch13-sub');
    if (sub) sub.textContent = `Top ten teams, games through ${t.through}. Hover or tap a team for details.`;
  }

  return { ch1, ch4, ch5, ch6Wins, ch6Balance, ch7, ch8, ch9, ch10, ch11, ch13, showTip, hideTip, bindTip, esc };
})();
