import {
  getAllPosts,
  getPost,
  updatePost,
  deletePost,
  getMediaByPostId,
} from '../shared/db.js';
import { getSettings, appendLog, incrementScheduledReelCount } from '../shared/storage.js';

const CHUNK_SIZE_BYTES = 2 * 1024 * 1024; // ~2MB raw bytes per message

const runnerState = {
  running: false,
  stopRequested: false,
  currentPostId: null,
  currentStep: '',
  activeTabId: null,
  queueIds: [],
};

function broadcastState() {
  chrome.runtime.sendMessage({
    type: 'RUNNER_STATE_UPDATED',
    state: { ...runnerState },
  }).catch(() => {
    // Ignore when no dashboard/popup listeners are open
  });
}

async function refreshBadge() {
  try {
    const posts = await getAllPosts();
    const queuedCount = posts.filter((p) => p.status === 'queued').length;
    await chrome.action.setBadgeText({
      text: queuedCount > 0 ? String(queuedCount) : '',
    });
    await chrome.action.setBadgeBackgroundColor({ color: '#4F46E5' });
  } catch (err) {
    console.warn('Badge refresh failed:', err);
  }
}

function buildComposerUrl(postType, assetId) {
  const base = postType === 'reel'
    ? 'https://business.facebook.com/latest/reels_composer'
    : 'https://business.facebook.com/latest/composer';
  const trimmed = (assetId || '').trim();
  if (!trimmed) return base;
  return `${base}?asset_id=${encodeURIComponent(trimmed)}`;
}

function waitForTabComplete(tabId, timeoutMs = 45000) {
  return new Promise((resolve, reject) => {
    let settled = false;
    const timer = setTimeout(() => {
      if (settled) return;
      settled = true;
      chrome.tabs.onUpdated.removeListener(listener);
      reject(new Error('Timed out waiting for Meta Business Suite tab to load.'));
    }, timeoutMs);

    function listener(updatedTabId, info) {
      if (updatedTabId === tabId && info.status === 'complete') {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        chrome.tabs.onUpdated.removeListener(listener);
        resolve();
      }
    }

    chrome.tabs.onUpdated.addListener(listener);
    chrome.tabs.get(tabId).then((tab) => {
      if (!settled && tab && tab.status === 'complete') {
        settled = true;
        clearTimeout(timer);
        chrome.tabs.onUpdated.removeListener(listener);
        resolve();
      }
    }).catch(() => {});
  });
}

async function openOrReuseComposerTab(url) {
  if (runnerState.activeTabId) {
    try {
      const existing = await chrome.tabs.get(runnerState.activeTabId);
      if (existing) {
        await chrome.tabs.update(existing.id, { url, active: true });
        await waitForTabComplete(existing.id);
        return existing.id;
      }
    } catch {
      runnerState.activeTabId = null;
    }
  }

  const tabs = await chrome.tabs.query({ url: 'https://business.facebook.com/*' });
  if (tabs.length > 0) {
    const tab = tabs[0];
    await chrome.tabs.update(tab.id, { url, active: true });
    await waitForTabComplete(tab.id);
    runnerState.activeTabId = tab.id;
    return tab.id;
  }

  const created = await chrome.tabs.create({ url, active: true });
  await waitForTabComplete(created.id);
  runnerState.activeTabId = created.id;
  return created.id;
}

async function ensureContentScriptReady(tabId) {
  try {
    await chrome.scripting.executeScript({
      target: { tabId },
      world: 'MAIN',
      files: ['content/main-world-file-bridge.js'],
    });
  } catch (bridgeErr) {
    console.warn('MAIN-world file bridge injection warning:', bridgeErr);
  }

  for (let attempt = 0; attempt < 3; attempt += 1) {
    try {
      const res = await chrome.tabs.sendMessage(tabId, { type: 'PING' });
      if (res?.ok) return;
    } catch {
      // Fall through and inject manually
    }
    try {
      await chrome.scripting.executeScript({
        target: { tabId },
        files: ['content/business-suite-automator.js'],
      });
    } catch (injectErr) {
      if (attempt === 2) throw injectErr;
    }
    await sleep(600);
  }
  throw new Error('Could not connect to Business Suite content script. Make sure you are logged into business.facebook.com.');
}

function uint8ToBase64(bytes) {
  const step = 0x8000;
  let binary = '';
  for (let i = 0; i < bytes.length; i += step) {
    const slice = bytes.subarray(i, Math.min(i + step, bytes.length));
    binary += String.fromCharCode(...slice);
  }
  return btoa(binary);
}

async function transferMediaToTab(tabId, postId) {
  const mediaItems = await getMediaByPostId(postId);
  if (!mediaItems.length) {
    throw new Error('No media files attached to this post.');
  }

  for (const item of mediaItems) {
    const buffer = await item.blob.arrayBuffer();
    const bytes = new Uint8Array(buffer);
    const totalChunks = Math.max(1, Math.ceil(bytes.length / CHUNK_SIZE_BYTES));

    await chrome.tabs.sendMessage(tabId, {
      type: 'MEDIA_TRANSFER_INIT',
      mediaId: item.id,
      name: item.name,
      mimeType: item.mimeType || 'application/octet-stream',
      size: item.size || bytes.length,
      totalChunks,
    });

    for (let idx = 0; idx < totalChunks; idx += 1) {
      if (runnerState.stopRequested) {
        throw new Error('Stopped by user.');
      }
      const start = idx * CHUNK_SIZE_BYTES;
      const end = Math.min(start + CHUNK_SIZE_BYTES, bytes.length);
      const chunkBytes = bytes.subarray(start, end);
      const base64 = uint8ToBase64(chunkBytes);

      await chrome.tabs.sendMessage(tabId, {
        type: 'MEDIA_TRANSFER_CHUNK',
        mediaId: item.id,
        chunkIndex: idx,
        data: base64,
      });
    }

    await chrome.tabs.sendMessage(tabId, {
      type: 'MEDIA_TRANSFER_DONE',
      mediaId: item.id,
    });
  }
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function runSinglePostRecord(post, settings) {
  runnerState.currentPostId = post.id;
  runnerState.currentStep = `Opening Business Suite (${post.type === 'reel' ? 'Reels' : 'Post'} Composer)...`;
  broadcastState();

  await updatePost({
    id: post.id,
    status: 'running',
    error: null,
    lastRunAt: Date.now(),
  });
  await refreshBadge();

  try {
    const url = buildComposerUrl(post.type, settings.businessSuiteAssetId);
    const tabId = await openOrReuseComposerTab(url);

    if (runnerState.stopRequested) {
      throw new Error('ABORTED_BY_USER');
    }

    runnerState.currentStep = 'Connecting to Meta Business Suite page...';
    broadcastState();
    await sleep(1500);
    await ensureContentScriptReady(tabId);

    runnerState.currentStep = 'Transferring media files to composer...';
    broadcastState();
    await transferMediaToTab(tabId, post.id);

    if (runnerState.stopRequested) {
      throw new Error('ABORTED_BY_USER');
    }

    runnerState.currentStep = 'Automating Meta Business Suite composer...';
    broadcastState();

    const response = await chrome.tabs.sendMessage(tabId, {
      type: 'EXECUTE_SCHEDULE_POST',
      post: {
        id: post.id,
        type: post.type,
        topic: post.topic || '',
        caption: post.caption,
        hashtags: post.hashtags,
        scheduledDate: post.scheduledDate,
        scheduledTime: post.scheduledTime,
        mediaIds: post.mediaIds,
        thumbnailMediaId: post.thumbnailMediaId || null,
        subtitleMediaId: post.subtitleMediaId || null,
        playlistName: post.playlistName || '',
        shareToStory: Boolean(post.shareToStory),
      },
      settings: {
        timezone: settings.timezone || 'Asia/Phnom_Penh',
        subtitleLocale: settings.subtitleLocale || 'auto',
        pauseBeforeSubmit: Boolean(settings.pauseBeforeSubmit),
        uploadTimeoutSec: Number(settings.uploadTimeoutSec) || 180,
        selectorOverrides: settings.selectorOverrides || {},
      },
    });

    if (!response?.ok) {
      throw new Error(response?.error || 'Automation failed on Business Suite page.');
    }

    if (post.type === 'reel') {
      await incrementScheduledReelCount(post.scheduledDate, 1);
      await deletePost(post.id);
      await appendLog('success', `Scheduled reel for ${post.scheduledDate} ${post.scheduledTime} and removed from queue.`, {
        postId: post.id,
        note: response.note || '',
      });
    } else {
      await updatePost({
        id: post.id,
        status: 'scheduled',
        error: null,
      });
      await appendLog('success', `Scheduled ${post.type} for ${post.scheduledDate} ${post.scheduledTime}`, {
        postId: post.id,
        note: response.note || '',
      });
    }

    chrome.notifications?.create({
      type: 'basic',
      iconUrl: '../icons/icon128.png',
      title: 'FB Page Scheduler',
      message: `${post.type === 'reel' ? 'Reel' : 'Multi-Photo Post'} scheduled for ${post.scheduledDate} ${post.scheduledTime}.`,
    });
  } catch (err) {
    const msg = err?.message || String(err);
    const aborted = msg.includes('ABORTED_BY_USER') || msg.includes('Stopped by user');
    await updatePost({
      id: post.id,
      status: aborted ? 'queued' : 'failed',
      error: aborted ? null : msg,
    });
    await appendLog(aborted ? 'warn' : 'error', aborted
      ? `Stopped post ${post.id} (${post.scheduledDate})`
      : `Failed ${post.type} (${post.scheduledDate} ${post.scheduledTime}): ${msg}`, {
      postId: post.id,
    });
    if (aborted) {
      throw err;
    }
  } finally {
    await refreshBadge();
    broadcastState();
  }
}

async function processQueue(targetPostIds = null) {
  if (runnerState.running) return;
  runnerState.running = true;
  runnerState.stopRequested = false;
  broadcastState();

  try {
    const settings = await getSettings();
    const allPosts = await getAllPosts();
    const queue = targetPostIds
      ? allPosts.filter((p) => targetPostIds.includes(p.id))
      : allPosts.filter((p) => p.status === 'queued');

    runnerState.queueIds = queue.map((p) => p.id);
    broadcastState();

    if (queue.length === 0) {
      await appendLog('info', 'Queue runner started, but there are no queued posts to process.');
      return;
    }

    await appendLog('info', `Queue runner started (${queue.length} post${queue.length > 1 ? 's' : ''}).`);

    for (let i = 0; i < queue.length; i += 1) {
      if (runnerState.stopRequested) break;
      const freshPost = (await getPost(queue[i].id)) || queue[i];
      try {
        await runSinglePostRecord(freshPost, settings);
      } catch (err) {
        if ((err?.message || '').includes('ABORTED_BY_USER')) {
          break;
        }
      }

      if (i < queue.length - 1 && !runnerState.stopRequested) {
        const waitSec = Math.max(3, Number(settings.delayBetweenPostsSec) || 15);
        runnerState.currentStep = `Waiting ${waitSec}s before next post...`;
        broadcastState();
        for (let s = 0; s < waitSec; s += 1) {
          if (runnerState.stopRequested) break;
          await sleep(1000);
        }
      }
    }
  } finally {
    runnerState.running = false;
    runnerState.stopRequested = false;
    runnerState.currentPostId = null;
    runnerState.currentStep = '';
    runnerState.queueIds = [];
    await refreshBadge();
    broadcastState();
  }
}

chrome.runtime.onInstalled.addListener(() => {
  refreshBadge();
});

chrome.runtime.onStartup.addListener(() => {
  refreshBadge();
});

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (!message || !message.type) return false;

  if (message.type === 'GET_RUNNER_STATE') {
    sendResponse({ ok: true, state: { ...runnerState } });
    return false;
  }

  if (message.type === 'REFRESH_BADGE') {
    refreshBadge().then(() => sendResponse({ ok: true }));
    return true;
  }

  if (message.type === 'RUN_QUEUE') {
    if (runnerState.running) {
      sendResponse({ ok: false, error: 'Queue is already running.' });
      return false;
    }
    processQueue(null);
    sendResponse({ ok: true });
    return false;
  }

  if (message.type === 'RUN_SINGLE_POST') {
    if (runnerState.running) {
      sendResponse({ ok: false, error: 'Queue is already running.' });
      return false;
    }
    processQueue([message.postId]);
    sendResponse({ ok: true });
    return false;
  }

  if (message.type === 'STOP_QUEUE') {
    runnerState.stopRequested = true;
    runnerState.currentStep = 'Stopping...';
    broadcastState();
    if (runnerState.activeTabId) {
      chrome.tabs.sendMessage(runnerState.activeTabId, { type: 'ABORT_AUTOMATION' }).catch(() => {});
    }
    sendResponse({ ok: true });
    return false;
  }

  if (message.type === 'AUTOMATION_PROGRESS') {
    runnerState.currentStep = message.step || runnerState.currentStep;
    broadcastState();
    if (message.log) {
      appendLog('info', message.log);
    }
    sendResponse({ ok: true });
    return false;
  }

  return false;
});
