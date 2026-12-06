/**
 * Format a Date object into local YYYY-MM-DD string.
 * @param {Date} date
 * @returns {string}
 */
export function formatDateLocal(date = new Date()) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

/**
 * Add N days to a YYYY-MM-DD date string without timezone drift.
 * @param {string} dateStr
 * @param {number} days
 * @returns {string}
 */
export function addDays(dateStr, days) {
  const [y, m, d] = dateStr.split('-').map((v) => Number.parseInt(v, 10));
  const dt = new Date(Date.UTC(y, m - 1, d + days));
  const ry = dt.getUTCFullYear();
  const rm = String(dt.getUTCMonth() + 1).padStart(2, '0');
  const rd = String(dt.getUTCDate()).padStart(2, '0');
  return `${ry}-${rm}-${rd}`;
}

/**
 * Resolve the effective daily Reel limit for a specific YYYY-MM-DD date.
 * @param {string} dateStr
 * @param {object} settings
 * @returns {number}
 */
export function getDailyReelLimit(dateStr, settings) {
  const overrides = settings?.dateReelLimits || {};
  if (Object.prototype.hasOwnProperty.call(overrides, dateStr)) {
    const val = Number.parseInt(overrides[dateStr], 10);
    if (!Number.isNaN(val) && val >= 0) return val;
  }
  const fallback = Number.parseInt(settings?.dailyReelLimit ?? 3, 10);
  return Number.isNaN(fallback) || fallback < 0 ? 3 : fallback;
}

/**
 * Count active (non-failed) Reels scheduled on a given date,
 * including completed Reels tracked in settings.scheduledReelCounts.
 * @param {Array<object>} posts
 * @param {string} dateStr
 * @param {string|null} [excludePostId]
 * @param {object|null} [settings]
 * @returns {number}
 */
export function countReelsForDate(posts, dateStr, excludePostId = null, settings = null) {
  let count = Number(settings?.scheduledReelCounts?.[dateStr]) || 0;
  if (!Array.isArray(posts)) return count;
  for (const post of posts) {
    if (
      post &&
      post.type === 'reel' &&
      post.scheduledDate === dateStr &&
      post.status !== 'failed' &&
      post.id !== excludePostId
    ) {
      count += 1;
    }
  }
  return count;
}

/**
 * Compute full Reel quota status for a date.
 * @param {Array<object>} posts
 * @param {string} dateStr
 * @param {object} settings
 * @param {string|null} [excludePostId]
 * @returns {{ date: string, used: number, limit: number, remaining: number, isFull: boolean }}
 */
export function getReelQuotaStatus(posts, dateStr, settings, excludePostId = null) {
  const limit = getDailyReelLimit(dateStr, settings);
  const used = countReelsForDate(posts, dateStr, excludePostId, settings);
  const remaining = Math.max(0, limit - used);
  return {
    date: dateStr,
    used,
    limit,
    remaining,
    isFull: used >= limit,
  };
}

function pickTimeForDate(posts, dateStr, settings) {
  const slots = Array.isArray(settings?.defaultReelTimeSlots) && settings.defaultReelTimeSlots.length > 0
    ? settings.defaultReelTimeSlots
    : ['09:00', '14:00', '19:00'];

  const usedTimes = new Set(
    (posts || [])
      .filter((p) => p && p.type === 'reel' && p.scheduledDate === dateStr && p.status !== 'failed')
      .map((p) => p.scheduledTime)
  );

  for (const slot of slots) {
    if (!usedTimes.has(slot)) return slot;
  }

  // If all configured slots are already taken (e.g., higher daily cap), stagger by 30m after last slot
  const lastSlot = slots[slots.length - 1] || '12:00';
  const [hh, mm] = lastSlot.split(':').map((n) => Number.parseInt(n, 10) || 0);
  let totalMins = hh * 60 + mm + 30;
  for (let i = 0; i < 48; i += 1) {
    const candH = String(Math.floor((totalMins % 1440) / 60)).padStart(2, '0');
    const candM = String(totalMins % 60).padStart(2, '0');
    const cand = `${candH}:${candM}`;
    if (!usedTimes.has(cand)) return cand;
    totalMins += 30;
  }
  return '12:00';
}

/**
 * Find the first date >= startDateStr with remaining Reel capacity.
 * @param {Array<object>} posts
 * @param {string} startDateStr
 * @param {object} settings
 * @param {number} [maxSearchDays]
 * @returns {{ date: string, time: string, used: number, limit: number }|null}
 */
export function findNextAvailableReelSlot(posts, startDateStr, settings, maxSearchDays = 365) {
  for (let offset = 0; offset < maxSearchDays; offset += 1) {
    const candidateDate = addDays(startDateStr, offset);
    const status = getReelQuotaStatus(posts, candidateDate, settings);
    if (!status.isFull) {
      return {
        date: candidateDate,
        time: pickTimeForDate(posts, candidateDate, settings),
        used: status.used,
        limit: status.limit,
      };
    }
  }
  return null;
}

/**
 * Plan a bulk distribution of N Reels starting from startDateStr,
 * strictly honoring default dailyReelLimit and per-date overrides.
 * @param {number} fileCount
 * @param {string} startDateStr
 * @param {Array<object>} existingPosts
 * @param {object} settings
 * @returns {Array<{ date: string, time: string }>}
 */
export function planBulkReelDistribution(fileCount, startDateStr, existingPosts, settings) {
  if (fileCount <= 0) return [];
  const simulatedPosts = Array.isArray(existingPosts) ? [...existingPosts] : [];
  const plan = [];
  let cursorDate = startDateStr;

  for (let i = 0; i < fileCount; i += 1) {
    const slot = findNextAvailableReelSlot(simulatedPosts, cursorDate, settings, 365);
    if (!slot) break;
    plan.push({ date: slot.date, time: slot.time });
    simulatedPosts.push({
      id: `__sim_${i}`,
      type: 'reel',
      scheduledDate: slot.date,
      scheduledTime: slot.time,
      status: 'queued',
    });
    cursorDate = slot.date;
  }

  return plan;
}
