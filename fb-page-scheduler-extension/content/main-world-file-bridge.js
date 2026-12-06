(() => {
  if (window.__fbSchedMainBridgeLoaded) return;
  window.__fbSchedMainBridgeLoaded = true;

  let pendingFiles = null;
  let expiresAt = 0;

  function consumePendingFiles() {
    if (!pendingFiles || Date.now() > expiresAt) {
      pendingFiles = null;
      expiresAt = 0;
      return null;
    }
    const files = pendingFiles;
    pendingFiles = null;
    expiresAt = 0;
    return files;
  }

  window.addEventListener('message', (event) => {
    if (event.source !== window) return;
    const data = event.data;
    if (!data || data.source !== 'fb-sched-isolated') return;

    if (data.type === 'ARM_FILE_UPLOAD') {
      pendingFiles = Array.isArray(data.files) ? data.files : null;
      expiresAt = Date.now() + (Number(data.ttlMs) || 15000);
      window.postMessage(
        {
          source: 'fb-sched-main',
          type: 'ARM_ACK',
          requestId: data.requestId || null,
        },
        '*'
      );
      return;
    }

    if (data.type === 'DISARM_FILE_UPLOAD') {
      pendingFiles = null;
      expiresAt = 0;
    }
  });

  const originalInputClick = HTMLInputElement.prototype.click;
  HTMLInputElement.prototype.click = function patchedFileClick(...args) {
    try {
      if ((this.type || '').toLowerCase() === 'file') {
        const files = consumePendingFiles();
        if (files && files.length > 0) {
          const dt = new DataTransfer();
          for (const file of files) {
            dt.items.add(file);
          }
          this.files = dt.files;
          this.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
          this.dispatchEvent(new Event('change', { bubbles: true, composed: true }));
          window.postMessage(
            {
              source: 'fb-sched-main',
              type: 'FILE_UPLOAD_INJECTED',
              ok: true,
              count: files.length,
            },
            '*'
          );
          return;
        }
      }
    } catch {
      // Fall back to native click on unexpected errors
    }
    return originalInputClick.apply(this, args);
  };

  if (typeof window.showOpenFilePicker === 'function') {
    const originalShowOpenFilePicker = window.showOpenFilePicker.bind(window);
    window.showOpenFilePicker = async function patchedShowOpenFilePicker(...args) {
      const files = consumePendingFiles();
      if (files && files.length > 0) {
        window.postMessage(
          {
            source: 'fb-sched-main',
            type: 'FILE_UPLOAD_INJECTED',
            ok: true,
            count: files.length,
          },
          '*'
        );
        return files.map((file) => ({
          kind: 'file',
          name: file.name,
          getFile: async () => file,
        }));
      }
      return originalShowOpenFilePicker(...args);
    };
  }
})();
