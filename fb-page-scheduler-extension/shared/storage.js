const SETTINGS_KEY = 'fb_scheduler_settings_v1';
const LOGS_KEY = 'fb_scheduler_logs_v1';
const MAX_LOGS = 250;

export const DEFAULT_SETTINGS = {
  dailyReelLimit: 3,
  dateReelLimits: {},
  scheduledReelCounts: {},
  defaultReelTimeSlots: ['09:00', '14:00', '19:00'],
  timezone: 'Asia/Phnom_Penh',
  subtitleLocale: 'auto',
  defaultPlaylistName: '',
  defaultShareToStory: false,
  businessSuiteAssetId: '',
  pauseBeforeSubmit: true,
  delayBetweenPostsSec: 15,
  uploadTimeoutSec: 180,
  selectorOverrides: {},
};

/**
 * Retrieve extension settings merged with defaults.
 * @returns {Promise<typeof DEFAULT_SETTINGS>}
 */
export async function getSettings() {
  const data = await chrome.storage.local.get(SETTINGS_KEY);
  const stored = data?.[SETTINGS_KEY] || {};
  return {
    ...DEFAULT_SETTINGS,
    ...stored,
    dateReelLimits: {
      ...DEFAULT_SETTINGS.dateReelLimits,
      ...(stored.dateReelLimits || {}),
    },
    scheduledReelCounts: {
      ...DEFAULT_SETTINGS.scheduledReelCounts,
      ...(stored.scheduledReelCounts || {}),
    },
    defaultReelTimeSlots: Array.isArray(stored.defaultReelTimeSlots) && stored.defaultReelTimeSlots.length > 0
      ? stored.defaultReelTimeSlots
      : [...DEFAULT_SETTINGS.defaultReelTimeSlots],
    selectorOverrides: {
      ...DEFAULT_SETTINGS.selectorOverrides,
      ...(stored.selectorOverrides || {}),
    },
  };
}

/**
 * Save partial settings updates to chrome.storage.local.
 * @param {Partial<typeof DEFAULT_SETTINGS>} partial
 * @returns {Promise<typeof DEFAULT_SETTINGS>}
 */
export async function saveSettings(partial) {
  const current = await getSettings();
  const next = {
    ...current,
    ...partial,
    dateReelLimits: partial.dateReelLimits !== undefined
      ? { ...partial.dateReelLimits }
      : { ...current.dateReelLimits },
    scheduledReelCounts: partial.scheduledReelCounts !== undefined
      ? { ...partial.scheduledReelCounts }
      : { ...current.scheduledReelCounts },
    selectorOverrides: partial.selectorOverrides !== undefined
      ? { ...partial.selectorOverrides }
      : { ...current.selectorOverrides },
  };
  await chrome.storage.local.set({ [SETTINGS_KEY]: next });
  return next;
}

/**
 * Set or clear a per-date Reel limit override.
 * Pass null/undefined/'' to remove the override and revert to dailyReelLimit.
 * @param {string} dateStr
 * @param {number|null|undefined|string} limitOrNull
 * @returns {Promise<typeof DEFAULT_SETTINGS>}
 */
export async function setDateReelLimit(dateStr, limitOrNull) {
  const current = await getSettings();
  const nextMap = { ...current.dateReelLimits };
  if (limitOrNull === null || limitOrNull === undefined || limitOrNull === '') {
    delete nextMap[dateStr];
  } else {
    const parsed = Math.max(0, Math.min(50, Number.parseInt(limitOrNull, 10) || 0));
    nextMap[dateStr] = parsed;
  }
  return saveSettings({ dateReelLimits: nextMap });
}

/**
 * Increment (or decrement) the count of completed/auto-deleted scheduled Reels for a date.
 * @param {string} dateStr
 * @param {number} [delta]
 * @returns {Promise<typeof DEFAULT_SETTINGS>}
 */
export async function incrementScheduledReelCount(dateStr, delta = 1) {
  if (!dateStr) return getSettings();
  const current = await getSettings();
  const nextCounts = { ...current.scheduledReelCounts };
  const prev = Number(nextCounts[dateStr]) || 0;
  const updated = Math.max(0, prev + delta);
  if (updated === 0) {
    delete nextCounts[dateStr];
  } else {
    nextCounts[dateStr] = updated;
  }
  return saveSettings({ scheduledReelCounts: nextCounts });
}

/**
 * Retrieve activity logs (newest first).
 * @returns {Promise<Array<{ id: string, ts: number, level: string, message: string, meta?: any }>>}
 */
export async function getLogs() {
  const data = await chrome.storage.local.get(LOGS_KEY);
  return Array.isArray(data?.[LOGS_KEY]) ? data[LOGS_KEY] : [];
}

/**
 * Append a log entry, keeping up to MAX_LOGS entries.
 * @param {'info'|'warn'|'error'|'success'} level
 * @param {string} message
 * @param {any} [meta]
 * @returns {Promise<void>}
 */
export async function appendLog(level, message, meta = null) {
  const logs = await getLogs();
  const entry = {
    id: crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}_${Math.random()}`,
    ts: Date.now(),
    level,
    message,
    meta,
  };
  const next = [entry, ...logs].slice(0, MAX_LOGS);
  await chrome.storage.local.set({ [LOGS_KEY]: next });
}

/**
 * Clear all stored activity logs.
 * @returns {Promise<void>}
 */
export async function clearLogs() {
  await chrome.storage.local.set({ [LOGS_KEY]: [] });
}
