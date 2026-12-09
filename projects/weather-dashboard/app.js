/* DeskMon weather dashboard — laptop local viewer */
const DESKMON = 'http://127.0.0.1:8777/weather';
const REFRESH_MS = 60000;

const el = (id) => document.getElementById(id);

const AQI_BANDS = [
  { max: 50, level: '优', color: '#34d399', marker: 8 },
  { max: 100, level: '中等', color: '#fbbf24', marker: 25 },
  { max: 150, level: '对敏感人群不健康', color: '#fb923c', marker: 41 },
  { max: 200, level: '不健康', color: '#f87171', marker: 58 },
  { max: 300, level: '非常不健康', color: '#c084fc', marker: 75 },
  { max: Infinity, level: '危险', color: '#7f1d1d', marker: 92 },
];

function aqiBand(aqi) {
  if (aqi == null || Number.isNaN(Number(aqi))) return null;
  return AQI_BANDS.find((b) => Number(aqi) <= b.max) || AQI_BANDS[AQI_BANDS.length - 1];
}

function fmt(n, digits = 1) {
  if (n == null || Number.isNaN(Number(n))) return '—';
  return Number(n).toFixed(digits).replace(/\.0$/, '');
}

function hourLabel(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return `${String(d.getHours()).padStart(2, '0')}:00`;
}

function periodOf(iso) {
  const h = new Date(iso).getHours();
  if (h >= 6 && h < 12) return '上午';
  if (h >= 12 && h < 18) return '下午';
  if (h >= 18 && h < 24) return '晚上';
  return '凌晨';
}

function setStatus(text, kind) {
  const node = el('status');
  node.textContent = text;
  node.className = 'pill' + (kind ? ` ${kind}` : '');
}

function showAlert(text) {
  const box = el('alert');
  if (!text) {
    box.classList.add('hidden');
    box.textContent = '';
    return;
  }
  box.textContent = text;
  box.classList.remove('hidden');
}

function metricRow(label, value) {
  return `<div><dt>${label}</dt><dd>${value}</dd></div>`;
}

function renderCurrent(data) {
  const loc = data.location || {};
  const cur = data.current || {};
  el('city').textContent = [loc.city, loc.region].filter(Boolean).join(' · ') || loc.country || '未知位置';
  el('temp').textContent = cur.temperature_c == null ? '--°' : `${fmt(cur.temperature_c)}°`;
  el('condition').textContent = cur.weather_text || '未知天气';
  el('source').textContent = data.source || '';
  el('metrics').innerHTML = [
    metricRow('体感温度', cur.apparent_c == null ? '—' : `${fmt(cur.apparent_c)} °C`),
    metricRow('湿度', cur.humidity_pct == null ? '—' : `${fmt(cur.humidity_pct, 0)} %`),
    metricRow('风速', cur.wind_kmh == null ? '—' : `${fmt(cur.wind_kmh)} km/h`),
    metricRow('气压', cur.pressure_hpa == null ? '—' : `${fmt(cur.pressure_hpa, 0)} hPa`),
    metricRow('降水', cur.precipitation_mm == null ? '—' : `${fmt(cur.precipitation_mm)} mm`),
    metricRow('紫外线', cur.uv_index == null ? '—' : fmt(cur.uv_index)),
  ].join('');
}

function renderAir(data) {
  const air = data.air || {};
  const aqi = air.us_aqi;
  const band = aqiBand(aqi);
  el('aqiValue').textContent = aqi == null ? '--' : String(aqi);
  el('aqiValue').style.color = band ? band.color : 'var(--ink)';
  el('aqiLevel').textContent = air.level || (band ? band.level : '—');
  el('aqiLevel').style.color = band ? band.color : 'var(--muted)';
  el('aqiStandard').textContent = data.aqi_standard || 'US EPA AQI';
  el('airMetrics').innerHTML = [
    metricRow('PM2.5', air.pm2_5 == null ? '—' : `${fmt(air.pm2_5)} µg/m³`),
    metricRow('PM10', air.pm10 == null ? '—' : `${fmt(air.pm10)} µg/m³`),
    metricRow('NO₂', air.no2 == null ? '—' : `${fmt(air.no2)} µg/m³`),
    metricRow('O₃', air.o3 == null ? '—' : `${fmt(air.o3)} µg/m³`),
    metricRow('SO₂', air.so2 == null ? '—' : `${fmt(air.so2)} µg/m³`),
    metricRow('CO', air.co == null ? '—' : `${fmt(air.co, 0)} µg/m³`),
  ].join('');
  el('aqiScale').style.setProperty('--marker', band ? `${band.marker}%` : '0%');
}

function renderAdvice(data) {
  const sections = (data.guidance && data.guidance.sections) || [];
  if (!sections.length) {
    el('advice').innerHTML = '<p class="muted">暂无建议数据。</p>';
    return;
  }
  el('advice').innerHTML = sections.map((sec) => {
    const items = (sec.items || []).map((item) => {
      const cls = item.current ? ' class="current"' : '';
      const text = item.zh || item.en || '';
      return `<li${cls}>${text}</li>`;
    }).join('');
    return `<div class="advice-section"><h3>${sec.title_zh || sec.title_en || '建议'}</h3><ul>${items}</ul></div>`;
  }).join('');
}

function renderHourly(data) {
  const rows = data.hourly || [];
  const nowKey = new Date().toISOString().slice(0, 13);
  const body = el('hourlyBody');
  if (!rows.length) {
    body.innerHTML = '<tr><td colspan="8" class="muted">暂无逐小时数据</td></tr>';
    el('hourlyNote').textContent = '';
    return;
  }
  body.innerHTML = rows.map((row) => {
    const t = row.time || '';
    const isNow = t.slice(0, 13) === nowKey;
    const isPast = !isNow && new Date(t).getTime() < Date.now();
    const aqi = row.us_aqi;
    const bad = aqi != null && Number(aqi) > 100;
    const cls = [isNow ? 'now' : '', isPast ? 'past' : '', bad ? 'bad' : ''].filter(Boolean).join(' ');
    return `<tr class="${cls}">
      <td>${hourLabel(t)}${isNow ? '  ←' : ''}</td>
      <td>${periodOf(t)}</td>
      <td>${row.weather_text || '未知'}</td>
      <td>${row.temperature_c == null ? '—' : fmt(row.temperature_c) + ' °C'}</td>
      <td>${row.humidity_pct == null ? '—' : fmt(row.humidity_pct, 0) + ' %'}</td>
      <td>${row.precip_prob_pct == null ? '—' : fmt(row.precip_prob_pct, 0) + ' %'}</td>
      <td>${row.pm2_5 == null ? '—' : fmt(row.pm2_5)}</td>
      <td class="aqi">${aqi == null ? '—' : aqi}</td>
    </tr>`;
  }).join('');
  el('hourlyNote').textContent = `共 ${rows.length} 条 · 当前小时高亮`;
}

function render(data) {
  renderCurrent(data);
  renderAir(data);
  renderAdvice(data);
  renderHourly(data);
  if (data.updated) {
    const d = new Date(data.updated * 1000);
    el('updated').textContent = `最近更新：${d.toLocaleString('zh-CN')}`;
  } else {
    el('updated').textContent = '';
  }
  if (data.err) showAlert(`天气数据警告：${data.err}`);
  else if (data.stale) showAlert('数据可能已过期，正在等待 DeskMon 刷新。');
  else showAlert('');
}

async function fetchDeskMon() {
  const res = await fetch(DESKMON, { cache: 'no-store' });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function fetchOpenMeteo() {
  // Fallback only used if DeskMon tunnel is down.
  const geoRes = await fetch('http://ip-api.com/json/?fields=status,country,regionName,city,lat,lon,timezone');
  const geo = await geoRes.json();
  if (geo.status !== 'success') throw new Error('定位失败');
  const { lat, lon, city, regionName, country } = geo;
  const [wx, air] = await Promise.all([
    fetch(`https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,surface_pressure,is_day,uv_index&hourly=temperature_2m,relative_humidity_2m,precipitation_probability,weather_code&timezone=auto&past_hours=6&forecast_hours=12`).then((r) => r.json()),
    fetch(`https://air-quality-api.open-meteo.com/v1/air-quality?latitude=${lat}&longitude=${lon}&current=pm2_5,pm10,us_aqi,european_aqi,nitrogen_dioxide,sulphur_dioxide,ozone,carbon_monoxide&hourly=pm2_5,pm10,us_aqi&timezone=auto&past_hours=6&forecast_hours=12`).then((r) => r.json()),
  ]);
  const codeMap = {0:'Clear sky',1:'Mainly clear',2:'Partly cloudy',3:'Overcast',45:'Fog',48:'Depositing rime fog',51:'Light drizzle',53:'Moderate drizzle',55:'Dense drizzle',61:'Slight rain',63:'Moderate rain',65:'Heavy rain',80:'Slight rain showers',81:'Moderate rain showers',82:'Violent rain showers',95:'Thunderstorm'};
  const cur = wx.current || {};
  const hourly = [];
  const times = (wx.hourly && wx.hourly.time) || [];
  const nowIdx = times.findIndex((t) => t.slice(0, 13) === new Date().toISOString().slice(0, 13));
  const start = Math.max(0, nowIdx - 6);
  for (let i = start; i < Math.min(times.length, start + 18); i++) {
    hourly.push({
      time: times[i],
      temperature_c: wx.hourly.temperature_2m[i],
      humidity_pct: wx.hourly.relative_humidity_2m[i],
      precip_prob_pct: wx.hourly.precipitation_probability[i],
      weather_code: wx.hourly.weather_code[i],
      weather_text: codeMap[wx.hourly.weather_code[i]] || 'Unknown',
      pm2_5: air.hourly && air.hourly.pm2_5 ? air.hourly.pm2_5[i] : null,
      pm10: air.hourly && air.hourly.pm10 ? air.hourly.pm10[i] : null,
      us_aqi: air.hourly && air.hourly.us_aqi ? air.hourly.us_aqi[i] : null,
    });
  }
  const aqi = air.current && air.current.us_aqi;
  const band = aqiBand(aqi);
  return {
    ok: true,
    source: 'Open-Meteo 直连回退（未连接台式机看板）',
    location: { city, region: regionName, country, lat, lon },
    current: {
      time: cur.time,
      temperature_c: cur.temperature_2m,
      humidity_pct: cur.relative_humidity_2m,
      apparent_c: cur.apparent_temperature,
      precipitation_mm: cur.precipitation,
      weather_code: cur.weather_code,
      weather_text: codeMap[cur.weather_code] || 'Unknown',
      wind_kmh: cur.wind_speed_10m,
      pressure_hpa: cur.surface_pressure,
      uv_index: cur.uv_index,
    },
    air: {
      pm2_5: air.current && air.current.pm2_5,
      pm10: air.current && air.current.pm10,
      us_aqi: aqi,
      no2: air.current && air.current.nitrogen_dioxide,
      so2: air.current && air.current.sulphur_dioxide,
      o3: air.current && air.current.ozone,
      co: air.current && air.current.carbon_monoxide,
      level: band ? band.level : null,
    },
    hourly,
    aqi_standard: 'US EPA AQI（回退数据）',
    guidance: { sections: [] },
    updated: Date.now() / 1000,
  };
}

async function load() {
  const btn = el('refreshBtn');
  btn.disabled = true;
  setStatus('刷新中…');
  try {
    let data;
    let via = 'deskmon';
    try {
      data = await fetchDeskMon();
      if (!data || data.ok === false) throw new Error(data && data.err ? data.err : '看板返回异常');
      setStatus('台式机链路正常', 'ok');
    } catch (deskErr) {
      via = 'open-meteo';
      setStatus('看板不可用，使用直连回退', 'warn');
      data = await fetchOpenMeteo();
      showAlert(`未能连接台式机看板（${deskErr.message}），已切换为 Open-Meteo 直连。两边同一网络并保持隧道时会自动恢复。`);
    }
    data._via = via;
    render(data);
    if (via === 'deskmon') setStatus('台式机链路正常', 'ok');
  } catch (err) {
    console.error(err);
    setStatus('加载失败', 'bad');
    showAlert(`加载失败：${err.message}`);
  } finally {
    btn.disabled = false;
  }
}

el('refreshBtn').addEventListener('click', load);
load();
setInterval(load, REFRESH_MS);
