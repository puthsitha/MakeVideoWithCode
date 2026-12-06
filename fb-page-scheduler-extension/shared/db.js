const DB_NAME = 'FBPageSchedulerDB';
const DB_VERSION = 1;
const POSTS_STORE = 'posts';
const MEDIA_STORE = 'media';

/**
 * Open (and initialize if needed) the IndexedDB database.
 * @returns {Promise<IDBDatabase>}
 */
export function openDB() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = (event) => {
      const db = event.target.result;
      if (!db.objectStoreNames.contains(POSTS_STORE)) {
        const postsStore = db.createObjectStore(POSTS_STORE, { keyPath: 'id' });
        postsStore.createIndex('scheduledDate', 'scheduledDate', { unique: false });
        postsStore.createIndex('status', 'status', { unique: false });
        postsStore.createIndex('type', 'type', { unique: false });
      }
      if (!db.objectStoreNames.contains(MEDIA_STORE)) {
        const mediaStore = db.createObjectStore(MEDIA_STORE, { keyPath: 'id' });
        mediaStore.createIndex('postId', 'postId', { unique: false });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

function txPromise(tx) {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error || new Error('Transaction aborted'));
  });
}

function reqPromise(req) {
  return new Promise((resolve, reject) => {
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

/**
 * Save a post and its attached media files atomically.
 * @param {object} post
 * @param {Array<{ id?: string, name: string, mimeType: string, size: number, blob: Blob, order?: number }>} files
 * @returns {Promise<object>}
 */
export async function savePostWithMedia(post, files = []) {
  const db = await openDB();
  const tx = db.transaction([POSTS_STORE, MEDIA_STORE], 'readwrite');
  const postsStore = tx.objectStore(POSTS_STORE);
  const mediaStore = tx.objectStore(MEDIA_STORE);

  const now = Date.now();
  const mediaIds = [];
  const mediaSummary = [];
  let thumbnailMediaId = post.thumbnailMediaId || null;
  let thumbnailSummary = post.thumbnailSummary || null;
  let subtitleMediaId = post.subtitleMediaId || null;
  let subtitleSummary = post.subtitleSummary || null;

  for (let i = 0; i < files.length; i += 1) {
    const file = files[i];
    const role = file.role || 'primary';
    const mediaId = file.id || `${post.id}_m_${i}_${crypto.randomUUID()}`;
    const blob = file.blob instanceof Blob ? file.blob : file;
    const name = file.name || `media_${i}`;
    const mimeType = file.mimeType || blob.type || 'application/octet-stream';
    const size = typeof file.size === 'number' ? file.size : blob.size;
    const summaryItem = { id: mediaId, name, mimeType, size, role };

    if (role === 'thumbnail') {
      thumbnailMediaId = mediaId;
      thumbnailSummary = summaryItem;
    } else if (role === 'subtitle') {
      subtitleMediaId = mediaId;
      subtitleSummary = summaryItem;
    } else {
      mediaIds.push(mediaId);
      mediaSummary.push(summaryItem);
    }

    mediaStore.put({
      id: mediaId,
      postId: post.id,
      role,
      name,
      mimeType,
      size,
      blob,
      order: typeof file.order === 'number' ? file.order : i,
    });
  }

  const hasPrimary = mediaIds.length > 0;
  const record = {
    id: post.id,
    type: post.type,
    topic: post.topic || '',
    caption: post.caption || '',
    hashtags: post.hashtags || '',
    scheduledDate: post.scheduledDate,
    scheduledTime: post.scheduledTime || '09:00',
    mediaIds: hasPrimary ? mediaIds : (post.mediaIds || []),
    mediaSummary: hasPrimary ? mediaSummary : (post.mediaSummary || []),
    thumbnailMediaId,
    thumbnailSummary,
    subtitleMediaId,
    subtitleSummary,
    playlistName: post.playlistName || '',
    shareToStory: Boolean(post.shareToStory),
    status: post.status || 'queued',
    error: post.error ?? null,
    createdAt: post.createdAt || now,
    updatedAt: now,
    lastRunAt: post.lastRunAt ?? null,
  };

  postsStore.put(record);
  await txPromise(tx);
  db.close();
  return record;
}

/**
 * Update an existing post record (and optionally replace media).
 * @param {object} post
 * @param {Array<object>|null} replacementFiles
 * @returns {Promise<object>}
 */
export async function updatePost(post, replacementFiles = null) {
  if (Array.isArray(replacementFiles)) {
    const existingMedia = await getMediaByPostId(post.id);
    const db = await openDB();
    const tx = db.transaction([POSTS_STORE, MEDIA_STORE], 'readwrite');
    const mediaStore = tx.objectStore(MEDIA_STORE);
    for (const m of existingMedia) {
      mediaStore.delete(m.id);
    }
    await txPromise(tx);
    db.close();
    return savePostWithMedia(post, replacementFiles);
  }

  const db = await openDB();
  const tx = db.transaction([POSTS_STORE], 'readwrite');
  const store = tx.objectStore(POSTS_STORE);
  const existing = await reqPromise(store.get(post.id));
  const merged = {
    ...(existing || {}),
    ...post,
    updatedAt: Date.now(),
  };
  store.put(merged);
  await txPromise(tx);
  db.close();
  return merged;
}

/**
 * Get a single post by ID.
 * @param {string} id
 * @returns {Promise<object|undefined>}
 */
export async function getPost(id) {
  const db = await openDB();
  const tx = db.transaction([POSTS_STORE], 'readonly');
  const result = await reqPromise(tx.objectStore(POSTS_STORE).get(id));
  await txPromise(tx);
  db.close();
  return result;
}

/**
 * Get all posts sorted by scheduledDate and scheduledTime ascending.
 * @returns {Promise<Array<object>>}
 */
export async function getAllPosts() {
  const db = await openDB();
  const tx = db.transaction([POSTS_STORE], 'readonly');
  const all = await reqPromise(tx.objectStore(POSTS_STORE).getAll());
  await txPromise(tx);
  db.close();
  return (all || []).sort((a, b) => {
    const da = `${a.scheduledDate || ''}T${a.scheduledTime || '00:00'}`;
    const dbStr = `${b.scheduledDate || ''}T${b.scheduledTime || '00:00'}`;
    if (da !== dbStr) return da.localeCompare(dbStr);
    return (a.createdAt || 0) - (b.createdAt || 0);
  });
}

/**
 * Delete a post and all of its media records.
 * @param {string} id
 * @returns {Promise<void>}
 */
export async function deletePost(id) {
  const mediaList = await getMediaByPostId(id);
  const db = await openDB();
  const tx = db.transaction([POSTS_STORE, MEDIA_STORE], 'readwrite');
  tx.objectStore(POSTS_STORE).delete(id);
  const mediaStore = tx.objectStore(MEDIA_STORE);
  for (const m of mediaList) {
    mediaStore.delete(m.id);
  }
  await txPromise(tx);
  db.close();
}

/**
 * Fetch all media records for a given postId sorted by order.
 * @param {string} postId
 * @returns {Promise<Array<object>>}
 */
export async function getMediaByPostId(postId) {
  const db = await openDB();
  const tx = db.transaction([MEDIA_STORE], 'readonly');
  const index = tx.objectStore(MEDIA_STORE).index('postId');
  const items = await reqPromise(index.getAll(postId));
  await txPromise(tx);
  db.close();
  return (items || []).sort((a, b) => (a.order || 0) - (b.order || 0));
}

/**
 * Fetch a single media record by media ID.
 * @param {string} id
 * @returns {Promise<object|undefined>}
 */
export async function getMediaBlob(id) {
  const db = await openDB();
  const tx = db.transaction([MEDIA_STORE], 'readonly');
  const item = await reqPromise(tx.objectStore(MEDIA_STORE).get(id));
  await txPromise(tx);
  db.close();
  return item;
}

/**
 * Remove all posts and media from IndexedDB.
 * @returns {Promise<void>}
 */
export async function clearAllData() {
  const db = await openDB();
  const tx = db.transaction([POSTS_STORE, MEDIA_STORE], 'readwrite');
  tx.objectStore(POSTS_STORE).clear();
  tx.objectStore(MEDIA_STORE).clear();
  await txPromise(tx);
  db.close();
}
