/* Summarise the public, read-only presentation dataset. */
(() => {
  'use strict';

  const community = document.querySelector('#insights-community');
  const view = document.querySelector('#insights-view');
  const total = document.querySelector('#insights-total');
  const analysed = document.querySelector('#insights-analysed');
  const approved = document.querySelector('#insights-approved');
  const bars = document.querySelector('#insights-bars');
  const status = document.querySelector('#insights-status');
  if (![community, view, total, analysed, approved, bars, status].every(Boolean)) return;

  const formatWeek = new Intl.DateTimeFormat('en-NZ', {
    day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC',
  });
  const number = new Intl.NumberFormat('en-NZ');
  const categoryLabels = {
    litter: 'Litter and rubbish',
    suspected_industrial: 'Suspected industrial concern',
    oil_or_fuel: 'Possible oil or fuel',
    suspected_wastewater: 'Suspected wastewater',
    unusual_water: 'Unusual water',
    other: 'Other concern',
    none: 'No category suggested',
    unavailable: 'Analysis not completed',
  };
  const noUploadWeek = 'Upload date unavailable';
  const methods = {
    community: 'Community counts reflect the sample sizes assigned in the scenario.',
    week: 'Upload weeks begin on Monday in UTC. Only weeks with uploads are shown.',
    category: 'Each observation counts once per suggested category, and can appear in several categories. Completed analyses without a suggestion are shown separately.',
  };

  function uploadWeek(value) {
    const date = new Date(value ?? NaN);
    if (!Number.isFinite(date.getTime())) return noUploadWeek;
    date.setUTCDate(date.getUTCDate() - (date.getUTCDay() + 6) % 7);
    return date.toISOString().slice(0, 10);
  }

  function groupKeys(observation, group) {
    if (group === 'community') return [observation.community || 'Community unavailable'];
    if (group === 'week') return [uploadWeek(observation.created)];
    if (observation.status !== 'analyzed') return ['unavailable'];
    const categories = observation.analysis?.pollution_types;
    const suggestions = Array.isArray(categories)
      ? [...new Set(categories.filter(value => typeof value === 'string' && value.trim()).map(value => value.trim()))]
      : [];
    return suggestions.length ? suggestions : ['none'];
  }

  function groupLabel(key, group) {
    if (group === 'category') return Object.hasOwn(categoryLabels, key) ? categoryLabels[key] : key.replaceAll('_', ' ');
    if (group === 'week' && key !== noUploadWeek) return formatWeek.format(new Date(key));
    return key;
  }

  function bar(label, count, maximum) {
    const row = document.createElement('li');
    row.className = 'insights-bar';
    const name = document.createElement('span');
    name.className = 'insights-bar-label';
    name.textContent = label;
    const track = document.createElement('span');
    track.className = 'insights-bar-track';
    track.setAttribute('aria-hidden', 'true');
    const fill = document.createElement('span');
    fill.className = 'insights-bar-fill';
    fill.style.width = `${count / maximum * 100}%`;
    track.append(fill);
    const value = document.createElement('strong');
    value.className = 'insights-bar-count';
    value.textContent = number.format(count);
    row.append(name, track, value);
    return row;
  }

  function render(observations) {
    const selected = community.value === 'all'
      ? observations : observations.filter(observation => observation.community === community.value);
    const group = Object.hasOwn(methods, view.value) ? view.value : 'community';
    total.textContent = number.format(selected.length);
    analysed.textContent = number.format(selected.filter(observation => observation.status === 'analyzed').length);
    approved.textContent = number.format(selected.filter(observation => observation.review_status === 'approved').length);

    const counts = new Map();
    for (const observation of selected) {
      for (const key of groupKeys(observation, group)) {
        counts.set(key, (counts.get(key) ?? 0) + 1);
      }
    }
    const entries = [...counts].sort((a, b) => group === 'week'
      ? a[0].localeCompare(b[0]) : b[1] - a[1] || a[0].localeCompare(b[0]));
    const maximum = Math.max(1, ...counts.values());
    bars.replaceChildren(...entries.map(([key, count]) => bar(groupLabel(key, group), count, maximum)));
    const scope = community.value === 'all' ? 'All communities' : community.value;
    status.textContent = selected.length
      ? `${scope} · ${number.format(selected.length)} synthetic observations. ${methods[group]} Bars are scaled to the largest group.`
      : `${scope} · No synthetic observations match this filter.`;
  }

  async function start() {
    community.disabled = true;
    view.disabled = true;
    try {
      const {observations} = await window.wainetDemoApi('/api/observations');
      if (!Array.isArray(observations) || observations.some(row => row?.synthetic !== true)) {
        throw new Error('Expected synthetic observations.');
      }
      const communities = [...new Set(observations.map(row => row.community).filter(Boolean))]
        .sort((a, b) => a.localeCompare(b, 'en-NZ'));
      const options = [['all', 'All communities'], ...communities.map(name => [name, name])];
      community.replaceChildren(...options.map(([value, label]) => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = label;
        return option;
      }));
      community.value = 'all';
      view.value = 'community';
      render(observations);
      community.disabled = false;
      view.disabled = false;
      community.addEventListener('change', () => render(observations));
      view.addEventListener('change', () => render(observations));
    } catch {
      total.textContent = analysed.textContent = approved.textContent = '—';
      bars.replaceChildren();
      status.textContent = 'The synthetic dataset could not be loaded. Refresh the page to try again.';
    }
  }

  start();
})();
