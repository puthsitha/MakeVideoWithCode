(() => {
  if (window.__fbPageSchedulerLoaded) return;
  window.__fbPageSchedulerLoaded = true;

  const receivedMedia = new Map();
  let abortRequested = false;
  let reviewResolver = null;
  let currentCaptionText = '';

  function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  function checkAbort() {
    if (abortRequested) {
      throw new Error('ABORTED_BY_USER');
    }
  }

  function reportProgress(step, log = null) {
    updateHud({ step });
    chrome.runtime.sendMessage({
      type: 'AUTOMATION_PROGRESS',
      step,
      log,
    }).catch(() => {});
  }

  // ---------------- Floating HUD ----------------
  function ensureHud() {
    let hud = document.getElementById('fb-sched-hud');
    if (hud) return hud;

    hud = document.createElement('div');
    hud.id = 'fb-sched-hud';
    hud.style.cssText = [
      'position:fixed',
      'bottom:20px',
      'right:20px',
      'z-index:2147483647',
      'width:340px',
      'background:#0f172a',
      'color:#f8fafc',
      'border:1px solid #334155',
      'border-radius:12px',
      'box-shadow:0 16px 40px rgba(0,0,0,0.45)',
      'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif',
      'padding:14px 16px',
      'font-size:13px',
      'line-height:1.4',
    ].join(';');

    hud.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
        <div style="font-weight:700;font-size:13px;color:#93c5fd;">FB Page Scheduler</div>
        <div id="fb-sched-hud-badge" style="font-size:11px;padding:2px 8px;border-radius:999px;background:#1e293b;color:#cbd5e1;">Active</div>
      </div>
      <div id="fb-sched-hud-target" style="font-size:12px;color:#cbd5e1;margin-bottom:6px;"></div>
      <div id="fb-sched-hud-step" style="font-size:12px;color:#f8fafc;background:#1e293b;padding:8px 10px;border-radius:8px;margin-bottom:10px;">Initializing...</div>
      <div id="fb-sched-hud-actions" style="display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap;">
        <button id="fb-sched-hud-copy" style="display:none;background:#334155;color:#fff;border:none;border-radius:7px;padding:6px 10px;font-size:12px;font-weight:600;cursor:pointer;">Copy Caption</button>
        <button id="fb-sched-hud-continue" style="display:none;background:#16a34a;color:#fff;border:none;border-radius:7px;padding:6px 11px;font-size:12px;font-weight:600;cursor:pointer;">Mark Scheduled & Continue</button>
        <button id="fb-sched-hud-stop" style="background:#dc2626;color:#fff;border:none;border-radius:7px;padding:6px 11px;font-size:12px;font-weight:600;cursor:pointer;">Stop</button>
      </div>
    `;

    document.body.appendChild(hud);

    hud.querySelector('#fb-sched-hud-copy').addEventListener('click', async () => {
      if (!currentCaptionText) return;
      try {
        await navigator.clipboard.writeText(currentCaptionText);
        const btn = hud.querySelector('#fb-sched-hud-copy');
        btn.textContent = 'Copied!';
        setTimeout(() => { btn.textContent = 'Copy Caption'; }, 1800);
      } catch {
        // Ignore clipboard errors
      }
    });

    hud.querySelector('#fb-sched-hud-stop').addEventListener('click', () => {
      abortRequested = true;
      if (reviewResolver) {
        reviewResolver({ ok: false, aborted: true });
        reviewResolver = null;
      }
      chrome.runtime.sendMessage({ type: 'STOP_QUEUE' }).catch(() => {});
      updateHud({ step: 'Stopping...', badge: 'Stopped' });
    });

    hud.querySelector('#fb-sched-hud-continue').addEventListener('click', () => {
      if (reviewResolver) {
        reviewResolver({ ok: true });
        reviewResolver = null;
      }
    });

    return hud;
  }

  function updateHud({ target, step, badge, showContinue, showCopy }) {
    const hud = ensureHud();
    if (target !== undefined) {
      hud.querySelector('#fb-sched-hud-target').textContent = target;
    }
    if (step !== undefined) {
      hud.querySelector('#fb-sched-hud-step').textContent = step;
    }
    if (badge !== undefined) {
      hud.querySelector('#fb-sched-hud-badge').textContent = badge;
    }
    if (showContinue !== undefined) {
      hud.querySelector('#fb-sched-hud-continue').style.display = showContinue ? 'inline-block' : 'none';
    }
    if (showCopy !== undefined) {
      hud.querySelector('#fb-sched-hud-copy').style.display = showCopy ? 'inline-block' : 'none';
    }
  }

  function removeHudLater(delayMs = 4500) {
    setTimeout(() => {
      const hud = document.getElementById('fb-sched-hud');
      if (hud) hud.remove();
    }, delayMs);
  }

  // ---------------- DOM Helpers ----------------
  function isVisible(el) {
    if (!el) return false;
    const style = window.getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') {
      return false;
    }
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  }

  function waitFor(predicateFn, timeoutMs = 20000, label = 'Meta Business Suite UI element', intervalMs = 300) {
    return new Promise((resolve, reject) => {
      const start = Date.now();
      let done = false;
      let observer = null;
      let timer = null;

      function cleanup() {
        if (observer) observer.disconnect();
        if (timer) clearInterval(timer);
      }

      function check() {
        if (done) return;
        if (abortRequested) {
          done = true;
          cleanup();
          reject(new Error('ABORTED_BY_USER'));
          return;
        }
        try {
          const val = predicateFn();
          if (val) {
            done = true;
            cleanup();
            resolve(val);
            return;
          }
        } catch {
          // Keep waiting
        }
        if (Date.now() - start >= timeoutMs) {
          done = true;
          cleanup();
          reject(new Error(`Timed out waiting for ${label} (URL: ${window.location.pathname}).`));
        }
      }

      observer = new MutationObserver(check);
      observer.observe(document.documentElement, { childList: true, subtree: true, attributes: true });
      timer = setInterval(check, intervalMs);
      check();
    });
  }

  function findAllButtonsByText(patterns, root = document) {
    const candidates = Array.from(
      root.querySelectorAll('button, [role="button"], [role="menuitem"], [role="tab"], [role="radio"], a, [role="link"]')
    );
    const matches = [];
    const seen = new Set();

    const addMatch = (el) => {
      if (!seen.has(el)) {
        seen.add(el);
        matches.push(el);
      }
    };

    for (const pattern of patterns) {
      const regex = pattern instanceof RegExp ? pattern : new RegExp(`^\\s*${escapeRegex(pattern)}\\s*$`, 'i');
      for (const el of candidates) {
        if (!isVisible(el)) continue;
        if (el.getAttribute('aria-disabled') === 'true' || el.disabled) continue;
        const text = (el.textContent || '').trim();
        const aria = (el.getAttribute('aria-label') || '').trim();
        if (regex.test(text) || regex.test(aria)) {
          addMatch(el);
        }
      }
    }
    // Fallback substring match
    for (const pattern of patterns) {
      const regex = pattern instanceof RegExp ? pattern : new RegExp(escapeRegex(pattern), 'i');
      for (const el of candidates) {
        if (!isVisible(el)) continue;
        if (el.getAttribute('aria-disabled') === 'true' || el.disabled) continue;
        const text = (el.textContent || '').trim();
        const aria = (el.getAttribute('aria-label') || '').trim();
        if (regex.test(text) || regex.test(aria)) {
          addMatch(el);
        }
      }
    }
    return matches;
  }

  function findButtonByText(patterns, root = document) {
    return findAllButtonsByText(patterns, root)[0] || null;
  }

  function escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  }

  function attachFilesToInput(inputEl, files) {
    const dt = new DataTransfer();
    for (const file of files) {
      dt.items.add(file);
    }
    inputEl.files = dt.files;
    inputEl.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
    inputEl.dispatchEvent(new Event('change', { bubbles: true, composed: true }));
  }

  async function typeIntoEditable(el, text) {
    if (!text) return;
    el.focus();
    await sleep(150);
    if (el.tagName === 'TEXTAREA' || el.tagName === 'INPUT') {
      setInputValue(el, text);
      return;
    }

    const selectAll = () => {
      const sel = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(el);
      sel.removeAllRanges();
      sel.addRange(range);
    };

    // 1. Try synthetic ClipboardEvent paste first (cleanest for Meta's Lexical multi-line editors)
    try {
      selectAll();
      const dt = new DataTransfer();
      dt.setData('text/plain', text);
      const pasteEvent = new ClipboardEvent('paste', {
        bubbles: true,
        cancelable: true,
        clipboardData: dt,
      });
      el.dispatchEvent(pasteEvent);
      await sleep(200);
      if ((el.textContent || '').trim().length >= Math.min(8, text.trim().length)) {
        return;
      }
    } catch {
      // Fall through to execCommand line-by-line
    }

    // 2. Fallback: insert line-by-line without dispatching a trailing duplicate InputEvent
    try {
      selectAll();
      document.execCommand('delete', false);
      const lines = text.split(/\r?\n/);
      for (let i = 0; i < lines.length; i += 1) {
        if (lines[i]) {
          document.execCommand('insertText', false, lines[i]);
        }
        if (i < lines.length - 1) {
          document.execCommand('insertLineBreak', false);
        }
      }
    } catch {
      el.textContent = text;
      el.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: text }));
    }
    await sleep(150);
  }

  function setInputValue(el, value) {
    const proto = el.tagName === 'TEXTAREA'
      ? window.HTMLTextAreaElement.prototype
      : window.HTMLInputElement.prototype;
    const descriptor = Object.getOwnPropertyDescriptor(proto, 'value');
    if (descriptor && descriptor.set) {
      descriptor.set.call(el, value);
    } else {
      el.value = value;
    }
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    el.dispatchEvent(new Event('blur', { bubbles: true }));
  }

  function formatUsDate(isoDate) {
    // Converts YYYY-MM-DD -> MM/DD/YYYY (Meta Business Suite default date input format)
    const [y, m, d] = isoDate.split('-');
    return `${m}/${d}/${y}`;
  }

  function formatTimeParts(hhmm) {
    const [hStr, mStr] = (hhmm || '09:00').split(':');
    const h24 = Number.parseInt(hStr, 10) || 0;
    const mins = mStr || '00';
    const ampm = h24 >= 12 ? 'PM' : 'AM';
    const h12 = h24 % 12 === 0 ? 12 : h24 % 12;
    return {
      h24: String(h24).padStart(2, '0'),
      h12: String(h12).padStart(2, '0'),
      mins: String(mins).padStart(2, '0'),
      ampm,
      hhmm24: `${String(h24).padStart(2, '0')}:${String(mins).padStart(2, '0')}`,
      hhmm12: `${h12}:${String(mins).padStart(2, '0')} ${ampm}`,
    };
  }

  function collectAllFileInputs() {
    const docs = [document];
    for (const frame of Array.from(document.querySelectorAll('iframe'))) {
      try {
        if (frame.contentDocument) docs.push(frame.contentDocument);
      } catch {
        // Ignore cross-origin iframes
      }
    }
    const inputs = [];
    for (const doc of docs) {
      inputs.push(...Array.from(doc.querySelectorAll('input[type="file"]')));
    }
    return inputs;
  }

  function findFileInput(kind, overrides = {}, allowAny = false) {
    if (overrides?.fileInputSelector && (kind === 'video' || kind === 'image')) {
      const custom = document.querySelector(overrides.fileInputSelector);
      if (custom) return custom;
    }

    const inputs = collectAllFileInputs();
    if (inputs.length === 0) return null;

    const matchers = {
      video: (a) => a.includes('video') || a.includes('mp4') || a.includes('mov') || a.includes('quicktime') || a.includes('*/*'),
      image: (a) => a.includes('image') || a.includes('jpeg') || a.includes('jpg') || a.includes('png') || a.includes('webp') || a.includes('*/*'),
      subtitle: (a) => a.includes('.srt') || a.includes('.vtt') || a.includes('subrip') || a.includes('vtt'),
    };
    const matcher = matchers[kind];

    for (const input of inputs) {
      const accept = (input.getAttribute('accept') || '').toLowerCase();
      if (matcher ? matcher(accept) : (!kind || accept.includes(kind))) {
        return input;
      }
    }

    if (allowAny) {
      return inputs.find((inp) => !inp.getAttribute('accept')) || inputs[0];
    }
    return null;
  }

  function armMainWorldUpload(files, ttlMs = 15000) {
    const requestId = `arm_${Date.now()}_${Math.random()}`;
    return new Promise((resolve) => {
      let settled = false;
      const timer = setTimeout(() => {
        if (settled) return;
        settled = true;
        window.removeEventListener('message', onAck);
        resolve(false);
      }, 600);

      function onAck(event) {
        if (event.source !== window) return;
        const d = event.data;
        if (d?.source === 'fb-sched-main' && d.type === 'ARM_ACK' && d.requestId === requestId) {
          if (settled) return;
          settled = true;
          clearTimeout(timer);
          window.removeEventListener('message', onAck);
          resolve(true);
        }
      }

      window.addEventListener('message', onAck);
      window.postMessage(
        {
          source: 'fb-sched-isolated',
          type: 'ARM_FILE_UPLOAD',
          requestId,
          files,
          ttlMs,
        },
        '*'
      );
    });
  }

  function disarmMainWorldUpload() {
    window.postMessage(
      {
        source: 'fb-sched-isolated',
        type: 'DISARM_FILE_UPLOAD',
      },
      '*'
    );
  }

  function waitForMainWorldInjection(timeoutMs = 10000) {
    return new Promise((resolve) => {
      let settled = false;
      const timer = setTimeout(() => {
        if (settled) return;
        settled = true;
        window.removeEventListener('message', onInjected);
        resolve(false);
      }, timeoutMs);

      function onInjected(event) {
        if (event.source !== window) return;
        const d = event.data;
        if (d?.source === 'fb-sched-main' && d.type === 'FILE_UPLOAD_INJECTED' && d.ok) {
          if (settled) return;
          settled = true;
          clearTimeout(timer);
          window.removeEventListener('message', onInjected);
          resolve(true);
        }
      }

      window.addEventListener('message', onInjected);
    });
  }

  function setScheduleTimeViaMainWorld(timeParts, timeoutMs = 8000) {
    const requestId = `time_${Date.now()}_${Math.random()}`;
    return new Promise((resolve) => {
      let settled = false;
      const timer = setTimeout(() => {
        if (settled) return;
        settled = true;
        window.removeEventListener('message', onResult);
        resolve(null);
      }, timeoutMs);

      function onResult(event) {
        if (event.source !== window) return;
        const d = event.data;
        if (d?.source === 'fb-sched-main' && d.type === 'SET_SCHEDULE_TIME_RESULT' && d.requestId === requestId) {
          if (settled) return;
          settled = true;
          clearTimeout(timer);
          window.removeEventListener('message', onResult);
          resolve(d);
        }
      }

      window.addEventListener('message', onResult);
      window.postMessage(
        {
          source: 'fb-sched-isolated',
          type: 'SET_SCHEDULE_TIME',
          requestId,
          payload: timeParts,
        },
        '*'
      );
    });
  }

  async function uploadViaComposer(kind, files, overrides = {}) {
    // If Business Suite redirected to Home/Content, try clicking Create Reel / Create Post first
    if (/\/latest\/(home|content)/i.test(window.location.pathname)) {
      const createBtn = findButtonByText(
        kind === 'video' ? ['Create reel', 'Create Reel'] : ['Create post', 'Create Post']
      );
      if (createBtn) {
        reportProgress(`Redirected to Business Suite Home — clicking "${createBtn.textContent.trim()}"...`);
        createBtn.click();
        await sleep(2200);
      }
    }

    const triggerLabels = kind === 'video'
      ? [
          overrides.addVideoLabel || 'Add video',
          'Upload video',
          'Upload from computer',
          'Select video',
          'បន្ថែមវីដេអូ',
        ]
      : [
          overrides.addPhotoLabel || 'Add photo',
          'Add photos',
          'Photo/video',
          'Upload from computer',
          'បន្ថែមរូបភាព',
        ];

    const found = await waitFor(() => {
      const inp = findFileInput(kind, overrides, false);
      if (inp) return { kind: 'input', el: inp };
      const btn = findButtonByText(triggerLabels);
      if (btn) return { kind: 'button', el: btn };
      return null;
    }, 30000, kind === 'video' ? 'Reels video upload field' : 'Post photo upload field');

    if (found.kind === 'input') {
      attachFilesToInput(found.el, files);
      return;
    }

    // Arm MAIN-world file bridge before clicking the upload button (handles detached in-memory <input type="file">)
    await armMainWorldUpload(files, 15000);
    const injectedPromise = waitForMainWorldInjection(10000);
    found.el.click();

    const secondaryLabels = ['Upload from computer', 'Upload from desktop', 'Choose file'];
    let secondaryClicked = false;

    const outcome = await Promise.race([
      injectedPromise.then((ok) => (ok ? 'bridge' : 'timeout')),
      (async () => {
        const deadline = Date.now() + 9500;
        while (Date.now() < deadline) {
          checkAbort();
          const domInput = findFileInput(kind, overrides, true);
          if (domInput) {
            return { via: 'dom', el: domInput };
          }
          if (!secondaryClicked) {
            const subBtn = findButtonByText(secondaryLabels);
            if (subBtn && subBtn !== found.el) {
              secondaryClicked = true;
              subBtn.click();
            }
          }
          await sleep(250);
        }
        return null;
      })(),
    ]);

    if (outcome === 'bridge') {
      disarmMainWorldUpload();
      return;
    }
    if (outcome && outcome.via === 'dom' && outcome.el) {
      disarmMainWorldUpload();
      attachFilesToInput(outcome.el, files);
      return;
    }

    // Give bridge promise a tiny grace check in case it fired right at the boundary
    const lateBridge = await waitForMainWorldInjection(1000);
    disarmMainWorldUpload();
    if (lateBridge) return;

    throw new Error(
      `Timed out waiting for ${kind === 'video' ? 'Reels' : 'Photo'} <input type="file"> or upload bridge (URL: ${window.location.pathname}).`
    );
  }

  function findCaptionBox(overrides) {
    if (overrides?.captionSelector) {
      const custom = document.querySelector(overrides.captionSelector);
      if (custom) return custom;
    }
    const candidates = Array.from(document.querySelectorAll('[contenteditable="true"][role="textbox"], textarea'));
    for (const el of candidates) {
      if (!isVisible(el)) continue;
      const aria = (el.getAttribute('aria-label') || '').toLowerCase();
      const placeholder = (el.getAttribute('placeholder') || el.getAttribute('aria-placeholder') || '').toLowerCase();
      if (
        aria.includes('write') ||
        aria.includes('caption') ||
        aria.includes('describe') ||
        aria.includes('post') ||
        aria.includes('reel') ||
        placeholder.includes('write') ||
        placeholder.includes('describe') ||
        candidates.length === 1
      ) {
        return el;
      }
    }
    return candidates.find(isVisible) || null;
  }

  async function fillScheduleDateTime(scheduledDate, scheduledTime, overrides) {
    reportProgress(`Setting schedule date/time (${scheduledDate} ${scheduledTime})...`);

    // 1. Activate Schedule switch, radio, or button if not already active
    const scheduleSwitch = Array.from(document.querySelectorAll('[role="switch"], input[type="checkbox"]')).find((el) => {
      const label = (el.getAttribute('aria-label') || el.closest('label')?.textContent || el.parentElement?.textContent || '').toLowerCase();
      return label.includes('date and time') || label.includes('schedule');
    });

    if (scheduleSwitch) {
      const isChecked = scheduleSwitch.getAttribute('aria-checked') === 'true' || scheduleSwitch.checked === true;
      if (!isChecked) {
        scheduleSwitch.click();
        await sleep(800);
      }
    } else {
      const scheduleRadio = Array.from(document.querySelectorAll('[role="radio"], input[type="radio"], label')).find((el) => {
        if (!isVisible(el)) return false;
        const label = (el.getAttribute('aria-label') || el.textContent || '').trim().toLowerCase();
        return /^(schedule|schedule reel|schedule post|set date and time)$/.test(label) || label.startsWith('schedule');
      });

      if (scheduleRadio) {
        const isChecked = scheduleRadio.getAttribute('aria-checked') === 'true' || scheduleRadio.checked === true;
        if (!isChecked) {
          scheduleRadio.click();
          await sleep(800);
        }
      } else {
        const schedBtn = findButtonByText([
          overrides?.scheduleTabLabel || 'Schedule',
          'Set date and time',
          'Schedule post',
          'Schedule reel',
        ]);
        if (schedBtn) {
          schedBtn.click();
          await sleep(800);
        }
      }
    }

    // 2. Locate date input
    const usDate = formatUsDate(scheduledDate);
    const dateInput = await waitFor(() => {
      if (overrides?.dateInputSelector) {
        const custom = document.querySelector(overrides.dateInputSelector);
        if (custom && isVisible(custom)) return custom;
      }
      const inputs = Array.from(document.querySelectorAll('input'));
      return inputs.find((inp) => {
        if (!isVisible(inp)) return false;
        const type = (inp.type || '').toLowerCase();
        const ph = (inp.placeholder || '').toLowerCase();
        const aria = (inp.getAttribute('aria-label') || '').toLowerCase();
        const val = (inp.value || '').trim();
        return (
          type === 'date' ||
          ph.includes('mm/dd/yyyy') ||
          ph.includes('date') ||
          aria.includes('date') ||
          /^\d{1,2}\/\d{1,2}\/\d{4}$/.test(val) ||
          /^[A-Z][a-z]{2}\s+\d{1,2},\s+\d{4}$/.test(val)
        );
      });
    }, 10000, 'Schedule date input').catch(() => null);

    if (dateInput) {
      dateInput.focus();
      if ((dateInput.type || '').toLowerCase() === 'date') {
        setInputValue(dateInput, scheduledDate);
      } else {
        setInputValue(dateInput, usDate);
      }
      dateInput.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
      dateInput.dispatchEvent(new KeyboardEvent('keyup', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
      await sleep(400);
    }

    // 3. Set schedule time via MAIN-world bridge first (handles React _valueTracker, spinbuttons & keystrokes)
    const time = formatTimeParts(scheduledTime);
    const bridgeResult = await setScheduleTimeViaMainWorld(time, 8000);
    if (bridgeResult) {
      reportProgress(
        bridgeResult.ok
          ? `Schedule time updated (${time.hhmm12}, via ${bridgeResult.strategy}).`
          : `Schedule time check (${bridgeResult.strategy}): before=${JSON.stringify(bridgeResult.before)} after=${JSON.stringify(bridgeResult.after)}`
      );
      await sleep(500);
      return;
    }

    // Isolated fallback if MAIN-world bridge did not respond
    const readTimeVal = (el) => String(
      (el.value !== undefined && el.value !== '' ? el.value : null) ??
      el.getAttribute('aria-valuetext') ??
      el.getAttribute('aria-valuenow') ??
      el.textContent ??
      ''
    ).trim();

    async function typeTimePart(el, twoDigits) {
      el.scrollIntoView?.({ block: 'center' });
      el.click();
      el.focus();
      el.select?.();
      await sleep(80);

      for (const ch of twoDigits) {
        const keyCode = ch.charCodeAt(0);
        el.dispatchEvent(new KeyboardEvent('keydown', { key: ch, code: `Digit${ch}`, keyCode, which: keyCode, bubbles: true, cancelable: true }));
        el.dispatchEvent(new InputEvent('beforeinput', { data: ch, inputType: 'insertText', bubbles: true, cancelable: true }));
        try {
          document.execCommand('insertText', false, ch);
        } catch {
          // Ignore if non-editable input
        }
        el.dispatchEvent(new KeyboardEvent('keyup', { key: ch, code: `Digit${ch}`, keyCode, which: keyCode, bubbles: true }));
        await sleep(60);
      }

      const actual = readTimeVal(el).replace(/^0+/, '');
      const expected = String(twoDigits).replace(/^0+/, '');
      if (actual !== expected) {
        setInputValue(el, twoDigits);
        el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
        el.dispatchEvent(new KeyboardEvent('keyup', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
      }
    }

    async function setMeridiemPart(el, ampm) {
      const target = String(ampm || 'AM').toUpperCase();
      if (readTimeVal(el).toUpperCase().includes(target)) return;

      el.scrollIntoView?.({ block: 'center' });
      el.click();
      el.focus();
      await sleep(80);

      const ch = target === 'PM' ? 'p' : 'a';
      const keyCode = ch.toUpperCase().charCodeAt(0);
      el.dispatchEvent(new KeyboardEvent('keydown', { key: ch, code: `Key${ch.toUpperCase()}`, keyCode, which: keyCode, bubbles: true, cancelable: true }));
      el.dispatchEvent(new KeyboardEvent('keypress', { key: ch, code: `Key${ch.toUpperCase()}`, keyCode, which: keyCode, bubbles: true, cancelable: true }));
      try {
        document.execCommand('insertText', false, ch);
      } catch {
        // Ignore
      }
      el.dispatchEvent(new KeyboardEvent('keyup', { key: ch, code: `Key${ch.toUpperCase()}`, keyCode, which: keyCode, bubbles: true }));
      await sleep(120);

      if (!readTimeVal(el).toUpperCase().includes(target)) {
        el.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowUp', code: 'ArrowUp', keyCode: 38, which: 38, bubbles: true, cancelable: true }));
        el.dispatchEvent(new KeyboardEvent('keyup', { key: 'ArrowUp', code: 'ArrowUp', keyCode: 38, which: 38, bubbles: true }));
        await sleep(120);
      }

      if (!readTimeVal(el).toUpperCase().includes(target)) {
        setInputValue(el, target);
      }
    }

    const visibleInputs = Array.from(document.querySelectorAll('input, [role="spinbutton"]')).filter(isVisible);

    let hoursInput = visibleInputs.find((inp) => /hour/i.test(inp.getAttribute('aria-label') || inp.placeholder || ''));
    let minsInput = visibleInputs.find((inp) => /min/i.test(inp.getAttribute('aria-label') || inp.placeholder || ''));
    let meridiemInput = visibleInputs.find((inp) => /meridiem|am\/pm|period/i.test(inp.getAttribute('aria-label') || inp.placeholder || ''));

    // Positional fallback if Meta omits aria-labels on the 3 time spinbuttons/inputs
    if (!hoursInput || !minsInput) {
      const spinbuttons = visibleInputs.filter((inp) => inp.getAttribute('role') === 'spinbutton');
      if (spinbuttons.length >= 3) {
        [hoursInput, minsInput, meridiemInput] = spinbuttons;
      } else {
        const candidates = visibleInputs.filter((inp) => {
          if (inp === dateInput) return false;
          const val = readTimeVal(inp);
          return inp.getAttribute('inputmode') === 'numeric' || /^\d{1,2}$/.test(val) || /^(AM|PM)$/i.test(val);
        });
        const numericParts = candidates.filter((inp) => !/^(AM|PM)$/i.test(readTimeVal(inp)));
        const ampmPart = candidates.find((inp) => /^(AM|PM)$/i.test(readTimeVal(inp)));
        if (numericParts.length >= 2) {
          hoursInput = numericParts[0];
          minsInput = numericParts[1];
          if (!meridiemInput && ampmPart) meridiemInput = ampmPart;
        }
      }
    }

    if (hoursInput && minsInput) {
      await typeTimePart(hoursInput, time.h12);
      await sleep(120);
      await typeTimePart(minsInput, time.mins);
      await sleep(120);
      if (meridiemInput) {
        await setMeridiemPart(meridiemInput, time.ampm);
      } else {
        const ampmBtn = findButtonByText([time.ampm]);
        if (ampmBtn) ampmBtn.click();
      }
    } else {
      const timeInput = visibleInputs.find((inp) => {
        if (inp === dateInput) return false;
        const type = (inp.type || '').toLowerCase();
        const aria = (inp.getAttribute('aria-label') || '').toLowerCase();
        const ph = (inp.placeholder || '').toLowerCase();
        const val = readTimeVal(inp);
        return (
          type === 'time' ||
          aria.includes('time') ||
          ph.includes('time') ||
          /^\d{1,2}:\d{2}\s*(AM|PM)?$/i.test(val)
        );
      });
      if (timeInput) {
        timeInput.focus();
        setInputValue(timeInput, (timeInput.type || '').toLowerCase() === 'time' ? time.hhmm24 : time.hhmm12);
        timeInput.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
        timeInput.dispatchEvent(new KeyboardEvent('keyup', { key: 'Enter', code: 'Enter', keyCode: 13, bubbles: true }));
      }
    }
    await sleep(500);
  }

  async function waitForReviewOrSubmit(postType, pauseBeforeSubmit, overrides) {
    if (pauseBeforeSubmit) {
      updateHud({
        badge: 'Review',
        step: `Ready! Verify media, caption & date in Business Suite, click Schedule, then click "Mark Scheduled & Continue".`,
        showContinue: true,
        showCopy: Boolean(currentCaptionText),
      });
      reportProgress('Paused in Review Mode — waiting for user confirmation...');
      const outcome = await new Promise((resolve) => {
        reviewResolver = resolve;
      });
      updateHud({ showContinue: false, badge: 'Active' });
      if (!outcome?.ok) {
        throw new Error('ABORTED_BY_USER');
      }
      return 'Reviewed and confirmed by user.';
    }

    reportProgress('Clicking final Schedule button...');
    const submitBtn = await waitFor(() => findButtonByText([
      overrides?.submitButtonLabel || 'Schedule',
      postType === 'reel' ? 'Schedule Reel' : 'Schedule post',
    ]), 15000, 'final Schedule button');

    submitBtn.click();
    await sleep(3000);
    return 'Submitted Schedule click automatically.';
  }

  // ---------------- Photo / Multi-Photo Composer ----------------
  async function runPhotoComposer(post, files, settings) {
    const overrides = settings.selectorOverrides || {};
    reportProgress(`Waiting for Meta Post Composer (${files.length} photo${files.length > 1 ? 's' : ''})...`);

    // Check login redirect
    if (/login|checkpoint/i.test(window.location.href)) {
      throw new Error('Not logged into Meta Business Suite. Please log in at business.facebook.com first.');
    }

    reportProgress(`Uploading ${files.length} image file(s)...`);
    await uploadViaComposer('image', files, overrides);
    await sleep(2000);

    const fullCaption = [post.topic, post.caption, post.hashtags].filter(Boolean).join('\n\n').trim();
    currentCaptionText = fullCaption;
    if (fullCaption) {
      reportProgress('Filling post caption & hashtags...');
      const captionBox = await waitFor(() => findCaptionBox(overrides), 15000, 'post caption box');
      await typeIntoEditable(captionBox, fullCaption);
      await sleep(600);
    }

    await fillScheduleDateTime(post.scheduledDate, post.scheduledTime, overrides);
    return waitForReviewOrSubmit('photo', settings.pauseBeforeSubmit, overrides);
  }

  // ---------------- Reels Composer ----------------
  async function tryUploadReelThumbnail(thumbnailFile, overrides) {
    if (!thumbnailFile) return false;
    reportProgress(`Uploading Reel thumbnail (${thumbnailFile.name})...`);
    try {
      const thumbLabels = [
        overrides.uploadThumbnailLabel || 'Upload image',
        'Upload thumbnail',
        'Edit cover',
      ];

      const found = await waitFor(() => {
        const inp = findFileInput('image', overrides, false);
        if (inp) return { kind: 'input', el: inp };
        const btn = findButtonByText(thumbLabels);
        if (btn) return { kind: 'button', el: btn };
        return null;
      }, 15000, 'Reel thumbnail Upload image button').catch(() => null);

      if (!found) {
        reportProgress('Thumbnail input not found in UI — attach manually in Review Mode if needed.');
        return false;
      }

      found.el.scrollIntoView?.({ block: 'center' });
      await sleep(250);

      if (found.kind === 'input') {
        attachFilesToInput(found.el, [thumbnailFile]);
        await sleep(1500);
        return true;
      }

      // Click the "Upload image" tab/button with MAIN-world bridge armed
      await armMainWorldUpload([thumbnailFile], 12000);
      const firstInjectedP = waitForMainWorldInjection(4000);
      found.el.click();

      const firstOk = await Promise.race([
        firstInjectedP,
        sleep(900).then(() => false),
      ]);
      if (firstOk) {
        disarmMainWorldUpload();
        await sleep(1500);
        return true;
      }

      // Some Meta layouts switch to the "Upload image" tab panel and reveal a DOM file input or secondary Upload button
      await sleep(700);
      let imgInput = findFileInput('image', overrides, false);
      if (imgInput) {
        disarmMainWorldUpload();
        attachFilesToInput(imgInput, [thumbnailFile]);
        await sleep(1500);
        return true;
      }

      const secondaryMatches = findAllButtonsByText([
        'Upload image',
        'Upload',
        'Choose file',
      ]);
      const secondaryBtn = secondaryMatches.find((el) => el !== found.el && !found.el.contains(el));
      if (secondaryBtn) {
        secondaryBtn.scrollIntoView?.({ block: 'center' });
        await sleep(150);
        await armMainWorldUpload([thumbnailFile], 12000);
        const secondInjectedP = waitForMainWorldInjection(5000);
        secondaryBtn.click();
        const secondOk = await Promise.race([
          secondInjectedP,
          sleep(1200).then(() => false),
        ]);
        if (secondOk) {
          disarmMainWorldUpload();
          await sleep(1500);
          return true;
        }
        imgInput = findFileInput('image', overrides, false);
        if (imgInput) {
          disarmMainWorldUpload();
          attachFilesToInput(imgInput, [thumbnailFile]);
          await sleep(1500);
          return true;
        }
      }

      disarmMainWorldUpload();
      reportProgress('Thumbnail input not found in UI — attach manually in Review Mode if needed.');
      return false;
    } catch {
      disarmMainWorldUpload();
      reportProgress('Could not auto-attach Reel thumbnail — continuing.');
      return false;
    }
  }

  async function tryFillReelTags(hashtagsStr, overrides) {
    const raw = String(hashtagsStr || '').trim();
    if (!raw) return false;

    const tags = [];
    const seen = new Set();
    for (const part of raw.split(/[\n,\s]+/)) {
      const cleaned = part.replace(/^#+/, '').trim();
      if (!cleaned) continue;
      const lower = cleaned.toLowerCase();
      if (!seen.has(lower)) {
        seen.add(lower);
        tags.push(cleaned);
      }
      if (tags.length >= 15) break;
    }
    if (tags.length === 0) return false;

    reportProgress(`Filling ${tags.length} Reel tag(s)...`);
    const tagInput = await waitFor(() => {
      if (overrides?.tagsInputSelector) {
        const custom = document.querySelector(overrides.tagsInputSelector);
        if (custom && isVisible(custom)) return custom;
      }
      const candidates = Array.from(document.querySelectorAll('input, [role="textbox"]'));
      return candidates.find((el) => {
        if (!isVisible(el)) return false;
        const ph = (el.getAttribute('placeholder') || el.getAttribute('aria-placeholder') || '').toLowerCase();
        const aria = (el.getAttribute('aria-label') || '').toLowerCase();
        return /relevant keywords|add.*tags|keywords/i.test(ph) || /relevant keywords|add.*tags|keywords/i.test(aria);
      }) || null;
    }, 8000, 'Reel tags input').catch(() => null);

    if (!tagInput) {
      reportProgress('Reel Tags input not found — continuing.');
      return false;
    }

    tagInput.scrollIntoView?.({ block: 'center' });
    await sleep(250);

    for (const tag of tags) {
      checkAbort();
      await typeIntoEditable(tagInput, tag);
      await sleep(120);
      const enterOpts = {
        key: 'Enter',
        code: 'Enter',
        keyCode: 13,
        which: 13,
        bubbles: true,
        cancelable: true,
      };
      tagInput.dispatchEvent(new KeyboardEvent('keydown', enterOpts));
      tagInput.dispatchEvent(new KeyboardEvent('keypress', enterOpts));
      tagInput.dispatchEvent(new KeyboardEvent('keyup', enterOpts));
      await sleep(200);
    }
    return true;
  }

  function findClosedCaptionsCard() {
    const candidates = Array.from(document.querySelectorAll('div, section')).filter((node) => {
      if (!isVisible(node)) return false;
      const text = (node.textContent || '').trim();
      if (!/closed captions/i.test(text) || text.length > 260) return false;
      return Boolean(findButtonByText(['Settings', 'Edit', 'Manage'], node));
    });
    candidates.sort((a, b) => (a.textContent || '').length - (b.textContent || '').length);
    return candidates[0] || null;
  }

  async function formatSubtitleFileForMeta(subtitleFile, preferredLocale = 'auto') {
    const originalName = subtitleFile.name || 'subtitles.srt';
    if (/^.+\.[a-z]{2,3}_[A-Z]{2}\.(srt|vtt)$/i.test(originalName)) {
      return subtitleFile;
    }

    let locale = '';
    const pref = String(preferredLocale || 'auto').trim();
    if (pref && pref.toLowerCase() !== 'auto' && /^[a-z]{2,3}_[A-Z]{2}$/.test(pref)) {
      locale = pref;
    } else {
      let sampleText = '';
      try {
        sampleText = await subtitleFile.text();
      } catch {
        sampleText = '';
      }
      if (/[\u1780-\u17FF]/.test(sampleText)) {
        locale = 'km_KH';
      } else if (/[\u0E00-\u0E7F]/.test(sampleText)) {
        locale = 'th_TH';
      } else {
        locale = 'en_US';
      }
    }

    const dotIdx = originalName.lastIndexOf('.');
    const rawStem = dotIdx > 0 ? originalName.slice(0, dotIdx) : originalName;
    const ext = dotIdx > 0 ? originalName.slice(dotIdx + 1).toLowerCase() : 'srt';
    const safeStem = rawStem.replace(/\.[a-z]{2,3}_[A-Z]{2}$/i, '').replace(/[^\w\-]+/g, '_') || 'captions';
    const normalizedName = `${safeStem}.${locale}.${ext === 'vtt' ? 'vtt' : 'srt'}`;

    return new File([subtitleFile], normalizedName, {
      type: subtitleFile.type || 'text/plain',
      lastModified: subtitleFile.lastModified || Date.now(),
    });
  }

  async function tryUploadReelSubtitle(rawSubtitleFile, overrides, subtitleLocale = 'auto') {
    if (!rawSubtitleFile) return false;
    const subtitleFile = await formatSubtitleFileForMeta(rawSubtitleFile, subtitleLocale);
    reportProgress(`Uploading Reel subtitle (${subtitleFile.name})...`);
    try {
      let subInput = findFileInput('subtitle', overrides, false);
      if (subInput) {
        attachFilesToInput(subInput, [subtitleFile]);
        await sleep(1500);
        return true;
      }

      // Open Closed captions -> Settings modal (or fallback Captions/CC tab)
      let openedModal = false;
      const ccCard = findClosedCaptionsCard();
      if (ccCard) {
        ccCard.scrollIntoView?.({ block: 'center' });
        await sleep(200);
        const checkbox = ccCard.querySelector('input[type="checkbox"], [role="checkbox"]');
        if (checkbox) {
          const isChecked = checkbox.getAttribute('aria-checked') === 'true' || checkbox.checked === true;
          if (!isChecked) {
            checkbox.click();
            await sleep(500);
          }
        }
        const settingsBtn = findButtonByText(['Settings', 'Edit', 'Manage'], ccCard);
        if (settingsBtn) {
          settingsBtn.click();
          openedModal = true;
          await sleep(1000);
        }
      } else {
        const captionsBtn = findButtonByText([
          overrides.captionsTabLabel || 'Captions',
          'Subtitles',
          'CC',
        ]);
        if (captionsBtn) {
          captionsBtn.scrollIntoView?.({ block: 'center' });
          captionsBtn.click();
          await sleep(900);
        }
      }

      const scope = document.querySelector('[role="dialog"]') || document;
      subInput = findFileInput('subtitle', overrides, false) ||
        (openedModal ? scope.querySelector('input[type="file"]') : null);

      let uploaded = false;
      if (subInput) {
        attachFilesToInput(subInput, [subtitleFile]);
        await sleep(1500);
        uploaded = true;
      } else {
        const uploadPatterns = [
          overrides.uploadSubtitleLabel || 'Upload SRT',
          'Upload .srt',
          'Upload file',
          'Upload captions',
          'Upload',
          'Choose file',
        ];
        const firstBtn = findButtonByText(uploadPatterns, scope);
        if (firstBtn) {
          firstBtn.scrollIntoView?.({ block: 'center' });
          await sleep(150);
          await armMainWorldUpload([subtitleFile], 12000);
          const firstInjectedP = waitForMainWorldInjection(4000);
          firstBtn.click();

          const firstOk = await Promise.race([
            firstInjectedP,
            sleep(900).then(() => false),
          ]);
          if (firstOk) {
            disarmMainWorldUpload();
            await sleep(1500);
            uploaded = true;
          } else {
            await sleep(600);
            const activeScope = document.querySelector('[role="dialog"]') || scope;
            subInput = findFileInput('subtitle', overrides, false) ||
              (openedModal ? activeScope.querySelector('input[type="file"]') : null);

            if (subInput) {
              disarmMainWorldUpload();
              attachFilesToInput(subInput, [subtitleFile]);
              await sleep(1500);
              uploaded = true;
            } else {
              const secondaryMatches = findAllButtonsByText(
                ['Upload SRT', 'Upload .srt', 'Upload file', 'Upload', 'Choose file'],
                activeScope
              );
              const secondBtn = secondaryMatches.find((el) => el !== firstBtn && !firstBtn.contains(el));
              if (secondBtn) {
                secondBtn.scrollIntoView?.({ block: 'center' });
                await sleep(150);
                await armMainWorldUpload([subtitleFile], 12000);
                const secondInjectedP = waitForMainWorldInjection(5000);
                secondBtn.click();
                const secondOk = await Promise.race([
                  secondInjectedP,
                  sleep(1200).then(() => false),
                ]);
                if (secondOk) {
                  disarmMainWorldUpload();
                  await sleep(1500);
                  uploaded = true;
                } else {
                  subInput = findFileInput('subtitle', overrides, false) ||
                    (openedModal ? activeScope.querySelector('input[type="file"]') : null);
                  if (subInput) {
                    disarmMainWorldUpload();
                    attachFilesToInput(subInput, [subtitleFile]);
                    await sleep(1500);
                    uploaded = true;
                  }
                }
              }
            }
          }
        }
        disarmMainWorldUpload();
      }

      if (uploaded) {
        const dialog = document.querySelector('[role="dialog"]');
        if (dialog) {
          await sleep(1200);
          const saveBtn = findButtonByText(['Save', 'Done', 'Apply'], dialog);
          if (saveBtn) {
            saveBtn.click();
            await sleep(800);
          }
        }
        return true;
      }

      reportProgress('Subtitle input not found in UI — attach manually in Review Mode if needed.');
      return false;
    } catch {
      disarmMainWorldUpload();
      reportProgress('Could not auto-attach Reel subtitle — continuing.');
      return false;
    }
  }

  function findSwitchInSection(titlePattern) {
    const candidates = Array.from(document.querySelectorAll('div, section, label'));
    const matchingContainers = candidates.filter((node) => {
      if (!isVisible(node)) return false;
      const text = (node.textContent || '').trim();
      if (!titlePattern.test(text) || text.length > 180) return false;
      return Boolean(node.querySelector('[role="switch"], input[type="checkbox"]'));
    });
    // Pick the smallest (innermost) container that holds both the label and the switch
    matchingContainers.sort((a, b) => (a.textContent || '').length - (b.textContent || '').length);
    const container = matchingContainers[0];
    if (!container) return null;
    return {
      container,
      toggle: container.querySelector('[role="switch"], input[type="checkbox"]'),
    };
  }

  async function tryConfigurePlaylist(playlistName) {
    const target = String(playlistName || '').trim();
    if (!target) return false;

    reportProgress(`Setting Reel playlist ("${target}")...`);
    const found = findSwitchInSection(/add to playlist/i);
    if (!found?.toggle) {
      reportProgress('Add to playlist toggle not found — continuing.');
      return false;
    }

    found.toggle.scrollIntoView?.({ block: 'center' });
    await sleep(200);
    const isChecked = found.toggle.getAttribute('aria-checked') === 'true' || found.toggle.checked === true;
    if (!isChecked) {
      found.toggle.click();
      await sleep(900);
    }

    const trigger = findButtonByText([
      'Choose a playlist',
      'Select playlist',
      'Select a playlist',
      'Choose playlist',
    ]) || found.container.parentElement?.querySelector('[aria-haspopup="listbox"], [role="combobox"]');

    if (trigger) {
      trigger.click();
      await sleep(600);
    }

    const lowerTarget = target.toLowerCase();
    const options = Array.from(
      document.querySelectorAll('[role="option"], [role="menuitem"], [role="radio"], [role="checkbox"], button, [role="button"], label, span')
    ).filter(isVisible);

    const exact = options.find((el) => (el.textContent || '').trim().toLowerCase() === lowerTarget);
    const partial = exact || options.find((el) => {
      const txt = (el.textContent || '').trim().toLowerCase();
      return txt.length > 0 && txt.length < 120 && txt.includes(lowerTarget);
    });

    if (partial) {
      partial.click();
      await sleep(500);
      return true;
    }

    reportProgress(`Playlist "${target}" not found in dropdown — select manually in Review Mode.`);
    return false;
  }

  async function tryConfigureShareToStory(shareToStory) {
    const found = findSwitchInSection(/facebook story/i);
    if (!found?.toggle) return false;

    const isChecked = found.toggle.getAttribute('aria-checked') === 'true' || found.toggle.checked === true;
    const desired = Boolean(shareToStory);
    if (isChecked !== desired) {
      reportProgress(`${desired ? 'Enabling' : 'Disabling'} Share to Facebook story...`);
      found.toggle.scrollIntoView?.({ block: 'center' });
      await sleep(150);
      found.toggle.click();
      await sleep(400);
    }
    return true;
  }

  async function runReelComposer(post, files, settings) {
    const overrides = settings.selectorOverrides || {};
    const uploadTimeoutMs = (Number(settings.uploadTimeoutSec) || 180) * 1000;
    const thumbnailFile = post.thumbnailMediaId ? receivedMedia.get(post.thumbnailMediaId)?.file : null;
    const subtitleFile = post.subtitleMediaId ? receivedMedia.get(post.subtitleMediaId)?.file : null;

    if (/login|checkpoint/i.test(window.location.href)) {
      throw new Error('Not logged into Meta Business Suite. Please log in at business.facebook.com first.');
    }

    reportProgress(`Attaching Reel video (${files[0].name})...`);
    await uploadViaComposer('video', [files[0]], overrides);
    await sleep(2500);

    const fullCaption = [post.topic, post.caption, post.hashtags].filter(Boolean).join('\n\n').trim();
    currentCaptionText = fullCaption;
    if (fullCaption) {
      reportProgress('Filling Reel description & hashtags...');
      const captionBox = await waitFor(() => findCaptionBox(overrides), 20000, 'Reel description box').catch(() => null);
      if (captionBox) {
        await typeIntoEditable(captionBox, fullCaption);
        await sleep(600);
      }
    }

    if (thumbnailFile) {
      await tryUploadReelThumbnail(thumbnailFile, overrides);
    }

    if (post.hashtags) {
      await tryFillReelTags(post.hashtags, overrides);
    }

    // Advance through Meta Reels wizard steps ("Next") until Schedule option appears
    reportProgress('Waiting for Reel video upload/processing...');
    let subtitleUploaded = false;
    const maxSteps = 3;
    for (let step = 0; step < maxSteps; step += 1) {
      checkAbort();
      if (subtitleFile && !subtitleUploaded) {
        subtitleUploaded = await tryUploadReelSubtitle(subtitleFile, overrides, settings.subtitleLocale);
      }
      const alreadyAtShare = findButtonByText(['Schedule', 'Schedule Reel']);
      if (alreadyAtShare) break;

      const nextBtn = await waitFor(() => findButtonByText(['Next']), Math.min(uploadTimeoutMs, 60000)).catch(() => null);
      if (!nextBtn) break;
      reportProgress(`Advancing Reels step (${step + 1})...`);
      nextBtn.click();
      await sleep(1800);
    }

    if (subtitleFile && !subtitleUploaded) {
      await tryUploadReelSubtitle(subtitleFile, overrides, settings.subtitleLocale);
    }

    await fillScheduleDateTime(post.scheduledDate, post.scheduledTime, overrides);
    if (post.playlistName) {
      await tryConfigurePlaylist(post.playlistName);
    }
    await tryConfigureShareToStory(post.shareToStory);
    return waitForReviewOrSubmit('reel', settings.pauseBeforeSubmit, overrides);
  }

  // ---------------- Message Handling ----------------
  function base64ToUint8(base64) {
    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) {
      bytes[i] = binary.charCodeAt(i);
    }
    return bytes;
  }

  chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (!message || !message.type) return false;

    if (message.type === 'PING') {
      sendResponse({ ok: true });
      return false;
    }

    if (message.type === 'ABORT_AUTOMATION') {
      abortRequested = true;
      if (reviewResolver) {
        reviewResolver({ ok: false, aborted: true });
        reviewResolver = null;
      }
      updateHud({ step: 'Stopped by user.', badge: 'Stopped', showContinue: false, showCopy: false });
      removeHudLater(2500);
      sendResponse({ ok: true });
      return false;
    }

    if (message.type === 'MEDIA_TRANSFER_INIT') {
      receivedMedia.set(message.mediaId, {
        name: message.name,
        mimeType: message.mimeType,
        size: message.size,
        totalChunks: message.totalChunks,
        chunks: new Array(message.totalChunks),
        file: null,
      });
      sendResponse({ ok: true });
      return false;
    }

    if (message.type === 'MEDIA_TRANSFER_CHUNK') {
      const entry = receivedMedia.get(message.mediaId);
      if (entry) {
        entry.chunks[message.chunkIndex] = base64ToUint8(message.data);
      }
      sendResponse({ ok: true });
      return false;
    }

    if (message.type === 'MEDIA_TRANSFER_DONE') {
      const entry = receivedMedia.get(message.mediaId);
      if (entry) {
        const blob = new Blob(entry.chunks, { type: entry.mimeType });
        entry.file = new File([blob], entry.name, { type: entry.mimeType });
        entry.chunks = [];
      }
      sendResponse({ ok: true });
      return false;
    }

    if (message.type === 'EXECUTE_SCHEDULE_POST') {
      abortRequested = false;
      currentCaptionText = '';
      const { post, settings } = message;
      const files = (post.mediaIds || [])
        .map((id) => receivedMedia.get(id)?.file)
        .filter(Boolean);

      updateHud({
        target: `${post.type === 'reel' ? 'Reel' : 'Multi-Photo'} • ${post.scheduledDate} ${post.scheduledTime}`,
        step: 'Starting composer automation...',
        badge: 'Active',
        showContinue: false,
        showCopy: false,
      });

      (async () => {
        try {
          if (files.length === 0) {
            throw new Error('No transferred media files found in composer tab.');
          }
          const note = post.type === 'reel'
            ? await runReelComposer(post, files, settings)
            : await runPhotoComposer(post, files, settings);

          // Clear media cache after use
          for (const id of post.mediaIds || []) {
            receivedMedia.delete(id);
          }
          if (post.thumbnailMediaId) receivedMedia.delete(post.thumbnailMediaId);
          if (post.subtitleMediaId) receivedMedia.delete(post.subtitleMediaId);

          updateHud({ badge: 'Done', step: note, showContinue: false, showCopy: false });
          removeHudLater(4000);
          sendResponse({ ok: true, note });
        } catch (err) {
          const msg = err?.message || String(err);
          updateHud({ badge: 'Error', step: msg, showContinue: false, showCopy: false });
          removeHudLater(6000);
          sendResponse({ ok: false, error: msg });
        }
      })();
      return true;
    }

    return false;
  });
})();
