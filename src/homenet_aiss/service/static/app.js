/**
 * HomeNet-AiSS read-only operations console.
 * The browser only reads API records or submits the governed offline demo.
 * It never starts capture, a worker, a listener, nftables, tc or NAT.
 */
(function () {
  'use strict';

  const $ = (id) => document.getElementById(id);
  const state = {
    devices: [], events: [], eventsTotal: 0,
    operationalEvents: [], operationalEventsTotal: 0,
    operationalActions: [], operationalLifecycle: [],
    adaptationStatus: null,
    selectedEvent: null, selectedOperationalEvent: null,
    filterDevice: '', filterAction: '', filterSource: '',
    pollTimer: null, refreshInProgress: false, lastHealth: null, metricHistory: null,
  };

  const api = {
    async getHealth() { const r = await fetch('/health', {cache: 'no-store'}); if (!r.ok) throw new Error(`Health check failed: ${r.status}`); return r.json(); },
    async getCapabilities() { const r = await fetch('/v1/runtime/capabilities', {cache: 'no-store'}); if (!r.ok) throw new Error(`Capabilities check failed: ${r.status}`); return r.json(); },
    async getDevices() { const r = await fetch('/v1/devices', {cache: 'no-store'}); if (!r.ok) throw new Error(`Devices check failed: ${r.status}`); return r.json(); },
    async listEvents(device = '', finalAction = '', limit = 100) {
      const p = new URLSearchParams({limit: String(limit), offset: '0'}); if (device) p.set('device', device); if (finalAction) p.set('final_action', finalAction);
      const r = await fetch(`/v1/events?${p}`, {cache: 'no-store'}); if (!r.ok) throw new Error(`List events failed: ${r.status}`); return r.json();
    },
    async operationalHealth() { const r = await fetch('/v1/operational/health', {cache: 'no-store'}); if (!r.ok) throw new Error(`Operational health failed: ${r.status}`); return r.json(); },
    async operationalEvents(limit = 100) { const r = await fetch(`/v1/operational/events?limit=${limit}&offset=0`, {cache: 'no-store'}); if (!r.ok) throw new Error(`Operational events failed: ${r.status}`); return r.json(); },
    async operationalActions(limit = 100) { const r = await fetch(`/v1/operational/actions?limit=${limit}&offset=0`, {cache: 'no-store'}); if (!r.ok) throw new Error(`Operational actions failed: ${r.status}`); return r.json(); },
    async operationalLifecycle(limit = 100) { const r = await fetch(`/v1/operational/lifecycle?limit=${limit}`, {cache: 'no-store'}); if (!r.ok) throw new Error(`Operational lifecycle failed: ${r.status}`); return r.json(); },
    async adaptationStatus() { const r = await fetch('/v1/adaptation/status', {cache: 'no-store'}); if (!r.ok) throw new Error(`Adaptation status failed: ${r.status}`); return r.json(); },
    async metricHistory(windowSeconds = 300) { const r = await fetch(`/v1/operational/metrics/history?window_seconds=${windowSeconds}`, {cache: 'no-store'}); if (!r.ok) throw new Error(`Metric history failed: ${r.status}`); return r.json(); },
    async deceptionHealth() { const r = await fetch('/v1/deception/health', {cache: 'no-store'}); if (!r.ok) throw new Error(`Deception health failed: ${r.status}`); return r.json(); },
    async deceptionEvidence() { const r = await fetch('/v1/deception/evidence?limit=100&offset=0', {cache: 'no-store'}); if (!r.ok) throw new Error(`Deception evidence failed: ${r.status}`); return r.json(); },
    async runDemo(payload) {
      const r = await fetch('/v1/demo/run', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)});
      if (!r.ok) { const error = await r.json().catch(() => ({})); throw new Error(error.detail || error.message || `Demo run failed: ${r.status}`); }
      return r.json();
    },
  };

  function isOperationalMode() { return state.lastHealth?.mode === 'LIVE_OPERATIONAL_V1'; }
  function text(node, value) { if (node) node.textContent = value == null ? '—' : String(value); }
  function shortHash(value) { if (!value || value.length < 12) return value || '—'; return `${value.slice(0, 8)}…${value.slice(-4)}`; }
  function actionClass(value) { const a = String(value || '').toLowerCase(); return a.includes('block') ? 'tag-danger' : a.includes('rate') ? 'tag-warning' : a.includes('monitor') ? 'tag-positive' : 'tag-neutral'; }
  function sourceLabel(record) { return record?.source_label || record?.source_provenance || 'UNKNOWN'; }
  function sourceProvenance(record) { return record?.source_provenance || (sourceLabel(record) === 'LIVE_PACKET_OBSERVATION' ? 'ACTUAL_LIVE' : sourceLabel(record) === 'OFFLINE_REPLAY' ? 'OFFLINE_REPLAY' : 'UNKNOWN'); }
  function formatAxisValue(value, span) {
    if (!Number.isFinite(value)) return '—';
    if (span < 0.05) return value.toFixed(4);
    if (span < 1) return value.toFixed(3);
    if (span < 10) return value.toFixed(1);
    return String(Math.round(value));
  }

  function renderHealth(health) {
    state.lastHealth = health;
    const healthy = health.status === 'HEALTHY';
    const operational = health.mode === 'LIVE_OPERATIONAL_V1';
    $('status-dot').className = `dot ${healthy ? '' : 'degraded'}`;
    text($('status-text'), healthy ? 'CONNECTED' : 'DEGRADED');
    text($('bar-api-status'), healthy ? 'Connected · poll 3s' : 'Degraded');
    text($('bar-mode'), health.mode || 'OFFLINE_DEMO');
    text($('bar-action-mode'), health.action_mode || 'SIMULATED_OFFLINE');
    const count = operational ? (health.event_count ?? state.operationalEventsTotal) : (health.persistence?.event_count ?? 0);
    text($('bar-store-status'), operational ? `SQLite · ${count} ops events` : (health.persistence ? `SQLite · ${count} events` : 'SQLite'));
    text($('overview-api'), healthy ? 'Connected' : 'Degraded');
    text($('overview-store'), operational ? `SQLite · ${count} operational records` : (health.persistence ? `SQLite · ${count} records` : 'Persistence unavailable'));
    $('overview-status-dot').className = `dot ${healthy ? '' : 'degraded'}`;
    text($('overview-freshness'), healthy ? 'Fresh read' : 'Stale or degraded');
    text($('overview-updated'), new Date().toISOString().replace('T', ' ').slice(0, 19) + 'Z');
    const demoBtn = $('btn-open-run-demo');
    const simBtn = $('btn-policy-simulation');
    if (demoBtn) {
      demoBtn.disabled = operational;
      demoBtn.title = operational ? 'Offline fixture demo is only available in OFFLINE_DEMO mode' : '';
    }
    if (simBtn) {
      simBtn.disabled = operational;
      simBtn.title = operational ? 'Policy simulation is only available in OFFLINE_DEMO mode' : '';
    }
  }

  function renderOperationalHealth(health) {
    const runtime = health || {};
    const operational = isOperationalMode() || runtime.inference_mode === 'LIVE_OPERATIONAL_V1';
    text($('hdr-mode'), runtime.inference_mode || state.lastHealth?.mode || 'OFFLINE_DEMO');
    text($('hdr-action-mode'), runtime.action_mode || 'SIMULATED_OFFLINE');
    text($('overview-runtime'), runtime.runtime_state || runtime.collector_state || 'Not running');
    text($('overview-capture'), runtime.collector_state || 'Capture unavailable');
    text($('overview-detector'), runtime.model_status || 'Offline fixture');
    text($('overview-provenance'), runtime.source_provenance || runtime.source_label || 'UNKNOWN');
    const counts = runtime.packet_counts || {};
    text($('monitor-submitted'), counts.submitted ?? 'UNKNOWN');
    text($('monitor-processed'), counts.processed ?? 'UNKNOWN');
    text($('monitor-drops'), counts.application_drops ?? 'UNKNOWN');
    text($('monitor-kernel-drops'), counts.kernel_drops ?? 'UNKNOWN');
    text($('monitor-queue'), runtime.queue_depth ?? 'UNKNOWN');
    text($('monitor-windows'), runtime.active_feature_windows ?? 'UNKNOWN');
    text($('monitor-source'), runtime.source_provenance || 'UNKNOWN');
    text($('monitor-interface'), runtime.capture_interface || 'UNKNOWN');
    text($('monitor-filter'), runtime.capture_filter || 'UNKNOWN');
    text($('monitor-observed'), runtime.last_observed_packet_timestamp_utc || 'UNKNOWN');
    text($('monitor-processed-at'), runtime.last_processed_timestamp_utc || 'UNKNOWN');
    text($('detection-model'), runtime.model_status || 'Artifact required');
    text($('detection-schema'), runtime.feature_schema || 'LIVE_OPERATIONAL_V1_FEATURES');
    text($('detection-version'), runtime.model_version || 'UNKNOWN');
    text($('detection-artifact'), runtime.artifact_sha256 ? shortHash(runtime.artifact_sha256) : 'UNKNOWN');
    const latest = state.operationalEvents[0];
    const scoreVal = typeof latest?.detector?.score === 'number' ? latest.detector.score : runtime.detector?.score;
    const threshVal = typeof latest?.detector?.threshold === 'number' ? latest.detector.threshold : runtime.detector?.threshold;
    text($('detection-score'), typeof scoreVal === 'number' ? `${scoreVal.toFixed(6)}${typeof threshVal === 'number' ? ` (threshold ${threshVal.toFixed(6)})` : ''}` : 'Not available');
    text($('detection-policy'), latest?.policy?.action_proposed || runtime.policy?.proposed_action || 'Not available');
    const prov = latest ? sourceProvenance(latest) : (runtime.source_provenance || 'UNKNOWN');
    const eventTotal = runtime.event_count ?? state.operationalEventsTotal ?? 0;
    const adaptationNote = state.adaptationStatus ? ` · RQ3 ${state.adaptationStatus.gate_status || 'DEFERRED'}` : '';
    const status = `LIVE_OPERATIONAL_V1: ${eventTotal} events · ${runtime.enforcement_status || 'NOT_AUTHORIZED'} · ${prov}${adaptationNote}`;
    text($('operational-status'), status);
    const bannerSource = latest ? sourceProvenance(latest) : (operational ? (runtime.source_provenance || 'UNKNOWN') : 'OFFLINE_REPLAY');
    const bannerDetail = latest ? 'validated operational records' : (operational ? `operational runtime (${runtime.runtime_state || 'STOPPED'})` : 'frozen fixture records');
    text($('source-banner'), `${bannerSource} · ${bannerDetail}`);
  }

  function renderOverviewMetrics(events, total) {
    if (isOperationalMode()) {
      const all = state.operationalEvents || [];
      const count = (predicate) => all.filter(predicate).length;
      text($('metric-total-events'), state.operationalEventsTotal ?? all.length);
      text($('metric-total-label'), 'operational event records');
      text($('metric-monitor-count'), count((e) => String(e.policy?.action_proposed || '').includes('MONITOR')));
      text($('metric-ratelimit-count'), count((e) => String(e.policy?.action_proposed || '').includes('RATE_LIMIT')));
      text($('metric-block-count'), count((e) => String(e.policy?.action_proposed || '').includes('BLOCK')));
      text($('metric-agree-count'), 'N/A');
      text($('metric-disagree-count'), 'N/A');
      text($('hdr-event-count'), state.operationalEventsTotal ?? all.length);
      return;
    }
    text($('metric-total-label'), 'offline event records');
    const all = events || [];
    const count = (predicate) => all.filter(predicate).length;
    text($('metric-total-events'), total ?? all.length);
    text($('metric-monitor-count'), count((e) => String(e.final_action || '').includes('MONITOR')));
    text($('metric-ratelimit-count'), count((e) => String(e.final_action || '').includes('RATE_LIMIT')));
    text($('metric-block-count'), count((e) => String(e.final_action || '').includes('BLOCK')));
    text($('metric-agree-count'), count((e) => e.detector_results?.detector_consensus?.c === 1));
    text($('metric-disagree-count'), count((e) => e.detector_results?.detector_consensus?.c === 0));
    text($('hdr-event-count'), total ?? all.length);
  }

  function createActivity(record, operational) {
    const row = document.createElement('button'); row.type = 'button'; row.className = 'activity-row';
    const dot = document.createElement('span'); dot.className = 'activity-dot'; row.appendChild(dot);
    const copy = document.createElement('span'); copy.className = 'activity-copy';
    const title = document.createElement('strong');
    if (operational) {
      const dev = record.feature_vector?.device_binding || 'Unknown endpoint';
      const act = record.policy?.action_proposed || 'MONITOR';
      title.textContent = `${dev} · ${act}`;
    } else {
      title.textContent = `${record.device_name || 'Unknown device'} · ${record.final_action || 'No action'}`;
    }
    copy.appendChild(title);
    const meta = document.createElement('span');
    meta.textContent = `${sourceProvenance(record)} · ${record.created_at_utc || 'time unavailable'}`;
    copy.appendChild(meta); row.appendChild(copy);
    const right = document.createElement('span'); right.className = 'activity-meta'; right.textContent = shortHash(record.event_id); row.appendChild(right);
    row.addEventListener('click', () => {
      if (operational) {
        selectOperationalEvent(record);
        switchView('events');
      } else {
        state.selectedEvent = record;
        renderSelectedEvent(record);
        switchView('offline');
      }
    });
    return row;
  }

  function renderRecentActivity(events) {
    const target = $('recent-activity'); target.replaceChildren();
    const operational = isOperationalMode();
    const list = operational ? (state.operationalEvents || []) : (events || []);
    if (!list.length) {
      const empty = document.createElement('div'); empty.className = 'empty-state';
      const title = document.createElement('strong'); title.textContent = operational ? 'No operational events recorded' : 'No demo events recorded';
      const body = document.createElement('span'); body.textContent = operational ? 'Start an operational replay or authorized source to persist scored windows.' : 'Run a governed fixture decision to create a local record.';
      empty.append(title, body); target.appendChild(empty); return;
    }
    list.slice(0, 6).forEach((event) => target.appendChild(createActivity(event, operational)));
  }

  function renderDecisionChart(events) {
    const target = $('decision-chart'); target.replaceChildren();
    const operational = isOperationalMode();
    const list = operational ? (state.operationalEvents || []) : (events || []);
    if (!list.length) {
      const empty = document.createElement('div'); empty.className = 'empty-state';
      const title = document.createElement('strong'); title.textContent = 'No retained timeline yet';
      const body = document.createElement('span'); body.textContent = operational ? 'Scored operational windows will populate this timeline from SQLite timestamps.' : 'Run the governed fixture to draw a chart from persisted event timestamps.';
      empty.append(title, body); target.appendChild(empty); return;
    }
    const width = 720, height = 276, pad = {left: 42, right: 20, top: 22, bottom: 34};
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('viewBox', `0 0 ${width} ${height}`); svg.classList.add('event-chart');
    for (let i = 0; i < 4; i += 1) { const y = pad.top + ((height - pad.top - pad.bottom) * i / 3); const line = document.createElementNS('http://www.w3.org/2000/svg', 'line'); line.setAttribute('x1', pad.left); line.setAttribute('x2', width - pad.right); line.setAttribute('y1', y); line.setAttribute('y2', y); line.classList.add('chart-grid'); svg.appendChild(line); }
    const times = list.map((e) => Date.parse(e.created_at_utc || '')).filter(Number.isFinite);
    const min = times.length ? Math.min(...times) : Date.now();
    const max = times.length ? Math.max(...times, min + 1000) : min + 1000;
    const maxCount = Math.max(1, list.length);
    const ordered = list.slice().reverse();
    const points = ordered.map((event, index) => {
      const ts = Date.parse(event.created_at_utc || '') || min + index;
      const x = pad.left + ((ts - min) / (max - min)) * (width - pad.left - pad.right);
      const y = height - pad.bottom - ((index + 1) / maxCount) * (height - pad.top - pad.bottom);
      return [x, y, event];
    });
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path'); path.classList.add('chart-line'); path.setAttribute('d', points.map((p, i) => `${i ? 'L' : 'M'} ${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join(' ')); svg.appendChild(path);
    points.forEach((point) => {
      const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      circle.classList.add('chart-point'); circle.setAttribute('cx', point[0]); circle.setAttribute('cy', point[1]); circle.setAttribute('r', '3.5');
      const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
      title.textContent = `${point[2].event_id || 'event'} · ${point[2].created_at_utc || ''}`;
      circle.appendChild(title);
      svg.appendChild(circle);
    });
    const label = document.createElementNS('http://www.w3.org/2000/svg', 'text'); label.classList.add('chart-label'); label.setAttribute('x', pad.left); label.setAttribute('y', height - 10);
    label.textContent = `${list.length} retained ${operational ? 'operational ' : ''}decisions · ${new Date(min).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit', second: '2-digit'})} → ${new Date(max).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit', second: '2-digit'})}`;
    svg.appendChild(label); target.appendChild(svg);
  }

  function renderMetricEmpty(targetId, title, body) {
    const target = $(targetId); if (!target) return; target.replaceChildren(); const empty = document.createElement('div'); empty.className = 'empty-state'; const heading = document.createElement('strong'); heading.textContent = title; const copy = document.createElement('span'); copy.textContent = body; empty.append(heading, copy); target.appendChild(empty);
  }

  function renderLineChart(targetId, series, options = {}) {
    const target = $(targetId); if (!target) return;
    const usable = (series || []).map((item, index) => ({
      ...item,
      values: (item.values || []).filter((point) => Number.isFinite(Date.parse(point.captured_at_utc || '')) && typeof point.value === 'number' && Number.isFinite(point.value)),
      index,
    })).filter((item) => item.values.length);
    if (!usable.length) {
      renderMetricEmpty(targetId, options.emptyTitle || 'No samples retained', options.emptyBody || 'The bounded sampler is idle or the metric is unavailable.');
      return;
    }
    const compact = options.compact === true;
    const width = 760;
    const height = compact ? 170 : 300;
    const pad = {left: 56, right: 18, top: 16, bottom: 34};
    const all = usable.flatMap((item) => item.values);
    const times = all.map((point) => Date.parse(point.captured_at_utc));
    const minTime = Math.min(...times);
    const maxTime = Math.max(...times, minTime + 1000);
    const rawMin = Math.min(...all.map((point) => point.value));
    const rawMax = Math.max(...all.map((point) => point.value));
    let minValue = 0;
    let maxValue = options.yMax || (rawMax > 0 ? rawMax * 1.15 : 1);
    if (options.autoRange) {
      const spread = rawMax - rawMin;
      const padVal = spread > 0 ? spread * 0.25 : Math.max(0.01, Math.abs(rawMax) * 0.15);
      minValue = Math.max(0, rawMin - padVal);
      maxValue = rawMax + padVal;
    }
    const span = Math.max(1e-9, maxValue - minValue);
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', options.ariaLabel || 'Metric chart');
    svg.classList.add('metric-chart');
    if (compact) svg.classList.add('compact');

    for (let i = 0; i < 4; i += 1) {
      const y = pad.top + ((height - pad.top - pad.bottom) * i / 3);
      const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      line.setAttribute('x1', pad.left); line.setAttribute('x2', width - pad.right); line.setAttribute('y1', y); line.setAttribute('y2', y);
      line.classList.add('metric-grid-line'); svg.appendChild(line);
      const tickVal = maxValue - (span * i / 3);
      const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      label.setAttribute('x', 4); label.setAttribute('y', y + 4); label.classList.add('metric-axis-label');
      label.textContent = formatAxisValue(tickVal, span);
      svg.appendChild(label);
    }
    const xLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    xLabel.setAttribute('x', pad.left); xLabel.setAttribute('y', height - 8); xLabel.classList.add('metric-axis-label');
    xLabel.textContent = new Date(minTime).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit', second: '2-digit'});
    svg.appendChild(xLabel);
    const xEnd = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    xEnd.setAttribute('x', width - pad.right); xEnd.setAttribute('y', height - 8); xEnd.setAttribute('text-anchor', 'end'); xEnd.classList.add('metric-axis-label');
    xEnd.textContent = new Date(maxTime).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit', second: '2-digit'});
    svg.appendChild(xEnd);

    const gapMs = typeof options.gapSeconds === 'number' ? options.gapSeconds * 1000 : null;
    usable.forEach((item, seriesIndex) => {
      const className = seriesIndex === 0 ? 'metric-series-primary' : seriesIndex === 1 ? 'metric-series-secondary' : 'metric-series-tertiary';
      const pointClass = seriesIndex === 0 ? 'metric-point-primary' : seriesIndex === 1 ? 'metric-point-secondary' : 'metric-point-tertiary';
      const points = item.values.map((point) => {
        const ts = Date.parse(point.captured_at_utc);
        const x = pad.left + ((ts - minTime) / (maxTime - minTime)) * (width - pad.left - pad.right);
        const y = height - pad.bottom - ((point.value - minValue) / span) * (height - pad.top - pad.bottom);
        return {x, y, ts, point};
      });
      const segments = [];
      points.forEach((pt, idx) => {
        if (idx === 0) {
          segments.push(`M ${pt.x.toFixed(2)} ${pt.y.toFixed(2)}`);
          return;
        }
        const prev = points[idx - 1];
        const sameBoundary = ['runtime_id', 'session_id', 'source_provenance'].every((key) => prev.point[key] === pt.point[key]);
        const withinGap = gapMs === null || (pt.ts - prev.ts) <= gapMs;
        segments.push(`${sameBoundary && withinGap ? 'L' : 'M'} ${pt.x.toFixed(2)} ${pt.y.toFixed(2)}`);
      });
      const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      path.classList.add(className);
      path.setAttribute('d', segments.join(' '));
      svg.appendChild(path);

      points.forEach(({x, y, point}) => {
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        const isAnomaly = point.anomaly === true;
        circle.classList.add(isAnomaly ? 'metric-point-anomaly' : pointClass);
        if (point.event) circle.classList.add('metric-point-clickable');
        circle.setAttribute('cx', x); circle.setAttribute('cy', y); circle.setAttribute('r', isAnomaly ? '4.5' : '3');
        const title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
        const unit = options.unit || point.unit || '';
        const extra = point.event ? ` · ${point.event.event_id}` : '';
        title.textContent = `${item.name}: ${point.value} ${unit} · ${point.captured_at_utc}${extra}`;
        circle.appendChild(title);
        if (point.event) {
          circle.addEventListener('click', () => { selectOperationalEvent(point.event); switchView('events'); });
        }
        svg.appendChild(circle);
      });
    });

    target.replaceChildren(svg);
    const legend = document.createElement('div');
    legend.className = 'chart-legend';
    usable.forEach((item, index) => {
      const entry = document.createElement('span');
      const swatch = document.createElement('i');
      swatch.className = `legend-swatch ${index === 1 ? 'secondary' : index > 1 ? 'tertiary' : ''}`;
      const label = document.createElement('span');
      label.textContent = item.name;
      entry.append(swatch, label);
      legend.appendChild(entry);
    });
    target.appendChild(legend);
  }

  function renderCategoryBars(targetId, counts, options = {}) {
    const target = $(targetId); if (!target) return; const entries = Object.entries(counts || {}).sort((a, b) => b[1] - a[1]); if (!entries.length) { renderMetricEmpty(targetId, options.emptyTitle || 'No categories retained', options.emptyBody || 'No recorded policy context is available.'); return; } const max = Math.max(...entries.map((entry) => entry[1]), 1); const wrap = document.createElement('div'); wrap.className = 'category-bars'; entries.slice(0, 8).forEach(([name, value], index) => { const row = document.createElement('div'); row.className = 'category-row'; const label = document.createElement('span'); label.textContent = name; const track = document.createElement('div'); track.className = 'category-track'; const fill = document.createElement('div'); fill.className = `category-fill ${index === 1 ? 'warning' : index > 1 ? 'negative' : ''}`; fill.style.width = `${Math.max(4, (value / max) * 100)}%`; track.appendChild(fill); const count = document.createElement('span'); count.className = 'category-count'; count.textContent = String(value); row.append(label, track, count); wrap.appendChild(row); }); target.replaceChildren(wrap);
  }

  function renderLatencyBars(targetId, history) {
    const values = ['latency_event_end_to_end_p50_ms', 'latency_event_end_to_end_p95_ms', 'latency_event_end_to_end_p99_ms'].map((name) => ({name: name.replace('latency_event_end_to_end_', '').replace('_ms', '').toUpperCase(), values: history?.series?.[name] || []}));
    renderLineChart(targetId, values, {compact: true, unit: 'ms', autoRange: true, gapSeconds: 5, ariaLabel: 'End-to-end latency percentiles'});
  }

  function renderMetricHistory(history) {
    state.metricHistory = history || null;
    const mixed = history?.source_provenance === 'MIXED';
    const series = mixed ? {} : (history?.series || {});
    const emptyBody = mixed ? 'Replay and live samples are retained separately and are not plotted together.' : 'Start the bounded operational runtime to populate this view.';
    const throughput = [{name: 'Submitted packets/s', values: series.submitted_packets_per_second || []}, {name: 'Processed packets/s', values: series.processed_packets_per_second || []}];
    renderLineChart('overview-throughput-chart', throughput, {unit: 'packets/s', gapSeconds: 5, ariaLabel: 'Submitted and processed packet rates', emptyTitle: mixed ? 'Mixed sources are not plotted together' : 'No operational samples retained', emptyBody});
    renderLineChart('monitor-throughput-chart', throughput, {unit: 'packets/s', gapSeconds: 5, ariaLabel: 'Submitted and processed packet rates', emptyTitle: mixed ? 'Mixed sources are not plotted together' : 'History unavailable', emptyBody: mixed ? emptyBody : 'No timestamped samples are retained for this source.'});
    const queue = [{name: 'Queue depth', values: series.queue_depth || []}, {name: 'Queue high-water', values: series.queue_high_water || []}];
    renderLineChart('monitor-queue-chart', queue, {compact: true, unit: 'packets', gapSeconds: 5, ariaLabel: 'Queue depth and high-water mark', emptyTitle: mixed ? 'Mixed sources are not plotted together' : 'No queue samples', emptyBody: mixed ? emptyBody : 'Queue depth appears when the operational sampler is running.'});
    renderLatencyBars('monitor-latency-chart', {series});

    const latest = (history?.items || []).slice().reverse();
    const latestMetric = (name) => latest.find((row) => row.metric_name === name);
    const appDrops = latestMetric('application_queue_drops');
    const kernelDrops = latestMetric('kernel_drops');
    text($('overview-history-window'), `${history?.window_seconds || 300} seconds`);
    text($('overview-history-retention'), history?.retention?.status === 'HEALTHY' ? `Bounded · ${history.retention.sample_count} samples` : 'Bounded · idle');
    text($('overview-submitted-rate'), throughput[0].values.length ? `${throughput[0].values.at(-1).value} packets/s` : 'UNKNOWN');
    text($('overview-processed-rate'), throughput[1].values.length ? `${throughput[1].values.at(-1).value} packets/s` : 'UNKNOWN');
    text($('monitor-history-status'), mixed ? 'Mixed sources · separated' : history?.status === 'ACTIVE' ? `${history.source_provenance || 'UNKNOWN'} · live samples` : 'Idle · no samples');
    text($('overview-throughput-status'), mixed ? 'Mixed sources · separated' : history?.status === 'ACTIVE' ? `${history.source_provenance || 'UNKNOWN'} · live samples` : 'Idle · no samples');
    text($('monitor-loss-status'), kernelDrops?.validity === 'VALID' ? 'Reported' : 'Kernel drops UNKNOWN');
    text($('monitor-latency-status'), series.latency_event_end_to_end_p50_ms?.length ? 'Measured · milliseconds' : 'No samples');
    const loss = $('monitor-loss-summary');
    if (loss) {
      loss.replaceChildren();
      [['Application drops', appDrops?.validity === 'VALID' ? appDrops.numeric_value : 'UNKNOWN'], ['Kernel drops', kernelDrops?.validity === 'VALID' ? kernelDrops.numeric_value : 'UNKNOWN']].forEach(([label, value]) => {
        const item = document.createElement('div');
        const name = document.createElement('span'); name.textContent = label;
        const amount = document.createElement('strong'); amount.textContent = String(value);
        item.append(name, amount); loss.appendChild(item);
      });
    }
  }

  function renderDetectionAnalytics(events) {
    const records = (events || []).filter((event) => typeof event.detector?.score === 'number' && typeof event.detector?.threshold === 'number');
    const ordered = records.slice().reverse();
    const sources = [...new Set(ordered.map((event) => sourceProvenance(event)))];
    const status = $('detection-history-status');
    if (status) status.textContent = ordered.length ? (sources.length === 1 ? `${sources[0]} · ${ordered.length} records` : 'Mixed sources · separated') : 'No samples';
    const chartRecords = sources.length === 1 ? ordered : [];
    renderLineChart(
      'detection-score-chart',
      [
        {
          name: 'Score',
          values: chartRecords.map((event) => ({
            captured_at_utc: event.created_at_utc,
            value: Number(event.detector.score.toFixed(6)),
            unit: 'score',
            anomaly: event.detector.score > event.detector.threshold,
            event,
          })),
        },
        {
          name: 'Threshold',
          values: chartRecords.map((event) => ({
            captured_at_utc: event.created_at_utc,
            value: Number(event.detector.threshold.toFixed(6)),
            unit: 'score',
            event,
          })),
        },
      ],
      {
        unit: 'score',
        autoRange: true,
        ariaLabel: 'Operational detector score and threshold',
        emptyTitle: sources.length > 1 ? 'Mixed sources are not plotted together' : 'No operational scores retained',
        emptyBody: 'Score history is shown only when source provenance is unambiguous.',
      },
    );
    const risks = {}; const actions = {};
    if (sources.length <= 1) {
      ordered.forEach((event) => {
        const risk = event.policy?.risk_context?.risk_level || 'UNKNOWN';
        const action = event.policy?.action_proposed || 'UNKNOWN';
        const mode = event.action_mode || 'SIMULATED_OFFLINE';
        const auth = event.enforcement_status || 'NOT_AUTHORIZED';
        risks[risk] = (risks[risk] || 0) + 1;
        actions[`${action} · ${mode} (${auth})`] = (actions[`${action} · ${mode} (${auth})`] || 0) + 1;
      });
    }
    renderCategoryBars('risk-chart', risks, {emptyTitle: sources.length > 1 ? 'Mixed sources are not aggregated' : 'No risk categories retained', emptyBody: 'Risk is categorical operator context, not a calibrated probability.'});
    renderCategoryBars('action-chart', actions, {emptyTitle: sources.length > 1 ? 'Mixed sources are not aggregated' : 'No policy outcomes retained', emptyBody: 'Proposed and simulated outcomes remain separate from applied actions.'});
  }

  function populateDevices(devices) {
    const select = $('filter-device'); if (!select) return;
    const list = isOperationalMode()
      ? [...new Set((state.operationalEvents || []).map((e) => e.feature_vector?.device_binding).filter(Boolean))]
      : (devices || []);
    select.replaceChildren();
    const all = document.createElement('option'); all.value = ''; all.textContent = 'All devices'; select.appendChild(all);
    list.forEach((device) => { const option = document.createElement('option'); option.value = device; option.textContent = device; select.appendChild(option); });
    select.value = state.filterDevice;
    text($('hdr-device-count'), list.length);
  }

  function renderSelectedOperationalEvent(event) {
    const panel = $('operational-event-detail');
    if (!panel) return;
    if (!event) {
      panel.hidden = true;
      return;
    }
    panel.hidden = false;
    state.selectedOperationalEvent = event;
    text($('bar-selected-event'), event.event_id || '—');
    text($('ops-det-event-id'), event.event_id || '—');
    const prov = sourceProvenance(event);
    const provTag = $('ops-det-provenance');
    if (provTag) {
      provTag.textContent = `${sourceLabel(event)} · ${prov}`;
      provTag.className = `tag ${prov === 'ACTUAL_LIVE' ? 'tag-positive' : 'tag-neutral'}`;
    }
    const fv = event.feature_vector || {};
    const det = event.detector || {};
    const pol = event.policy || {};
    const rc = pol.risk_context || {};
    const rec = event.action_receipt || {};
    text($('ops-det-created'), event.created_at_utc || '—');
    text($('ops-det-window'), `${fv.window_id || '—'} · flow ${fv.flow_id || '—'}`);
    text($('ops-det-session'), fv.capture_session_id || '—');
    text($('ops-det-device'), `${fv.device_binding || '—'} · iface ${fv.interface || '—'}`);
    text($('ops-det-feature-schema'), fv.feature_schema || '—');
    text($('ops-det-feature-digest'), shortHash(event.feature_digest_sha256));
    text($('ops-det-model'), `${det.model_version || '—'} (${det.training_provenance?.dataset_id || 'UNKNOWN'})`);
    const isAnomaly = typeof det.score === 'number' && typeof det.threshold === 'number' ? (det.score > det.threshold) : Boolean(det.anomaly);
    text($('ops-det-score'), typeof det.score === 'number' ? `${det.score.toFixed(6)} vs ${Number(det.threshold).toFixed(6)} (${isAnomaly ? 'ANOMALY' : 'NORMAL'})` : '—');
    text($('ops-det-policy'), `${pol.action_proposed || '—'} · ${rc.risk_level || 'UNKNOWN'} (validated=${String(rc.validated_for_action ?? false)})`);
    text($('ops-det-receipt'), `${rec.receipt_id || '—'} · ${rec.status || '—'} · ${rec.effect || '—'} · ${event.action_mode || 'SIMULATED_OFFLINE'}`);
    text($('ops-det-enforcement'), event.enforcement_status || 'NOT_AUTHORIZED');
    const correlatedStages = (state.operationalLifecycle || []).filter((item) => item.correlation_id === event.event_id || item.payload?.event_id === event.event_id);
    text($('ops-det-stages'), correlatedStages.length ? correlatedStages.map((s) => s.stage).join(' → ') : 'No correlated lifecycle stages');
    const grid = $('ops-det-features');
    if (grid) {
      grid.replaceChildren();
      const names = fv.feature_names || [];
      const vals = fv.features || [];
      names.forEach((fname, idx) => {
        const box = document.createElement('div'); box.className = 'feature-kv-item';
        const k = document.createElement('span'); k.textContent = fname; k.title = fname;
        const v = document.createElement('strong');
        const raw = vals[idx];
        v.textContent = typeof raw === 'number' ? (Number.isInteger(raw) ? String(raw) : raw.toFixed(4)) : '—';
        box.append(k, v);
        grid.appendChild(box);
      });
    }
  }

  function selectOperationalEvent(event) {
    state.selectedOperationalEvent = event;
    renderSelectedOperationalEvent(event);
    renderEventTable(state.events);
  }

  function renderSelectedEvent(event) {
    if (!event) { state.selectedEvent = null; ['insp-event-id','insp-input-hash','insp-if-score','insp-if-thresh','insp-if-dec','insp-ae-seed','insp-ae-score','insp-ae-thresh','insp-ae-dec','insp-c-val','insp-ctx-v','insp-ctx-d','insp-ctx-r','insp-ctx-preset','insp-p0-action','insp-p0-sev','insp-p1-action','insp-p1-sev','insp-p2-action','insp-p2-sev','prov-event-id','prov-created','prov-stages','prov-receipt','prov-source','prov-schema-hash'].forEach((id) => text($(id), '—')); text($('insp-event-id'), 'NO EVENT SELECTED'); text($('insp-final-action'), 'NO ACTION'); text($('receipt-status'), 'RECEIPT UNAVAILABLE'); $('insp-demotion-banner').hidden = true; if (!state.selectedOperationalEvent) text($('bar-selected-event'), 'None'); return; }
    state.selectedEvent = event; text($('insp-event-id'), event.event_id || 'TRANSIENT_RUN'); text($('insp-device-name'), event.device_name ? `(${event.device_name})` : ''); text($('bar-selected-event'), event.event_id || 'TRANSIENT_RUN');
    text($('insp-input-hash'), shortHash(event.canonical_input_hash)); const ifResult = event.detector_results?.isolation_forest || {}; const aeResult = event.detector_results?.autoencoder || {};
    text($('insp-if-score'), typeof ifResult.score === 'number' ? ifResult.score.toFixed(6) : '—'); text($('insp-if-thresh'), typeof ifResult.threshold === 'number' ? ifResult.threshold.toFixed(6) : '—'); text($('insp-if-dec'), ifResult.anomaly_decision === 1 ? 'ANOMALY (1)' : 'NORMAL (0)');
    text($('insp-ae-seed'), `Seed ${aeResult.seed ?? 42}`); text($('insp-ae-score'), typeof aeResult.score === 'number' ? aeResult.score.toFixed(6) : '—'); text($('insp-ae-thresh'), typeof aeResult.threshold === 'number' ? aeResult.threshold.toFixed(6) : '—'); text($('insp-ae-dec'), aeResult.anomaly_decision === 1 ? 'ANOMALY (1)' : 'NORMAL (0)');
    const consensus = event.detector_results?.detector_consensus?.c; text($('insp-c-val'), consensus === undefined ? '—' : `C = ${consensus}`); text($('insp-c-badge'), consensus === 1 ? 'C = 1 · agreement' : consensus === 0 ? 'C = 0 · disagreement' : 'No consensus');
    const context = event.context || {}; text($('insp-ctx-v'), context.vulnerability_score_v === undefined ? '—' : `V = ${context.vulnerability_score_v}`); text($('insp-ctx-d'), context.device_criticality_d === undefined ? '—' : `D = ${context.device_criticality_d}`); text($('insp-ctx-r'), context.composite_risk_r === undefined ? '—' : `R = ${context.composite_risk_r}`); text($('insp-ctx-preset'), context.preset || 'Explicit');
    const decisions = event.policy_decisions || {}, severities = event.policy_severities || {}; text($('insp-p0-action'), decisions.P0 || '—'); text($('insp-p0-sev'), severities.P0 ?? '—'); text($('insp-p1-action'), decisions.P1 || '—'); text($('insp-p1-sev'), severities.P1 ?? '—'); text($('insp-p2-action'), decisions.P2 || '—'); text($('insp-p2-sev'), severities.P2 ?? '—');
    if (decisions.P1 && decisions.P2 && decisions.P1 !== decisions.P2) { $('insp-demotion-banner').hidden = false; text($('demotion-text'), `P2 demoted ${decisions.P1} to ${decisions.P2} after model disagreement.`); } else { $('insp-demotion-banner').hidden = true; }
    text($('insp-final-action'), event.final_action || 'NO ACTION'); text($('receipt-status'), event.action_receipt?.status === 'SIMULATED' ? 'Receipt: simulated' : 'Receipt unavailable'); text($('prov-event-id'), event.event_id || '—'); text($('prov-created'), event.created_at_utc || '—'); text($('prov-receipt'), event.action_receipt?.action_id || event.action_receipt?.receipt_id || '—'); text($('prov-source'), `${sourceLabel(event)} · ${sourceProvenance(event)}`); text($('prov-schema-hash'), shortHash(event.feature_schema_hash || event.feature_vector?.feature_schema || '—'));
    fetch(`/v1/stages?correlation_id=${encodeURIComponent(event.event_id || '')}&limit=6`, {cache: 'no-store'}).then((r) => r.ok ? r.json() : null).then((history) => text($('prov-stages'), history?.items?.length ? history.items.map((item) => item.stage).join(' → ') : 'Not available for legacy event')).catch(() => text($('prov-stages'), 'Unavailable'));
  }

  function renderEventTable(events) {
    const body = $('event-table-body'); body.replaceChildren();
    if (isOperationalMode()) {
      text($('events-col-c'), 'Score');
      text($('events-col-r'), 'Risk');
      const filtered = (state.operationalEvents || []).filter((event) => {
        const dev = event.feature_vector?.device_binding || '';
        const act = event.policy?.action_proposed || '';
        const src = sourceLabel(event);
        if (state.filterDevice && dev !== state.filterDevice) return false;
        if (state.filterAction && !act.includes(state.filterAction)) return false;
        if (state.filterSource && src !== state.filterSource) return false;
        return true;
      });
      if (!filtered.length) {
        const row = document.createElement('tr'); const cell = document.createElement('td'); cell.colSpan = 8;
        const empty = document.createElement('div'); empty.className = 'empty-state';
        const title = document.createElement('strong'); title.textContent = state.filterDevice || state.filterAction || state.filterSource ? 'NO MATCHING OPERATIONAL EVENTS' : 'NO OPERATIONAL EVENTS RECORDED';
        const desc = document.createElement('span'); desc.textContent = state.filterDevice || state.filterAction || state.filterSource ? 'Adjust filters to view other events.' : 'Start an operational replay or authorized source to persist operational events.';
        empty.append(title, desc); cell.appendChild(empty); row.appendChild(cell); body.appendChild(row); return;
      }
      filtered.forEach((event) => {
        const row = document.createElement('tr');
        if (state.selectedOperationalEvent?.event_id === event.event_id) row.className = 'selected';
        const score = typeof event.detector?.score === 'number' ? event.detector.score.toFixed(4) : '—';
        const risk = event.policy?.risk_context?.risk_level || 'UNKNOWN';
        const action = event.policy?.action_proposed || 'MONITOR';
        const values = [
          event.created_at_utc ? event.created_at_utc.replace('T', ' ').slice(0, 19) : '—',
          event.feature_vector?.device_binding || '—',
          `${sourceLabel(event)} (${sourceProvenance(event)})`,
          score,
          risk,
          event.policy?.policy_version || '—',
          `${action} (${event.action_mode || 'SIMULATED_OFFLINE'})`,
          shortHash(event.event_id),
        ];
        values.forEach((value, index) => {
          const cell = document.createElement('td');
          if (index === 6) {
            const tag = document.createElement('span'); tag.className = `tag ${actionClass(value)}`; tag.textContent = String(value); cell.appendChild(tag);
          } else {
            cell.textContent = String(value);
          }
          row.appendChild(cell);
        });
        row.addEventListener('click', () => selectOperationalEvent(event));
        body.appendChild(row);
      });
      return;
    }
    text($('events-col-c'), 'C');
    text($('events-col-r'), 'R');
    const filtered = (events || []).filter((event) => (!state.filterSource || sourceLabel(event) === state.filterSource));
    if (!filtered.length) { const row = document.createElement('tr'); const cell = document.createElement('td'); cell.colSpan = 8; const empty = document.createElement('div'); empty.className = 'empty-state'; const title = document.createElement('strong'); title.textContent = state.filterDevice || state.filterAction || state.filterSource ? 'NO MATCHING DEMO EVENTS' : 'NO DEMO EVENTS RECORDED'; const desc = document.createElement('span'); desc.textContent = state.filterDevice || state.filterAction || state.filterSource ? 'Adjust filters to view other events.' : 'Run a governed fixture decision to create a local record.'; empty.append(title, desc); cell.appendChild(empty); row.appendChild(cell); body.appendChild(row); return; }
    filtered.forEach((event) => { const row = document.createElement('tr'); if (state.selectedEvent?.event_id === event.event_id) row.className = 'selected'; const values = [event.created_at_utc ? event.created_at_utc.replace('T', ' ').slice(0, 19) : '—', event.device_name || '—', sourceLabel(event), event.detector_results?.detector_consensus?.c ?? '—', event.context?.composite_risk_r ?? '—', event.policy_decisions?.P2 || '—', event.final_action || '—', shortHash(event.event_id)]; values.forEach((value, index) => { const cell = document.createElement('td'); cell.textContent = String(value); if (index === 6) { const tag = document.createElement('span'); tag.className = `tag ${actionClass(value)}`; tag.textContent = String(value); cell.replaceChildren(tag); } row.appendChild(cell); }); row.addEventListener('click', () => renderSelectedEvent(event)); body.appendChild(row); });
  }

  function renderOperationalTables() {
    const detection = $('detection-events-body'); detection.replaceChildren();
    state.operationalEvents.slice(0, 20).forEach((event) => {
      const row = document.createElement('tr');
      const score = typeof event.detector?.score === 'number' ? event.detector.score.toFixed(6) : '—';
      [event.created_at_utc || '—', `${sourceLabel(event)} (${sourceProvenance(event)})`, event.feature_vector?.window_id || '—', score, event.policy?.action_proposed || '—', `${event.action_mode || 'SIMULATED_OFFLINE'} · ${event.enforcement_status || 'NOT_AUTHORIZED'}`].forEach((value) => {
        const cell = document.createElement('td'); cell.textContent = String(value); row.appendChild(cell);
      });
      row.addEventListener('click', () => { selectOperationalEvent(event); switchView('events'); });
      detection.appendChild(row);
    });
    const actions = $('actions-table-body'); actions.replaceChildren(); $('actions-empty').hidden = state.operationalActions.length > 0;
    state.operationalActions.slice(0, 100).forEach((event) => {
      const row = document.createElement('tr');
      [event.recorded_at_utc || '—', event.action || event.requested_action || '—', event.state || '—', event.owner || event.action_id || '—', event.execution_mode || 'SIMULATED_OFFLINE', event.detail || '—'].forEach((value) => {
        const cell = document.createElement('td'); cell.textContent = String(value); row.appendChild(cell);
      });
      actions.appendChild(row);
    });
    const lifecycleBody = $('lifecycle-table-body');
    const lifecycleEmpty = $('lifecycle-empty');
    const lifecycleCount = $('lifecycle-count-tag');
    if (lifecycleBody && lifecycleEmpty) {
      lifecycleBody.replaceChildren();
      const items = (state.operationalLifecycle || []).slice().reverse().slice(0, 100);
      lifecycleEmpty.hidden = items.length > 0;
      text(lifecycleCount, `${(state.operationalLifecycle || []).length} stages`);
      items.forEach((item) => {
        const row = document.createElement('tr');
        const detail = item.payload?.event_id ? `${item.payload.event_id}` : (item.payload?.action_id || '—');
        [item.recorded_at_utc || '—', item.stage || '—', shortHash(item.correlation_id), detail].forEach((value) => {
          const cell = document.createElement('td'); cell.textContent = String(value); row.appendChild(cell);
        });
        lifecycleBody.appendChild(row);
      });
    }
  }

  async function renderDeception() {
    try {
      const [health, evidence] = await Promise.all([api.deceptionHealth(), api.deceptionEvidence()]);
      text($('deception-state'), health.state || 'STOPPED');
      text($('deception-integrity'), evidence.integrity || 'UNKNOWN');
      text($('deception-count'), evidence.total_count || 0);
      const body = $('deception-table-body'); body.replaceChildren();
      $('deception-empty').hidden = (evidence.items || []).length > 0;
      (evidence.items || []).forEach((item) => {
        const row = document.createElement('tr');
        [item.created_at_utc || item.started_at_utc || '—', item.protocol || '—', item.session_id || '—', item.source || item.source_ip || '—', item.integrity || evidence.integrity || 'UNKNOWN'].forEach((value) => {
          const cell = document.createElement('td'); cell.textContent = String(value); row.appendChild(cell);
        });
        body.appendChild(row);
      });
    } catch (_) {
      text($('deception-state'), 'UNKNOWN'); text($('deception-integrity'), 'UNKNOWN');
    }
  }

  function switchView(view) { const name = view || 'overview'; document.querySelectorAll('[data-view-panel]').forEach((panel) => panel.classList.toggle('active', panel.dataset.viewPanel === name)); document.querySelectorAll('.nav-link').forEach((link) => link.classList.toggle('active', link.dataset.view === name)); if (history.replaceState) history.replaceState(null, '', `#${name}`); }

  async function refreshData() {
    if (state.refreshInProgress || document.hidden) return;
    state.refreshInProgress = true;
    let reachable = false;
    try {
      const selectedWindow = Number($('monitor-window')?.value || 300);
      const health = await api.getHealth();
      reachable = true;
      state.lastHealth = health;
      const operational = health.mode === 'LIVE_OPERATIONAL_V1';
      const [devices, events, operationalHealth, operationalEvents, operationalActions, metricHistory, lifecycleResp, adaptationResp] = await Promise.all([
        api.getDevices().catch(() => []),
        api.listEvents(state.filterDevice, state.filterAction).catch(() => ({items: [], total_count: 0})),
        api.operationalHealth().catch(() => ({})),
        api.operationalEvents().catch(() => ({items: [], total_count: 0})),
        api.operationalActions().catch(() => ({items: []})),
        api.metricHistory(selectedWindow).catch(() => ({status: 'UNAVAILABLE', series: {}, items: [], retention: {status: 'UNAVAILABLE'}})),
        operational ? api.operationalLifecycle(100).catch(() => ({items: []})) : Promise.resolve({items: []}),
        operational ? api.adaptationStatus().catch(() => null) : Promise.resolve(null),
      ]);
      state.devices = devices || [];
      state.events = events.items || [];
      state.eventsTotal = events.total_count || 0;
      state.operationalEvents = operationalEvents.items || [];
      state.operationalEventsTotal = operationalEvents.total_count ?? state.operationalEvents.length;
      state.operationalActions = operationalActions.items || [];
      state.operationalLifecycle = lifecycleResp.items || [];
      state.adaptationStatus = adaptationResp;
      renderHealth(health);
      renderOperationalHealth({...operationalHealth, event_count: state.operationalEventsTotal});
      renderMetricHistory(metricHistory);
      renderDetectionAnalytics(state.operationalEvents);
      populateDevices(state.devices);
      renderOverviewMetrics(state.events, state.eventsTotal);
      renderRecentActivity(state.events);
      renderDecisionChart(state.events);
      renderEventTable(state.events);
      renderOperationalTables();
      renderDeception();
      if (operational) {
        const selectedOps = state.selectedOperationalEvent && state.operationalEvents.find((event) => event.event_id === state.selectedOperationalEvent.event_id);
        renderSelectedOperationalEvent(selectedOps || state.operationalEvents[0] || null);
        text($('pipeline-failure-status'), operationalHealth.failure_reason ? `Runtime failure: ${operationalHealth.failure_reason}` : 'Failures: none recorded');
      } else {
        const selected = state.selectedEvent && state.events.find((event) => event.event_id === state.selectedEvent.event_id);
        renderSelectedEvent(selected || state.events[0] || null);
        const failureResponse = await fetch('/v1/failures?limit=1', {cache: 'no-store'}).catch(() => null);
        const failureData = failureResponse?.ok ? await failureResponse.json() : {items: []};
        const failure = failureData.items?.[0];
        text($('pipeline-failure-status'), failure ? `Latest failure recorded: ${failure.failure_stage} · ${failure.correlation_id}` : 'Failures: none recorded');
      }
    } catch (_) {
      $('status-dot').className = `dot ${reachable ? 'degraded' : 'offline'}`;
      text($('status-text'), reachable ? 'DEGRADED' : 'OFFLINE');
      text($('bar-api-status'), reachable ? 'Connected · data unavailable' : 'API offline');
      text($('bar-store-status'), 'Unavailable');
      text($('pipeline-failure-status'), 'Failure history unavailable');
    } finally {
      state.refreshInProgress = false;
    }
  }

  async function refreshLab() {
    if (isOperationalMode()) {
      text($('lab-status'), 'OFFLINE_DEMO_ONLY'); text($('lab-session'), '—'); text($('lab-count'), '0'); text($('lab-time'), '—');
      text($('lab-packets'), 'Offline lab observation panel is inactive in LIVE_OPERATIONAL_V1 mode.');
      text($('lab-devices'), 'Operational telemetry is displayed on Overview, Network Monitoring, Detection, and Event Explorer.');
      return;
    }
    const setUnavailable = () => { text($('lab-status'), 'NOT_AVAILABLE'); text($('lab-session'), '—'); text($('lab-count'), '0'); text($('lab-time'), '—'); text($('lab-packets'), 'No packet observations.'); text($('lab-devices'), 'No discovered devices.'); };
    try { const r = await fetch('/v1/lab/observation', {cache: 'no-store'}); if (!r.ok) throw new Error('unavailable'); const data = await r.json(); text($('lab-status'), data.status || 'UNKNOWN'); text($('lab-session'), data.session_id || '—'); text($('lab-count'), data.packet_count ?? 0); text($('lab-time'), data.last_event_utc || '—'); text($('lab-packets'), data.packets?.length ? data.packets.map((packet) => `${packet.timestamp_utc} · ${packet.src_ip || packet.src_mac || '?'} → ${packet.dst_ip || packet.dst_mac || '?'} · ${packet.protocol || '?'}`).join(' | ') : 'No packet observations.'); text($('lab-devices'), data.devices?.length ? `Devices: ${data.devices.map((device) => `${device.mac} (${device.ips?.join(', ') || 'no IP'})`).join(' | ')}` : 'No discovered devices.'); } catch (_) { setUnavailable(); }
  }

  async function refreshShadow() {
    if (isOperationalMode()) {
      text($('shadow-status'), 'OFFLINE_DEMO_ONLY'); text($('shadow-result'), 'Offline experimental shadow endpoints are inactive in LIVE_OPERATIONAL_V1 mode.');
      text($('shadow-v2-status'), 'OFFLINE_DEMO_ONLY'); text($('shadow-v2-result'), 'Operational 18-feature scores appear in Detection and Policy.');
      return;
    }
    for (const [url, statusId, resultId] of [['/v1/lab/shadow', 'shadow-status', 'shadow-result'], ['/v1/lab/shadow-v2', 'shadow-v2-status', 'shadow-v2-result']]) { try { const r = await fetch(url, {cache: 'no-store'}); if (!r.ok) throw new Error('unavailable'); const data = await r.json(); text($(statusId), data.status || 'NOT_AVAILABLE'); const row = data.items?.[0]; text($(resultId), row ? `${row.source || 'experimental'} · ${row.window_id || row.session_id || 'window unavailable'} · ${row.decision || 'score unavailable'} · SHADOW_NO_ACTION` : 'No experimental scores available.'); } catch (_) { text($(statusId), 'NOT_AVAILABLE'); text($(resultId), 'No experimental scores available.'); } }
  }

  function closeModal() { const modal = $('run-demo-modal'); modal.classList.remove('open'); modal.setAttribute('aria-hidden', 'true'); $('btn-open-run-demo').focus(); }
  function wire() {
    document.querySelectorAll('.nav-link').forEach((button) => button.addEventListener('click', () => switchView(button.dataset.view)));
    document.querySelectorAll('[data-view-target]').forEach((button) => button.addEventListener('click', () => switchView(button.dataset.viewTarget)));
    $('btn-refresh').addEventListener('click', refreshData);
    $('monitor-window')?.addEventListener('change', refreshData);
    $('filter-device').addEventListener('change', (event) => { state.filterDevice = event.target.value; refreshData(); });
    $('filter-action').addEventListener('change', (event) => { state.filterAction = event.target.value; refreshData(); });
    $('filter-source').addEventListener('change', (event) => { state.filterSource = event.target.value; renderEventTable(state.events); });
    $('btn-clear-filters').addEventListener('click', () => { state.filterDevice = ''; state.filterAction = ''; state.filterSource = ''; $('filter-device').value = ''; $('filter-action').value = ''; $('filter-source').value = ''; refreshData(); });
    $('btn-open-run-demo').addEventListener('click', () => { if (isOperationalMode()) return; $('run-demo-modal').classList.add('open'); $('run-demo-modal').setAttribute('aria-hidden', 'false'); $('demo-seed').focus(); });
    $('btn-close-modal').addEventListener('click', closeModal); $('btn-cancel-modal').addEventListener('click', closeModal);
    $('run-demo-modal').addEventListener('click', (event) => { if (event.target === $('run-demo-modal')) closeModal(); });
    $('btn-policy-simulation').addEventListener('click', async () => {
      if (isOperationalMode()) return;
      const output = $('policy-simulation-result'); output.hidden = false; text(output, 'POLICY_SIMULATION — evaluating hypothetical decisions…');
      try { const r = await fetch('/v1/demo/policy-simulation', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({if_decision: 1, ae_decision: 0, vulnerability: 1, importance: 1, persist: true})}); if (!r.ok) throw new Error('unavailable'); const result = await r.json(); text(output, `POLICY_SIMULATION — hypothetical IF=1, AE=0, V=1, D=1; no model inference or scores. P0 ${result.policy_decisions.P0} · P1 ${result.policy_decisions.P1} · P2 ${result.policy_decisions.P2}. Stored hypothetical simulation; no network enforcement.`); } catch (_) { text(output, 'POLICY_SIMULATION unavailable — no result recorded.'); }
    });
    $('btn-execute-demo').addEventListener('click', async () => {
      if (isOperationalMode()) return;
      const button = $('btn-execute-demo'); button.disabled = true; text(button, 'RUNNING...');
      try { const result = await api.runDemo({ae_seed: Number($('demo-seed').value), context_preset: $('demo-preset').value, policy: $('demo-policy').value, row_index: Number($('demo-row-idx').value), persist: true}); closeModal(); await refreshData(); if (result.decision_record) { renderSelectedEvent(result.decision_record); switchView('offline'); } } catch (error) { text($('pipeline-failure-status'), `Demo execution error: ${error.message}`); } finally { button.disabled = false; text(button, 'Run evaluation'); }
    });
  }

  async function init() {
    wire();
    const initial = location.hash.slice(1);
    if (initial) switchView(initial);
    await refreshData();
    await Promise.all([refreshLab(), refreshShadow()]);
    state.pollTimer = window.setInterval(() => {
      if (!document.hidden) {
        refreshData();
        if (!isOperationalMode()) {
          refreshLab();
          refreshShadow();
        }
      }
    }, 3000);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshData(); });
  }
  init();
}());
