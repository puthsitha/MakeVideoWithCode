import {
  savePostWithMedia,
  updatePost,
  getAllPosts,
  deletePost,
  getMediaByPostId,
  clearAllData,
} from '../shared/db.js';
import {
  getSettings,
  saveSettings,
  setDateReelLimit,
  incrementScheduledReelCount,
  getLogs,
  clearLogs,
  appendLog,
} from '../shared/storage.js';
import {
  formatDateLocal,
  addDays,
  getDailyReelLimit,
  getReelQuotaStatus,
  findNextAvailableReelSlot,
  planBulkReelDistribution,
} from '../shared/quota.js';
import { parseMetadataMarkdown } from '../shared/metadata-parser.js';

const state = {
  mode: 'photo', // 'photo' | 'reel' | 'bulk-reel'
  editingPostId: null,
  selectedFiles: [], // Array<{ name, mimeType, size, blob, previewUrl }>
  reelThumbnail: null, // { id?, name, mimeType, size, blob, previewUrl } | null
  reelSubtitle: null, // { id?, name, mimeType, size, blob } | null
  bulkPlan: [], // Array<{ date, time }>
  posts: [],
  settings: null,
  logs: [],
  runner: { running: false, currentStep: '' },
};

const el = (id) => document.getElementById(id);

function showFeedback(targetId, msg, isError = false) {
  const box = el(targetId);
  box.textContent = msg;
  box.className = `feedback ${isError ? 'error' : 'success'}`;
  box.classList.remove('hidden');
  setTimeout(() => box.classList.add('hidden'), 5000);
}

function revokePreviews() {
  for (const item of state.selectedFiles) {
    if (item.previewUrl) {
      URL.revokeObjectURL(item.previewUrl);
    }
  }
}

function clearSelectedFiles() {
  revokePreviews();
  state.selectedFiles = [];
  state.bulkPlan = [];
  el('media-file-input').value = '';
}

function clearReelExtras() {
  if (state.reelThumbnail?.previewUrl) {
    URL.revokeObjectURL(state.reelThumbnail.previewUrl);
  }
  state.reelThumbnail = null;
  state.reelSubtitle = null;
  el('reel-thumbnail-input').value = '';
  el('reel-subtitle-input').value = '';
  renderReelExtras();
}

function renderReelExtras() {
  const thumbWrap = el('thumbnail-preview-wrap');
  const clearThumbBtn = el('clear-thumbnail-btn');
  if (state.reelThumbnail) {
    el('thumbnail-preview-img').src = state.reelThumbnail.previewUrl;
    el('thumbnail-preview-name').textContent = state.reelThumbnail.name;
    thumbWrap.classList.remove('hidden');
    clearThumbBtn.classList.remove('hidden');
  } else {
    el('thumbnail-preview-img').removeAttribute('src');
    thumbWrap.classList.add('hidden');
    clearThumbBtn.classList.add('hidden');
  }

  const subWrap = el('subtitle-preview-wrap');
  const clearSubBtn = el('clear-subtitle-btn');
  if (state.reelSubtitle) {
    el('subtitle-preview-name').textContent = `${state.reelSubtitle.name} (${formatBytes(state.reelSubtitle.size)})`;
    subWrap.classList.remove('hidden');
    clearSubBtn.classList.remove('hidden');
  } else {
    subWrap.classList.add('hidden');
    clearSubBtn.classList.add('hidden');
  }
}

function resetMetadataBanner() {
  const bar = el('metadata-dropzone');
  bar.classList.remove('loaded');
  el('metadata-status-text').textContent = 'Drop or upload a .md file to auto-detect Topic, Description & Tags';
  el('metadata-md-input').value = '';
}

function formatBytes(bytes) {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ---------------- Data Loading & Rendering ----------------
async function refreshAll() {
  const [posts, settings, logs] = await Promise.all([
    getAllPosts(),
    getSettings(),
    getLogs(),
  ]);
  state.posts = posts;
  state.settings = settings;
  state.logs = logs;

  chrome.runtime.sendMessage({ type: 'REFRESH_BADGE' }).catch(() => {});
  renderHeader();
  renderCreateOverview();
  renderQueue();
  renderReelManager();
  renderSettingsAndLogs();
}

function renderHeader() {
  const today = formatDateLocal();
  const todayQuota = getReelQuotaStatus(state.posts, today, state.settings);
  el('header-quota-text').textContent = `${todayQuota.used} / ${todayQuota.limit}`;
  const tzBadge = el('tz-badge');
  if (tzBadge) tzBadge.textContent = state.settings?.timezone || 'Asia/Phnom_Penh';

  const queuedCount = state.posts.filter((p) => p.status === 'queued').length;
  el('queue-count-badge').textContent = String(queuedCount);

  const running = Boolean(state.runner.running);
  el('run-queue-btn').classList.toggle('hidden', running);
  el('stop-queue-btn').classList.toggle('hidden', !running);
  el('runner-banner').classList.toggle('hidden', !running);
  if (running) {
    el('runner-banner-text').textContent = state.runner.currentStep || 'Running Business Suite automation...';
  }
}

function setMode(mode) {
  state.mode = mode;
  document.querySelectorAll('.mode-btn').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.mode === mode);
  });

  const fileInput = el('media-file-input');
  const title = el('dropzone-title');
  const sub = el('dropzone-sub');
  const dateLabel = el('date-label');
  const timeGroup = el('time-group');
  const saveBtn = el('save-post-btn');
  const reelExtras = el('reel-extras-section');

  if (mode === 'photo') {
    fileInput.accept = 'image/*';
    fileInput.multiple = true;
    title.textContent = 'Drop photos here or click to browse';
    sub.textContent = 'Select one or multiple images (JPG, PNG, WebP) for a multi-photo Page post';
    dateLabel.textContent = 'Scheduled Date';
    timeGroup.classList.remove('hidden');
    reelExtras.classList.add('hidden');
    saveBtn.textContent = state.editingPostId ? 'Update Scheduled Post' : 'Add to Schedule Queue';
    el('side-panel-title').textContent = 'Selected Date Overview';
    el('single-date-overview').classList.remove('hidden');
    el('bulk-reel-preview').classList.add('hidden');
  } else if (mode === 'reel') {
    fileInput.accept = 'video/*';
    fileInput.multiple = false;
    title.textContent = 'Drop a Reel video here or click to browse';
    sub.textContent = 'Select one MP4/MOV vertical video for a Facebook Page Reel';
    dateLabel.textContent = 'Scheduled Date';
    timeGroup.classList.remove('hidden');
    reelExtras.classList.remove('hidden');
    saveBtn.textContent = state.editingPostId ? 'Update Scheduled Reel' : 'Add Reel to Queue';
    el('side-panel-title').textContent = 'Selected Date Overview';
    el('single-date-overview').classList.remove('hidden');
    el('bulk-reel-preview').classList.add('hidden');
  } else {
    fileInput.accept = 'video/*';
    fileInput.multiple = true;
    title.textContent = 'Drop multiple Reel videos here or click to browse';
    sub.textContent = 'Each video will be auto-scheduled across dates respecting your daily Reel cap';
    dateLabel.textContent = 'Start Date';
    timeGroup.classList.add('hidden');
    reelExtras.classList.remove('hidden');
    saveBtn.textContent = 'Schedule All Reels to Queue';
    el('side-panel-title').textContent = 'Auto-Distribution Plan';
    el('single-date-overview').classList.add('hidden');
    el('bulk-reel-preview').classList.remove('hidden');
  }

  if (!state.editingPostId && (mode === 'reel' || mode === 'bulk-reel') && state.settings) {
    if (!el('reel-playlist-name').value) {
      el('reel-playlist-name').value = state.settings.defaultPlaylistName || '';
    }
    el('reel-share-story').checked = Boolean(state.settings.defaultShareToStory);
  }

  recomputeBulkPlan();
  renderCreateOverview();
}

function handleFilesAdded(fileList) {
  const incoming = Array.from(fileList || []);
  if (!incoming.length) return;

  const isVideoMode = state.mode === 'reel' || state.mode === 'bulk-reel';
  const filtered = incoming.filter((f) =>
    isVideoMode ? f.type.startsWith('video/') : f.type.startsWith('image/')
  );

  if (!filtered.length) {
    showFeedback(
      'form-feedback',
      isVideoMode ? 'Please select video files (.mp4, .mov) for Reels.' : 'Please select image files for Multi-Photo posts.',
      true
    );
    return;
  }

  if (state.mode === 'reel') {
    clearSelectedFiles();
    const file = filtered[0];
    state.selectedFiles.push({
      name: file.name,
      mimeType: file.type,
      size: file.size,
      blob: file,
      previewUrl: URL.createObjectURL(file),
    });
  } else {
    for (const file of filtered) {
      state.selectedFiles.push({
        name: file.name,
        mimeType: file.type,
        size: file.size,
        blob: file,
        previewUrl: URL.createObjectURL(file),
      });
    }
  }

  if (!state.editingPostId && (mode === 'reel' || mode === 'bulk-reel') && state.settings) {
    if (!el('reel-playlist-name').value) {
      el('reel-playlist-name').value = state.settings.defaultPlaylistName || '';
    }
    el('reel-share-story').checked = Boolean(state.settings.defaultShareToStory);
  }

  recomputeBulkPlan();
  renderMediaPreviews();
  renderCreateOverview();
}

function renderMediaPreviews() {
  const container = el('media-preview-list');
  container.innerHTML = '';

  state.selectedFiles.forEach((item, index) => {
    const card = document.createElement('div');
    card.className = 'media-item';

    if (item.mimeType.startsWith('video/')) {
      const vid = document.createElement('video');
      vid.src = item.previewUrl;
      vid.muted = true;
      vid.preload = 'metadata';
      card.appendChild(vid);
    } else {
      const img = document.createElement('img');
      img.src = item.previewUrl;
      img.alt = item.name;
      card.appendChild(img);
    }

    const meta = document.createElement('div');
    meta.className = 'media-item-meta';
    meta.title = `${item.name} (${formatBytes(item.size)})`;
    meta.textContent = `${item.name}`;
    card.appendChild(meta);

    const removeBtn = document.createElement('button');
    removeBtn.type = 'button';
    removeBtn.className = 'media-remove-btn';
    removeBtn.textContent = '×';
    removeBtn.title = 'Remove';
    removeBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (item.previewUrl) URL.revokeObjectURL(item.previewUrl);
      state.selectedFiles.splice(index, 1);
      if (!state.editingPostId && (mode === 'reel' || mode === 'bulk-reel') && state.settings) {
    if (!el('reel-playlist-name').value) {
      el('reel-playlist-name').value = state.settings.defaultPlaylistName || '';
    }
    el('reel-share-story').checked = Boolean(state.settings.defaultShareToStory);
  }

  recomputeBulkPlan();
      renderMediaPreviews();
      renderCreateOverview();
    });
    card.appendChild(removeBtn);

    container.appendChild(card);
  });
}

function recomputeBulkPlan() {
  if (state.mode !== 'bulk-reel') {
    state.bulkPlan = [];
    return;
  }
  const startDate = el('scheduled-date').value || formatDateLocal();
  state.bulkPlan = planBulkReelDistribution(
    state.selectedFiles.length,
    startDate,
    state.posts,
    state.settings
  );
}

function renderCreateOverview() {
  const selectedDate = el('scheduled-date').value || formatDateLocal();
  const quota = getReelQuotaStatus(state.posts, selectedDate, state.settings, state.editingPostId);

  // Quota alert box (shown for reel modes)
  const quotaBox = el('quota-alert-box');
  const jumpBtn = el('jump-next-slot-btn');
  if (state.mode === 'reel') {
    quotaBox.classList.remove('hidden');
    quotaBox.classList.toggle('full', quota.isFull);
    el('quota-box-title').textContent = quota.isFull
      ? `Daily Reel Limit Reached for ${selectedDate}`
      : `Daily Reel Quota for ${selectedDate}: ${quota.used} / ${quota.limit}`;
    el('quota-box-desc').textContent = quota.isFull
      ? `This date already has ${quota.used} of ${quota.limit} Reels scheduled. Pick another date or raise the cap.`
      : `${quota.remaining} Reel slot${quota.remaining === 1 ? '' : 's'} remaining on this date.`;
    jumpBtn.classList.toggle('hidden', !quota.isFull);
  } else {
    quotaBox.classList.add('hidden');
  }

  // Right-hand panel
  if (state.mode === 'bulk-reel') {
    const list = el('bulk-plan-list');
    list.innerHTML = '';
    if (state.selectedFiles.length === 0) {
      list.innerHTML = '<div class="muted">Upload 2 or more Reel videos to preview their daily auto-distribution.</div>';
      return;
    }

    state.selectedFiles.forEach((file, idx) => {
      const slot = state.bulkPlan[idx] || { date: selectedDate, time: '09:00' };
      const row = document.createElement('div');
      row.className = 'bulk-row';
      row.innerHTML = `
        <div style="min-width:0;flex:1;">
          <div style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${idx + 1}. ${escapeHtml(file.name)}</div>
          <div class="muted">${formatBytes(file.size)}</div>
        </div>
        <div class="bulk-row-inputs">
          <input type="date" class="bulk-date-input" data-idx="${idx}" value="${slot.date}" />
          <input type="time" class="bulk-time-input" data-idx="${idx}" value="${slot.time}" />
        </div>
      `;
      list.appendChild(row);
    });

    list.querySelectorAll('.bulk-date-input').forEach((inp) => {
      inp.addEventListener('change', (e) => {
        const idx = Number(e.target.dataset.idx);
        if (state.bulkPlan[idx]) state.bulkPlan[idx].date = e.target.value;
      });
    });
    list.querySelectorAll('.bulk-time-input').forEach((inp) => {
      inp.addEventListener('change', (e) => {
        const idx = Number(e.target.dataset.idx);
        if (state.bulkPlan[idx]) state.bulkPlan[idx].time = e.target.value;
      });
    });
    return;
  }

  // Single Date Overview
  const dayPosts = state.posts.filter((p) => p.scheduledDate === selectedDate);
  const photoCount = dayPosts.filter((p) => p.type === 'photo' && p.status !== 'failed').length;
  el('overview-date').textContent = selectedDate;
  el('overview-reels').textContent = `${quota.used} / ${quota.limit}`;
  el('overview-photos').textContent = String(photoCount);

  const container = el('overview-day-posts');
  container.innerHTML = '';
  if (dayPosts.length === 0) {
    container.innerHTML = '<div class="muted">No posts scheduled on this date yet.</div>';
    return;
  }

  for (const post of dayPosts) {
    const item = document.createElement('div');
    item.className = 'mini-item';
    item.innerHTML = `
      <div style="min-width:0;">
        <span class="badge badge-${post.type}">${post.type}</span>
        <strong style="margin-left:6px;">${post.scheduledTime}</strong>
        <div class="muted" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:260px;">
          ${escapeHtml(post.caption || '(No caption)')}
        </div>
      </div>
      <span class="badge badge-${post.status}">${post.status}</span>
    `;
    container.appendChild(item);
  }
}

function buildReelExtraFiles() {
  const extras = [];
  if (state.reelThumbnail) {
    extras.push({
      name: state.reelThumbnail.name,
      mimeType: state.reelThumbnail.mimeType,
      size: state.reelThumbnail.size,
      blob: state.reelThumbnail.blob,
      role: 'thumbnail',
      order: 100,
    });
  }
  if (state.reelSubtitle) {
    extras.push({
      name: state.reelSubtitle.name,
      mimeType: state.reelSubtitle.mimeType || 'text/plain',
      size: state.reelSubtitle.size,
      blob: state.reelSubtitle.blob,
      role: 'subtitle',
      order: 101,
    });
  }
  return extras;
}

async function handleSavePost() {
  const scheduledDate = el('scheduled-date').value;
  const scheduledTime = el('scheduled-time').value || '09:00';
  const topic = el('post-topic').value.trim();
  const caption = el('post-caption').value.trim();
  const hashtags = el('post-hashtags').value.trim();
  const playlistName = el('reel-playlist-name').value.trim();
  const shareToStory = el('reel-share-story').checked;

  if (!scheduledDate) {
    showFeedback('form-feedback', 'Please choose a scheduled date.', true);
    return;
  }

  // Bulk Reels mode
  if (state.mode === 'bulk-reel') {
    if (state.selectedFiles.length === 0) {
      showFeedback('form-feedback', 'Please attach at least one Reel video.', true);
      return;
    }

    // Verify per-date quotas against existing + planned
    const simPosts = [...state.posts];
    for (let i = 0; i < state.selectedFiles.length; i += 1) {
      const slot = state.bulkPlan[i];
      if (!slot?.date) {
        showFeedback('form-feedback', `Could not find an available date slot for Reel #${i + 1}.`, true);
        return;
      }
      const q = getReelQuotaStatus(simPosts, slot.date, state.settings);
      if (q.isFull) {
        showFeedback('form-feedback', `Date ${slot.date} exceeds its daily Reel cap (${q.limit}). Adjust the slot or increase the cap.`, true);
        return;
      }
      simPosts.push({
        id: `__check_${i}`,
        type: 'reel',
        scheduledDate: slot.date,
        status: 'queued',
      });
    }

    const extras = buildReelExtraFiles();
    for (let i = 0; i < state.selectedFiles.length; i += 1) {
      const file = state.selectedFiles[i];
      const slot = state.bulkPlan[i];
      const post = {
        id: crypto.randomUUID(),
        type: 'reel',
        topic,
        caption,
        hashtags,
        playlistName,
        shareToStory,
        scheduledDate: slot.date,
        scheduledTime: slot.time || '09:00',
        status: 'queued',
      };
      await savePostWithMedia(post, [{ ...file, role: 'primary', order: 0 }, ...extras]);
    }

    await appendLog('info', `Queued ${state.selectedFiles.length} Reels starting ${scheduledDate}.`);
    clearSelectedFiles();
    clearReelExtras();
    resetMetadataBanner();
    el('post-topic').value = '';
    el('post-caption').value = '';
    el('post-hashtags').value = '';
    renderMediaPreviews();
    await refreshAll();
    showFeedback('form-feedback', 'All Reels added to the schedule queue!');
    return;
  }

  // Single Reel or Multi-Photo mode
  if (!state.editingPostId && state.selectedFiles.length === 0) {
    showFeedback('form-feedback', 'Please attach at least one media file.', true);
    return;
  }

  if (state.mode === 'reel') {
    const quota = getReelQuotaStatus(state.posts, scheduledDate, state.settings, state.editingPostId);
    if (quota.isFull) {
      showFeedback(
        'form-feedback',
        `Daily Reel limit (${quota.limit}) reached for ${scheduledDate}. Click "Jump to Next Available Date" or increase the cap.`,
        true
      );
      return;
    }
  }

  const extras = state.mode === 'reel' ? buildReelExtraFiles() : [];

  if (state.editingPostId) {
    const existing = state.posts.find((p) => p.id === state.editingPostId);
    const updated = {
      ...existing,
      type: state.mode,
      topic,
      caption,
      hashtags,
      playlistName: state.mode === 'reel' ? playlistName : '',
      shareToStory: state.mode === 'reel' ? shareToStory : false,
      scheduledDate,
      scheduledTime,
      thumbnailMediaId: null,
      thumbnailSummary: null,
      subtitleMediaId: null,
      subtitleSummary: null,
      status: existing?.status === 'failed' ? 'queued' : (existing?.status || 'queued'),
      error: null,
    };
    const primaryFiles = state.selectedFiles
      .filter((f) => f.blob)
      .map((f, idx) => ({ ...f, role: 'primary', order: idx }));
    const replacement = primaryFiles.length > 0 ? [...primaryFiles, ...extras] : null;
    await updatePost(updated, replacement);
    await appendLog('info', `Updated ${state.mode} scheduled for ${scheduledDate} ${scheduledTime}.`);
    cancelEditMode();
    await refreshAll();
    showFeedback('form-feedback', 'Scheduled post updated.');
    return;
  }

  const post = {
    id: crypto.randomUUID(),
    type: state.mode,
    topic,
    caption,
    hashtags,
    playlistName: state.mode === 'reel' ? playlistName : '',
    shareToStory: state.mode === 'reel' ? shareToStory : false,
    scheduledDate,
    scheduledTime,
    status: 'queued',
  };
  const allFiles = [
    ...state.selectedFiles.map((f, idx) => ({ ...f, role: 'primary', order: idx })),
    ...extras,
  ];
  await savePostWithMedia(post, allFiles);
  await appendLog('info', `Queued ${state.mode} post for ${scheduledDate} ${scheduledTime}.`);

  clearSelectedFiles();
  clearReelExtras();
  resetMetadataBanner();
  el('post-topic').value = '';
  el('post-caption').value = '';
  el('post-hashtags').value = '';
  renderMediaPreviews();
  await refreshAll();
  showFeedback('form-feedback', 'Post added to schedule queue!');
}

function cancelEditMode() {
  state.editingPostId = null;
  el('form-heading').textContent = 'New Scheduled Post';
  el('cancel-edit-btn').classList.add('hidden');
  clearSelectedFiles();
  clearReelExtras();
  resetMetadataBanner();
  el('post-topic').value = '';
  el('post-caption').value = '';
  el('post-hashtags').value = '';
  renderMediaPreviews();
  setMode('photo');
}

async function startEditPost(post) {
  state.editingPostId = post.id;
  el('form-heading').textContent = `Editing Scheduled ${post.type === 'reel' ? 'Reel' : 'Post'}`;
  el('cancel-edit-btn').classList.remove('hidden');

  setMode(post.type);
  el('scheduled-date').value = post.scheduledDate;
  el('scheduled-time').value = post.scheduledTime || '09:00';
  el('post-topic').value = post.topic || '';
  el('post-caption').value = post.caption || '';
  el('post-hashtags').value = post.hashtags || '';
  el('reel-playlist-name').value = post.playlistName || '';
  el('reel-share-story').checked = Boolean(post.shareToStory);

  clearSelectedFiles();
  clearReelExtras();
  resetMetadataBanner();
  const mediaItems = await getMediaByPostId(post.id);
  for (const m of mediaItems) {
    if (m.role === 'thumbnail') {
      state.reelThumbnail = {
        id: m.id,
        name: m.name,
        mimeType: m.mimeType,
        size: m.size,
        blob: m.blob,
        previewUrl: URL.createObjectURL(m.blob),
      };
    } else if (m.role === 'subtitle') {
      state.reelSubtitle = {
        id: m.id,
        name: m.name,
        mimeType: m.mimeType,
        size: m.size,
        blob: m.blob,
      };
    } else {
      state.selectedFiles.push({
        id: m.id,
        name: m.name,
        mimeType: m.mimeType,
        size: m.size,
        blob: m.blob,
        previewUrl: URL.createObjectURL(m.blob),
      });
    }
  }
  renderReelExtras();
  renderMediaPreviews();
  renderCreateOverview();
  switchTab('create');
}

// ---------------- Queue Tab ----------------
async function renderQueue() {
  const statusFilter = el('filter-status').value;
  const typeFilter = el('filter-type').value;
  const dateFilter = el('filter-date').value;

  const filtered = state.posts.filter((p) => {
    if (statusFilter !== 'all' && p.status !== statusFilter) return false;
    if (typeFilter !== 'all' && p.type !== typeFilter) return false;
    if (dateFilter && p.scheduledDate !== dateFilter) return false;
    return true;
  });

  const container = el('queue-list');
  container.innerHTML = '';

  if (filtered.length === 0) {
    container.innerHTML = '<div class="muted">No scheduled posts match your filters.</div>';
    return;
  }

  // Group by scheduledDate
  const groups = new Map();
  for (const post of filtered) {
    const key = post.scheduledDate || 'Unscheduled';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(post);
  }

  for (const [dateStr, items] of groups.entries()) {
    const quota = getReelQuotaStatus(state.posts, dateStr, state.settings);
    const groupEl = document.createElement('div');
    groupEl.className = 'date-group';

    groupEl.innerHTML = `
      <div class="date-group-header">
        <div>
          <strong>${escapeHtml(dateStr)}</strong>
          <span class="muted" style="margin-left:8px;">${items.length} post${items.length > 1 ? 's' : ''}</span>
        </div>
        <div class="date-group-controls">
          <span class="muted">Reels: <strong>${quota.used} / ${quota.limit}</strong></span>
          <button type="button" class="btn btn-ghost btn-sm date-cap-minus" data-date="${dateStr}">-1 Cap</button>
          <button type="button" class="btn btn-ghost btn-sm date-cap-plus" data-date="${dateStr}">+1 Cap</button>
        </div>
      </div>
      <div class="queue-items"></div>
    `;

    const itemsWrap = groupEl.querySelector('.queue-items');
    for (const post of items) {
      const card = document.createElement('div');
      card.className = 'queue-card';
      const firstMedia = post.mediaSummary?.[0];
      const mediaCount = post.mediaSummary?.length || 0;

      card.innerHTML = `
        <div class="queue-card-left">
          <div class="queue-thumb">${post.type === 'reel' ? 'REEL' : `${mediaCount} PIC${mediaCount > 1 ? 'S' : ''}`}</div>
          <div style="min-width:0;">
            <div>
              <span class="badge badge-${post.type}">${post.type === 'reel' ? 'Reel' : 'Multi-Photo'}</span>
              <span class="badge badge-${post.status}">${post.status}</span>
              ${post.thumbnailSummary ? '<span class="badge badge-extra">Thumb</span>' : ''}
              ${post.subtitleSummary ? '<span class="badge badge-extra">Sub</span>' : ''}
              ${post.playlistName ? `<span class="badge badge-extra">Playlist: ${escapeHtml(post.playlistName)}</span>` : ''}
              ${post.shareToStory ? '<span class="badge badge-extra">Story</span>' : ''}
              <strong style="margin-left:6px;">${escapeHtml(post.scheduledTime || '09:00')}</strong>
              <span class="muted" style="margin-left:6px;">${escapeHtml(firstMedia?.name || '')}${mediaCount > 1 ? ` +${mediaCount - 1} more` : ''}</span>
            </div>
            ${post.topic ? `<div style="font-weight:600;margin-top:3px;max-width:520px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${escapeHtml(post.topic)}</div>` : ''}
            <div class="muted" style="margin-top:4px;max-width:520px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
              ${escapeHtml(post.caption || '(No caption)')}
            </div>
            ${post.error ? `<div style="color:#dc2626;font-size:12px;margin-top:3px;">${escapeHtml(post.error)}</div>` : ''}
          </div>
        </div>
        <div class="queue-actions">
          <button type="button" class="btn btn-primary btn-sm run-one-btn" data-id="${post.id}">Run Now</button>
          <button type="button" class="btn btn-secondary btn-sm edit-one-btn" data-id="${post.id}">Edit</button>
          <button type="button" class="btn btn-ghost btn-sm delete-one-btn" data-id="${post.id}">Delete</button>
        </div>
      `;

      // Load thumbnail preview asynchronously for photo posts or Reels with a custom thumbnail
      const thumbRecord = post.type === 'reel' ? post.thumbnailSummary : firstMedia;
      if (thumbRecord) {
        getMediaByPostId(post.id).then((blobs) => {
          const targetBlob = post.type === 'reel'
            ? blobs.find((b) => b.role === 'thumbnail')
            : blobs.find((b) => !b.role || b.role === 'primary');
          if (!targetBlob?.blob) return;
          const url = URL.createObjectURL(targetBlob.blob);
          const thumbEl = card.querySelector('.queue-thumb');
          if (thumbEl) {
            const img = document.createElement('img');
            img.src = url;
            img.className = 'queue-thumb';
            img.onload = () => URL.revokeObjectURL(url);
            thumbEl.replaceWith(img);
          }
        }).catch(() => {});
      }

      itemsWrap.appendChild(card);
    }

    container.appendChild(groupEl);
  }

  container.querySelectorAll('.date-cap-minus').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const d = btn.dataset.date;
      const cur = getDailyReelLimit(d, state.settings);
      await setDateReelLimit(d, Math.max(0, cur - 1));
      await refreshAll();
    });
  });

  container.querySelectorAll('.date-cap-plus').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const d = btn.dataset.date;
      const cur = getDailyReelLimit(d, state.settings);
      await setDateReelLimit(d, cur + 1);
      await refreshAll();
    });
  });

  container.querySelectorAll('.run-one-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      chrome.runtime.sendMessage({ type: 'RUN_SINGLE_POST', postId: btn.dataset.id });
    });
  });

  container.querySelectorAll('.edit-one-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const post = state.posts.find((p) => p.id === btn.dataset.id);
      if (post) startEditPost(post);
    });
  });

  container.querySelectorAll('.delete-one-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      await deletePost(btn.dataset.id);
      await refreshAll();
    });
  });
}

// ---------------- Daily Reel Manager Tab ----------------
function renderReelManager() {
  const s = state.settings;
  el('global-reel-limit').value = s.dailyReelLimit;

  // Default Time Slots
  const slotsWrap = el('time-slots-list');
  slotsWrap.innerHTML = '';
  s.defaultReelTimeSlots.forEach((slot, idx) => {
    const chip = document.createElement('span');
    chip.className = 'chip';
    chip.innerHTML = `${escapeHtml(slot)} <button type="button" data-idx="${idx}" style="border:none;background:none;cursor:pointer;font-weight:700;">×</button>`;
    chip.querySelector('button').addEventListener('click', async () => {
      const next = s.defaultReelTimeSlots.filter((_, i) => i !== idx);
      await saveSettings({ defaultReelTimeSlots: next.length ? next : ['09:00'] });
      await refreshAll();
    });
    slotsWrap.appendChild(chip);
  });

  // Per-Date Overrides
  const overridesWrap = el('overrides-list');
  overridesWrap.innerHTML = '';
  const entries = Object.entries(s.dateReelLimits || {}).sort(([a], [b]) => a.localeCompare(b));
  if (entries.length === 0) {
    overridesWrap.innerHTML = '<div class="muted">No date-specific overrides set. All dates use the default cap.</div>';
  } else {
    for (const [dateStr, limit] of entries) {
      const row = document.createElement('div');
      row.className = 'mini-item';
      row.innerHTML = `
        <div><strong>${escapeHtml(dateStr)}</strong> — Max <strong>${limit}</strong> Reel${limit === 1 ? '' : 's'}</div>
        <button type="button" class="btn btn-ghost btn-sm">Remove</button>
      `;
      row.querySelector('button').addEventListener('click', async () => {
        await setDateReelLimit(dateStr, null);
        await refreshAll();
      });
      overridesWrap.appendChild(row);
    }
  }

  // 14-day Forecast
  const forecastWrap = el('forecast-list');
  forecastWrap.innerHTML = '';
  const today = formatDateLocal();
  for (let i = 0; i < 14; i += 1) {
    const d = addDays(today, i);
    const q = getReelQuotaStatus(state.posts, d, s);
    const pct = q.limit > 0 ? Math.min(100, Math.round((q.used / q.limit) * 100)) : 100;
    const isCustom = Object.prototype.hasOwnProperty.call(s.dateReelLimits || {}, d);

    const row = document.createElement('div');
    row.className = 'forecast-row';
    row.innerHTML = `
      <div class="forecast-top">
        <div>
          <strong>${d}</strong> ${i === 0 ? '<span class="badge badge-running">Today</span>' : ''}
          ${isCustom ? '<span class="badge badge-reel">Custom Cap</span>' : ''}
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
          <span><strong>${q.used}</strong> / ${q.limit} Reels</span>
          <button type="button" class="btn btn-ghost btn-sm forecast-pick-btn" data-date="${d}">Schedule Here</button>
        </div>
      </div>
      <div class="progress-track">
        <div class="progress-fill ${q.isFull ? 'full' : ''}" style="width:${pct}%"></div>
      </div>
    `;
    row.querySelector('.forecast-pick-btn').addEventListener('click', () => {
      el('scheduled-date').value = d;
      setMode('reel');
      switchTab('create');
    });
    forecastWrap.appendChild(row);
  }
}

// ---------------- Settings & Logs Tab ----------------
function renderSettingsAndLogs() {
  const s = state.settings;
  el('setting-asset-id').value = s.businessSuiteAssetId || '';
  el('setting-timezone').value = s.timezone || 'Asia/Phnom_Penh';
  el('setting-default-playlist').value = s.defaultPlaylistName || '';
  el('setting-default-share-story').checked = Boolean(s.defaultShareToStory);
  el('setting-pause-review').checked = Boolean(s.pauseBeforeSubmit);
  el('setting-delay').value = s.delayBetweenPostsSec ?? 15;
  el('setting-timeout').value = s.uploadTimeoutSec ?? 180;
  el('setting-selectors').value = Object.keys(s.selectorOverrides || {}).length
    ? JSON.stringify(s.selectorOverrides, null, 2)
    : '';

  const logsWrap = el('logs-list');
  logsWrap.innerHTML = '';
  if (state.logs.length === 0) {
    logsWrap.innerHTML = '<div class="muted">No activity logs yet.</div>';
    return;
  }

  for (const log of state.logs) {
    const item = document.createElement('div');
    item.className = `log-item ${log.level || 'info'}`;
    const timeStr = new Date(log.ts).toLocaleString();
    item.innerHTML = `
      <div class="log-time">${escapeHtml(timeStr)} • ${(log.level || 'info').toUpperCase()}</div>
      <div>${escapeHtml(log.message)}</div>
    `;
    logsWrap.appendChild(item);
  }
}

function switchTab(tabName) {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.tab === tabName);
  });
  document.querySelectorAll('.tab-panel').forEach((panel) => {
    panel.classList.toggle('active', panel.id === `tab-${tabName}`);
  });
}

// ---------------- Event Bindings ----------------
function bindEvents() {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll('.mode-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (state.editingPostId) cancelEditMode();
      setMode(btn.dataset.mode);
    });
  });

  const dropzone = el('dropzone');
  const fileInput = el('media-file-input');
  dropzone.addEventListener('click', () => fileInput.click());
  fileInput.addEventListener('change', (e) => handleFilesAdded(e.target.files));
  dropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropzone.classList.add('dragover');
  });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
  dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('dragover');
    handleFilesAdded(e.dataTransfer.files);
  });

  // Reel Thumbnail & Subtitle
  el('pick-thumbnail-btn').addEventListener('click', () => el('reel-thumbnail-input').click());
  el('reel-thumbnail-input').addEventListener('change', (e) => {
    const file = e.target.files?.[0];
    if (!file || !file.type.startsWith('image/')) return;
    if (state.reelThumbnail?.previewUrl) URL.revokeObjectURL(state.reelThumbnail.previewUrl);
    state.reelThumbnail = {
      name: file.name,
      mimeType: file.type,
      size: file.size,
      blob: file,
      previewUrl: URL.createObjectURL(file),
    };
    renderReelExtras();
  });
  el('clear-thumbnail-btn').addEventListener('click', () => {
    if (state.reelThumbnail?.previewUrl) URL.revokeObjectURL(state.reelThumbnail.previewUrl);
    state.reelThumbnail = null;
    el('reel-thumbnail-input').value = '';
    renderReelExtras();
  });

  el('pick-subtitle-btn').addEventListener('click', () => el('reel-subtitle-input').click());
  el('reel-subtitle-input').addEventListener('change', (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    state.reelSubtitle = {
      name: file.name,
      mimeType: file.type || 'text/plain',
      size: file.size,
      blob: file,
    };
    renderReelExtras();
  });
  el('clear-subtitle-btn').addEventListener('click', () => {
    state.reelSubtitle = null;
    el('reel-subtitle-input').value = '';
    renderReelExtras();
  });

  // Metadata .md Importer
  async function handleMetadataFile(file) {
    if (!file) return;
    const text = await file.text();
    const parsed = parseMetadataMarkdown(text);
    if (parsed.topic) el('post-topic').value = parsed.topic;
    if (parsed.description) el('post-caption').value = parsed.description;
    if (parsed.hashtags) el('post-hashtags').value = parsed.hashtags;

    const bar = el('metadata-dropzone');
    const statusText = el('metadata-status-text');
    if (parsed.detectedFields.length > 0) {
      bar.classList.add('loaded');
      const labelMap = { topic: 'Topic', description: 'Description', tags: 'Tags' };
      const labels = parsed.detectedFields.map((f) => labelMap[f] || f).join(', ');
      statusText.textContent = `Loaded ${file.name} • Detected: ${labels}`;
      showFeedback('form-feedback', `Imported ${labels} from ${file.name}.`);
    } else {
      bar.classList.remove('loaded');
      statusText.textContent = `Read ${file.name}, but no Topic, Description, or Tags sections were detected.`;
      showFeedback('form-feedback', `No metadata fields detected in ${file.name}.`, true);
    }
  }

  const mdDropzone = el('metadata-dropzone');
  const mdInput = el('metadata-md-input');
  el('import-metadata-btn').addEventListener('click', () => mdInput.click());
  mdInput.addEventListener('change', (e) => handleMetadataFile(e.target.files?.[0]));
  mdDropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
    mdDropzone.classList.add('dragover');
  });
  mdDropzone.addEventListener('dragleave', () => mdDropzone.classList.remove('dragover'));
  mdDropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    mdDropzone.classList.remove('dragover');
    handleMetadataFile(e.dataTransfer.files?.[0]);
  });

  el('scheduled-date').addEventListener('change', () => {
    if (!state.editingPostId && (mode === 'reel' || mode === 'bulk-reel') && state.settings) {
    if (!el('reel-playlist-name').value) {
      el('reel-playlist-name').value = state.settings.defaultPlaylistName || '';
    }
    el('reel-share-story').checked = Boolean(state.settings.defaultShareToStory);
  }

  recomputeBulkPlan();
    renderCreateOverview();
  });

  el('jump-next-slot-btn').addEventListener('click', () => {
    const curDate = el('scheduled-date').value || formatDateLocal();
    const slot = findNextAvailableReelSlot(state.posts, curDate, state.settings);
    if (slot) {
      el('scheduled-date').value = slot.date;
      el('scheduled-time').value = slot.time;
      renderCreateOverview();
    }
  });

  el('save-post-btn').addEventListener('click', handleSavePost);
  el('cancel-edit-btn').addEventListener('click', cancelEditMode);

  el('filter-status').addEventListener('change', renderQueue);
  el('filter-type').addEventListener('change', renderQueue);
  el('filter-date').addEventListener('change', renderQueue);
  el('clear-filters-btn').addEventListener('click', () => {
    el('filter-status').value = 'all';
    el('filter-type').value = 'all';
    el('filter-date').value = '';
    renderQueue();
  });

  el('clear-scheduled-btn').addEventListener('click', async () => {
    const scheduledPosts = state.posts.filter((p) => p.status === 'scheduled');
    if (scheduledPosts.length === 0) return;
    for (const post of scheduledPosts) {
      if (post.type === 'reel') {
        await incrementScheduledReelCount(post.scheduledDate, 1);
      }
      await deletePost(post.id);
    }
    await appendLog('info', `Cleared ${scheduledPosts.length} scheduled post(s) from queue.`);
    await refreshAll();
  });

  // Daily Reel Manager
  el('save-global-limit-btn').addEventListener('click', async () => {
    const val = Math.max(0, Math.min(50, Number.parseInt(el('global-reel-limit').value, 10) || 0));
    await saveSettings({ dailyReelLimit: val });
    await refreshAll();
  });

  document.querySelectorAll('.preset-limit-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const val = Number.parseInt(btn.dataset.limit, 10);
      await saveSettings({ dailyReelLimit: val });
      await refreshAll();
    });
  });

  el('add-time-slot-btn').addEventListener('click', async () => {
    const slot = el('new-time-slot').value;
    if (!slot) return;
    const next = Array.from(new Set([...state.settings.defaultReelTimeSlots, slot])).sort();
    await saveSettings({ defaultReelTimeSlots: next });
    await refreshAll();
  });

  el('save-override-btn').addEventListener('click', async () => {
    const d = el('override-date').value;
    const lim = el('override-limit').value;
    if (!d) return;
    await setDateReelLimit(d, lim);
    await refreshAll();
  });

  // Settings & Logs
  el('save-settings-btn').addEventListener('click', async () => {
    let selectorOverrides = {};
    const rawJson = el('setting-selectors').value.trim();
    if (rawJson) {
      try {
        selectorOverrides = JSON.parse(rawJson);
      } catch {
        showFeedback('settings-feedback', 'Custom Selector Overrides must be valid JSON.', true);
        return;
      }
    }

    await saveSettings({
      businessSuiteAssetId: el('setting-asset-id').value.trim(),
      timezone: el('setting-timezone').value.trim() || 'Asia/Phnom_Penh',
      defaultPlaylistName: el('setting-default-playlist').value.trim(),
      defaultShareToStory: el('setting-default-share-story').checked,
      pauseBeforeSubmit: el('setting-pause-review').checked,
      delayBetweenPostsSec: Math.max(3, Number.parseInt(el('setting-delay').value, 10) || 15),
      uploadTimeoutSec: Math.max(30, Number.parseInt(el('setting-timeout').value, 10) || 180),
      selectorOverrides,
    });
    await refreshAll();
    showFeedback('settings-feedback', 'Settings saved.');
  });

  el('clear-logs-btn').addEventListener('click', async () => {
    await clearLogs();
    await refreshAll();
  });

  el('clear-all-data-btn').addEventListener('click', async () => {
    if (!confirm('Delete all queued and scheduled posts from local extension storage?')) return;
    await clearAllData();
    await saveSettings({ scheduledReelCounts: {} });
    await clearLogs();
    await refreshAll();
  });

  // Runner & Business Suite
  const triggerRun = () => chrome.runtime.sendMessage({ type: 'RUN_QUEUE' });
  el('run-queue-btn').addEventListener('click', triggerRun);
  el('run-queue-btn-2').addEventListener('click', triggerRun);
  el('stop-queue-btn').addEventListener('click', () => {
    chrome.runtime.sendMessage({ type: 'STOP_QUEUE' });
  });

  el('open-meta-btn').addEventListener('click', () => {
    const assetId = (state.settings?.businessSuiteAssetId || '').trim();
    const url = assetId
      ? `https://business.facebook.com/latest/home?asset_id=${encodeURIComponent(assetId)}`
      : 'https://business.facebook.com/latest/home';
    chrome.tabs.create({ url });
  });

  chrome.runtime.onMessage.addListener((message) => {
    if (message?.type === 'RUNNER_STATE_UPDATED') {
      state.runner = message.state || state.runner;
      refreshAll();
    }
  });
}

// ---------------- Init ----------------
async function init() {
  const today = formatDateLocal();
  el('scheduled-date').value = today;
  el('override-date').value = today;

  bindEvents();
  const runnerRes = await chrome.runtime.sendMessage({ type: 'GET_RUNNER_STATE' }).catch(() => null);
  if (runnerRes?.state) {
    state.runner = runnerRes.state;
  }
  await refreshAll();
  setMode('photo');
}

init();
