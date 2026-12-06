import { getAllPosts } from '../shared/db.js';
import { getSettings, setDateReelLimit } from '../shared/storage.js';
import { formatDateLocal, getDailyReelLimit, getReelQuotaStatus } from '../shared/quota.js';

const el = (id) => document.getElementById(id);

let currentSettings = null;
let currentPosts = [];
let runnerState = { running: false, currentStep: '' };

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

async function refreshPopup() {
  const [posts, settings] = await Promise.all([getAllPosts(), getSettings()]);
  currentPosts = posts;
  currentSettings = settings;

  const today = formatDateLocal();
  el('today-label').textContent = `Today (${today})`;

  const quota = getReelQuotaStatus(posts, today, settings);
  el('popup-quota-value').textContent = `${quota.used} / ${quota.limit} Reels`;

  const pct = quota.limit > 0 ? Math.min(100, Math.round((quota.used / quota.limit) * 100)) : 100;
  const bar = el('popup-quota-bar');
  bar.style.width = `${pct}%`;
  bar.classList.toggle('full', quota.isFull);

  const queued = posts.filter((p) => p.status === 'queued');
  el('queued-total-badge').textContent = String(queued.length);

  const list = el('upcoming-list');
  list.innerHTML = '';
  if (queued.length === 0) {
    list.innerHTML = '<div style="color:#64748b;font-size:12px;padding:8px 0;">No queued posts. Open Dashboard to schedule photos or Reels.</div>';
  } else {
    for (const post of queued.slice(0, 5)) {
      const item = document.createElement('div');
      item.className = 'up-item';
      item.innerHTML = `
        <div class="up-top">
          <span class="up-type ${post.type}">${post.type === 'reel' ? 'Reel' : 'Multi-Photo'}</span>
          <span class="up-date">${escapeHtml(post.scheduledDate)} ${escapeHtml(post.scheduledTime || '')}</span>
        </div>
        <div class="up-caption">${escapeHtml(post.caption || '(No caption)')}</div>
      `;
      list.appendChild(item);
    }
  }

  const running = Boolean(runnerState.running);
  el('popup-runner-box').classList.toggle('hidden', !running);
  el('popup-run-btn').classList.toggle('hidden', running);
  el('popup-stop-btn').classList.toggle('hidden', !running);
  if (running) {
    el('popup-runner-text').textContent = runnerState.currentStep || 'Automating Business Suite...';
  }
}

el('open-dashboard-btn').addEventListener('click', () => {
  chrome.tabs.create({ url: chrome.runtime.getURL('dashboard/dashboard.html') });
});

el('cap-minus-btn').addEventListener('click', async () => {
  const today = formatDateLocal();
  const cur = getDailyReelLimit(today, currentSettings);
  await setDateReelLimit(today, Math.max(0, cur - 1));
  await refreshPopup();
});

el('cap-plus-btn').addEventListener('click', async () => {
  const today = formatDateLocal();
  const cur = getDailyReelLimit(today, currentSettings);
  await setDateReelLimit(today, cur + 1);
  await refreshPopup();
});

el('popup-run-btn').addEventListener('click', () => {
  chrome.runtime.sendMessage({ type: 'RUN_QUEUE' });
});

el('popup-stop-btn').addEventListener('click', () => {
  chrome.runtime.sendMessage({ type: 'STOP_QUEUE' });
});

el('popup-meta-btn').addEventListener('click', () => {
  const assetId = (currentSettings?.businessSuiteAssetId || '').trim();
  const url = assetId
    ? `https://business.facebook.com/latest/home?asset_id=${encodeURIComponent(assetId)}`
    : 'https://business.facebook.com/latest/home';
  chrome.tabs.create({ url });
});

chrome.runtime.onMessage.addListener((msg) => {
  if (msg?.type === 'RUNNER_STATE_UPDATED') {
    runnerState = msg.state || runnerState;
    refreshPopup();
  }
});

async function init() {
  const res = await chrome.runtime.sendMessage({ type: 'GET_RUNNER_STATE' }).catch(() => null);
  if (res?.state) runnerState = res.state;
  await refreshPopup();
}

init();
