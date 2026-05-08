/* ===================================================
   ShieldAI — popup.js  (Enhanced UI version)
   =================================================== */

const CIRCUMFERENCE = 2 * Math.PI * 80; // r=80 → ≈ 502.65
const API_BASE = "http://127.0.0.1:5000";

// DOM refs
const analyzeBtn  = document.getElementById('analyzeBtn');
const btnText     = analyzeBtn.querySelector('.btn-text');
const btnIcon     = analyzeBtn.querySelector('.btn-icon');
const gaugeArc    = document.getElementById('gaugeArc');
const gaugeGlow   = document.getElementById('gaugeGlow');
const gaugePercent = document.getElementById('gaugePercent');
const gaugeLabel  = document.getElementById('gaugeLabel');
const gaugeEmoji  = document.getElementById('gaugeEmoji');
const resultCard  = document.getElementById('resultCard');
const resultIcon  = document.getElementById('resultIcon');
const resultTitle = document.getElementById('resultTitle');
const resultTags  = document.getElementById('resultTags');
const resultMeta  = document.getElementById('resultMeta');
const statusDot   = document.getElementById('statusDot');
const vaultBtn    = document.getElementById('vaultBtn');
const container   = document.querySelector('.container');

// ── Helper: set arc progress ──────────────────────────
function setArc(fraction, color) {
  const filled = CIRCUMFERENCE * Math.min(fraction, 1);
  const empty  = CIRCUMFERENCE - filled;
  const dash   = `${filled.toFixed(1)} ${empty.toFixed(1)}`;

  gaugeArc.style.strokeDasharray  = dash;
  gaugeGlow.style.strokeDasharray = dash;
  gaugeArc.style.stroke  = color;
  gaugeGlow.style.stroke = color;
  gaugePercent.style.color = color;
  gaugeLabel.style.color   = color;
}

// ── Helper: reset to idle ─────────────────────────────
function resetGauge() {
  setArc(0, 'var(--blue)');
  gaugePercent.textContent = '--';
  gaugeLabel.textContent   = 'READY';
  gaugeEmoji.textContent   = '🛡️';
}

// ── Helper: show/hide result card ─────────────────────
function showCard(show) {
  if (show) {
    resultCard.classList.remove('hidden');
    requestAnimationFrame(() => resultCard.classList.add('visible'));
  } else {
    resultCard.classList.remove('visible');
    setTimeout(() => resultCard.classList.add('hidden'), 400);
  }
}

// ── Check backend connectivity on load ───────────────
async function pingBackend() {
  try {
    const res = await fetch(`${API_BASE}/`, { method: 'GET', signal: AbortSignal.timeout(2000) });
    statusDot.className = res.ok ? 'status-dot online' : 'status-dot offline';
  } catch {
    statusDot.className = 'status-dot offline';
  }
}
pingBackend();

vaultBtn.addEventListener('click', () => {
    chrome.tabs.create({ url: `${API_BASE}/dashboard` });
});

// ── Auto-Scan on Open (FR-1.1) ────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
        analyzeBtn.click(); // Trigger initial scan automatically
    }, 400);
});

// ── Main analyse click ────────────────────────────────
analyzeBtn.addEventListener('click', async () => {

  // ─ UI: scanning state ─
  analyzeBtn.disabled = true;
  btnText.textContent  = 'Scanning…';
  btnIcon.textContent  = '🔍';
  container.classList.add('scanning');
  showCard(false);

  // Spinning arc
  gaugeArc.style.strokeDasharray  = `80 422`;
  gaugeGlow.style.strokeDasharray = `80 422`;
  gaugePercent.textContent = '…';
  gaugeLabel.textContent   = 'SCANNING';
  gaugeEmoji.textContent   = '⚙️';

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    const response = await chrome.runtime.sendMessage({
      action: 'analyze_page',
      tabId:  tab.id,
      url:    tab.url
    });

    container.classList.remove('scanning');
    analyzeBtn.disabled   = false;
    btnText.textContent   = 'Scan Again';
    btnIcon.textContent   = '⚡';
    statusDot.className   = 'status-dot online';

    if (response && response.success) {
      const data   = response.data;
      const score  = data.confidence || 0;
      const hxLabel = data.label || 'SAFE';

      // ─ Severity config ─
      const config = {
        CRITICAL: {
          color:   '#ef4444',
          emoji:   '🚨',
          label:   'CRITICAL',
          title:   'Severe Abuse Detected',
          icon:    '🚫',
          cls:     'danger'
        },
        HIGH: {
          color:   '#ef4444',
          emoji:   '🚫',
          label:   'HIGH',
          title:   'Abusive Content',
          icon:    '🚫',
          cls:     'danger'
        },
        MODERATE: {
          color:   '#f97316',
          emoji:   '⚠️',
          label:   'MODERATE',
          title:   'Offensive Content',
          icon:    '⚠️',
          cls:     'warn'
        },
        MILD: {
          color:   '#eab308',
          emoji:   '💬',
          label:   'MILD',
          title:   'Offensive Tone',
          icon:    '💬',
          cls:     'warn'
        },
        SAFE: {
          color:   '#22c55e',
          emoji:   '✅',
          label:   'SAFE',
          title:   'Content is Safe',
          icon:    '✅',
          cls:     'safe'
        }
      }[hxLabel.toUpperCase()] || {
        color: '#94a3b8', emoji: '❓', label: 'UNKNOWN', title: 'Unknown', icon: '❓', cls: 'info'
      };

      // ─ Gauge ─
      setArc(score, config.color);
      gaugePercent.textContent = `${Math.round(score * 100)}%`;
      gaugeLabel.textContent   = config.label;
      gaugeEmoji.textContent   = config.emoji;

      // ─ Result card ─
      resultIcon.textContent  = config.icon;
      resultTitle.textContent = config.title;
      resultCard.className    = `result-card ${config.cls}`;

      // Tags
      let tagsHtml = '';
      if (data.components?.lexicon_lis > 0.5)
        tagsHtml += `<span class="tag danger">🤬 Bad Words</span>`;
      if (data.components?.sentiment_sas > 0.6)
        tagsHtml += `<span class="tag warn">🔥 Aggressive Tone</span>`;
      if (hxLabel.toUpperCase() === 'SAFE')
        tagsHtml += `<span class="tag safe">✔ Clean Content</span>`;
      resultTags.innerHTML = tagsHtml;

      // Meta
      const generatePdfToggle = document.getElementById('pdfToggle').checked;
      let metaHtml = `<div><strong>Hybrid Confidence:</strong> ${Math.round(score * 100)}%</div>`;
      
      if (data.report_id) {
          metaHtml += `<div style="margin-top:8px; color:var(--text-3)">Evidence Hash: <code>${data.report_id.substring(0,8)}...</code></div>`;
          if (generatePdfToggle) {
              metaHtml += `<div style="margin-top:10px;">
                <a href="${API_BASE}/download/${data.report_id}" target="_blank" class="download-btn">
                  ⬇ Download Legal PDF
                </a>
              </div>`;
          }
      }
      resultMeta.innerHTML = metaHtml;

      showCard(true);

    } else {
      throw new Error(response?.error || 'Analysis failed');
    }

  } catch (err) {
    console.error(err);
    container.classList.remove('scanning');
    analyzeBtn.disabled   = false;
    btnText.textContent   = 'Retry';
    btnIcon.textContent   = '🔄';
    statusDot.className   = 'status-dot offline';

    setArc(0, '#ef4444');
    gaugePercent.textContent = '!';
    gaugeLabel.textContent   = 'ERROR';
    gaugeEmoji.textContent   = '❌';

    resultCard.className  = 'result-card error visible';
    resultCard.classList.remove('hidden');
    resultIcon.textContent  = '🔌';
    resultTitle.textContent = 'Backend Offline';
    resultTags.innerHTML    = `<span class="tag danger">Connection Failed</span>`;
    resultMeta.innerHTML    = `Run <code>python app.py</code> then try again.`;
    showCard(true);
  }
});
