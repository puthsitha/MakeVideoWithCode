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

  function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  function isVisible(el) {
    if (!el) return false;
    const style = window.getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') {
      return false;
    }
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  }

  function readTimeVal(el) {
    if (!el) return '';
    if (typeof el.value === 'string' && el.value.trim() !== '') {
      return el.value.trim();
    }
    const ariaText = el.getAttribute('aria-valuetext');
    if (ariaText && ariaText.trim() !== '') return ariaText.trim();
    const ariaNow = el.getAttribute('aria-valuenow');
    if (ariaNow && ariaNow.trim() !== '') return ariaNow.trim();
    return (el.textContent || '').trim();
  }

  function setReactNativeValue(el, value) {
    if (!el) return;
    el.focus();
    const tracker = el._valueTracker;
    if (tracker && typeof tracker.setValue === 'function') {
      tracker.setValue('__fb_sched_reset__');
    }
    if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
      const proto = el.tagName === 'TEXTAREA'
        ? window.HTMLTextAreaElement.prototype
        : window.HTMLInputElement.prototype;
      const desc = Object.getOwnPropertyDescriptor(proto, 'value');
      if (desc && desc.set) {
        desc.set.call(el, value);
      } else {
        el.value = value;
      }
      el.dispatchEvent(new InputEvent('input', { bubbles: true, cancelable: true, data: value, inputType: 'insertText' }));
      el.dispatchEvent(new Event('change', { bubbles: true }));
      el.dispatchEvent(new Event('blur', { bubbles: true }));
    } else if (el.isContentEditable) {
      el.textContent = value;
      el.dispatchEvent(new InputEvent('input', { bubbles: true, data: value, inputType: 'insertText' }));
    }
  }

  function dispatchKey(el, key, code, keyCode) {
    const opts = { key, code, keyCode, which: keyCode, bubbles: true, cancelable: true };
    el.dispatchEvent(new KeyboardEvent('keydown', opts));
    el.dispatchEvent(new KeyboardEvent('keypress', opts));
    el.dispatchEvent(new KeyboardEvent('keyup', opts));
  }

  async function typeCharacters(el, text) {
    el.scrollIntoView?.({ block: 'center' });
    el.click();
    el.focus();
    el.select?.();
    await sleep(60);
    for (const ch of text) {
      const upper = ch.toUpperCase();
      const keyCode = upper.charCodeAt(0);
      const code = /\d/.test(ch) ? `Digit${ch}` : `Key${upper}`;
      el.dispatchEvent(new KeyboardEvent('keydown', { key: ch, code, keyCode, which: keyCode, bubbles: true, cancelable: true }));
      el.dispatchEvent(new InputEvent('beforeinput', { data: ch, inputType: 'insertText', bubbles: true, cancelable: true }));
      try {
        document.execCommand('insertText', false, ch);
      } catch {
        // Ignore if not supported on element
      }
      el.dispatchEvent(new KeyboardEvent('keyup', { key: ch, code, keyCode, which: keyCode, bubbles: true }));
      await sleep(50);
    }
  }

  async function stepNumericSpinbutton(el, targetNum, modulus, minVal) {
    const parseNum = (raw) => {
      const n = Number.parseInt(String(raw || '').replace(/\D+/g, ''), 10);
      return Number.isNaN(n) ? null : n;
    };
    const current = parseNum(readTimeVal(el));
    if (current === null) return false;
    if (current === targetNum) return true;

    const toZeroBased = (v) => (v - minVal + modulus) % modulus;
    const curZ = toZeroBased(current);
    const tgtZ = toZeroBased(targetNum);
    const upSteps = (tgtZ - curZ + modulus) % modulus;
    const downSteps = (curZ - tgtZ + modulus) % modulus;
    const useUp = upSteps <= downSteps;
    const steps = Math.min(upSteps, downSteps);
    const key = useUp ? 'ArrowUp' : 'ArrowDown';
    const code = key;
    const keyCode = useUp ? 38 : 40;

    el.scrollIntoView?.({ block: 'center' });
    el.click();
    el.focus();
    await sleep(50);

    // Probe 1 step first to verify responsiveness
    dispatchKey(el, key, code, keyCode);
    await sleep(50);
    const afterOne = parseNum(readTimeVal(el));
    if (afterOne === current) {
      return false;
    }
    if (afterOne === targetNum) return true;

    for (let i = 1; i < steps; i += 1) {
      dispatchKey(el, key, code, keyCode);
      await sleep(30);
    }
    await sleep(80);
    return parseNum(readTimeVal(el)) === targetNum;
  }

  function findScheduleScopeAndInputs() {
    const allInputs = Array.from(document.querySelectorAll('input')).filter(isVisible);
    const dateInput = allInputs.find((inp) => {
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
    }) || null;

    let scope = document;
    if (dateInput) {
      let node = dateInput.parentElement;
      for (let depth = 0; depth < 6 && node; depth += 1) {
        const controls = Array.from(
          node.querySelectorAll('input, [role="spinbutton"], [contenteditable="true"]')
        ).filter((el) => isVisible(el) && el !== dateInput);
        if (controls.length >= 1) {
          const text = node.textContent || '';
          if (controls.length >= 2 || /asia\/|am|pm|\d{1,2}:\d{2}/i.test(text)) {
            scope = node;
            break;
          }
        }
        node = node.parentElement;
      }
    }

    const controls = Array.from(
      scope.querySelectorAll('input, [role="spinbutton"], [contenteditable="true"]')
    ).filter((el) => isVisible(el) && el !== dateInput);

    let hoursEl = controls.find((el) => /hour/i.test(el.getAttribute('aria-label') || el.placeholder || ''));
    let minsEl = controls.find((el) => /min/i.test(el.getAttribute('aria-label') || el.placeholder || ''));
    let meridiemEl = controls.find((el) => /meridiem|am\/pm|period/i.test(el.getAttribute('aria-label') || el.placeholder || ''));

    if (!hoursEl || !minsEl) {
      const spinbuttons = controls.filter((el) => el.getAttribute('role') === 'spinbutton');
      if (spinbuttons.length >= 3) {
        [hoursEl, minsEl, meridiemEl] = spinbuttons;
      } else {
        const numericParts = controls.filter((el) => {
          const val = readTimeVal(el);
          return (el.getAttribute('inputmode') === 'numeric' || /^\d{1,2}$/.test(val)) && !/^(AM|PM)$/i.test(val);
        });
        const ampmPart = controls.find((el) => /^(AM|PM)$/i.test(readTimeVal(el)));
        if (numericParts.length >= 2) {
          hoursEl = numericParts[0];
          minsEl = numericParts[1];
          if (!meridiemEl && ampmPart) meridiemEl = ampmPart;
        }
      }
    }

    const singleTimeEl = (!hoursEl || !minsEl)
      ? controls.find((el) => {
          const type = (el.type || '').toLowerCase();
          const aria = (el.getAttribute('aria-label') || '').toLowerCase();
          const ph = (el.placeholder || '').toLowerCase();
          const val = readTimeVal(el);
          return (
            type === 'time' ||
            aria.includes('time') ||
            ph.includes('time') ||
            /^\d{1,2}:\d{2}\s*(AM|PM)?$/i.test(val)
          );
        }) || null
      : null;

    return { dateInput, hoursEl, minsEl, meridiemEl, singleTimeEl };
  }

  async function setScheduleTimeInMainWorld(payload) {
    const { h12, mins, ampm, hhmm12, hhmm24 } = payload;
    const { hoursEl, minsEl, meridiemEl, singleTimeEl } = findScheduleScopeAndInputs();
    const targetH = Number.parseInt(h12, 10) || 12;
    const targetM = Number.parseInt(mins, 10) || 0;
    const targetAmpm = String(ampm || 'PM').toUpperCase();

    const snapshot = () => ({
      hours: readTimeVal(hoursEl),
      mins: readTimeVal(minsEl),
      meridiem: readTimeVal(meridiemEl),
      single: readTimeVal(singleTimeEl),
    });

    const before = snapshot();
    const isMatched = () => {
      if (hoursEl && minsEl) {
        const hNow = Number.parseInt(readTimeVal(hoursEl).replace(/\D+/g, ''), 10);
        const mNow = Number.parseInt(readTimeVal(minsEl).replace(/\D+/g, ''), 10);
        const pNow = meridiemEl ? readTimeVal(meridiemEl).toUpperCase().includes(targetAmpm) : true;
        return hNow === targetH && mNow === targetM && pNow;
      }
      if (singleTimeEl) {
        const sNow = readTimeVal(singleTimeEl).toUpperCase();
        return sNow.includes(hhmm12.toUpperCase()) || sNow.includes(hhmm24);
      }
      return false;
    };

    if (!hoursEl && !minsEl && !singleTimeEl) {
      return { ok: false, strategy: 'none', before, after: before, detail: 'No visible schedule time controls found' };
    }

    if (isMatched()) {
      return { ok: true, strategy: 'already_set', before, after: before, detail: 'Time already matches target' };
    }

    // Strategy 1: React _valueTracker reset + native setter
    if (hoursEl && minsEl) {
      setReactNativeValue(hoursEl, String(h12).padStart(2, '0'));
      await sleep(80);
      setReactNativeValue(minsEl, String(mins).padStart(2, '0'));
      await sleep(80);
      if (meridiemEl) {
        setReactNativeValue(meridiemEl, targetAmpm);
        await sleep(80);
      }
      if (isMatched()) {
        return { ok: true, strategy: 'tracker_setter', before, after: snapshot() };
      }
    } else if (singleTimeEl) {
      const targetStr = (singleTimeEl.type || '').toLowerCase() === 'time' ? hhmm24 : hhmm12;
      setReactNativeValue(singleTimeEl, targetStr);
      dispatchKey(singleTimeEl, 'Enter', 'Enter', 13);
      await sleep(120);
      if (isMatched()) {
        return { ok: true, strategy: 'tracker_setter', before, after: snapshot() };
      }
    }

    // Strategy 2: Real digit & letter keystrokes
    if (hoursEl && minsEl) {
      await typeCharacters(hoursEl, String(h12).padStart(2, '0'));
      await sleep(100);
      await typeCharacters(minsEl, String(mins).padStart(2, '0'));
      await sleep(100);
      if (meridiemEl && !readTimeVal(meridiemEl).toUpperCase().includes(targetAmpm)) {
        await typeCharacters(meridiemEl, targetAmpm === 'PM' ? 'p' : 'a');
        await sleep(100);
      }
      if (isMatched()) {
        return { ok: true, strategy: 'keystrokes', before, after: snapshot() };
      }
    } else if (singleTimeEl) {
      await typeCharacters(singleTimeEl, hhmm12);
      dispatchKey(singleTimeEl, 'Enter', 'Enter', 13);
      await sleep(120);
      if (isMatched()) {
        return { ok: true, strategy: 'keystrokes', before, after: snapshot() };
      }
    }

    // Strategy 3: ARIA spinbutton ArrowUp / ArrowDown stepping
    if (hoursEl && minsEl) {
      await stepNumericSpinbutton(hoursEl, targetH, 12, 1);
      await sleep(80);
      await stepNumericSpinbutton(minsEl, targetM, 60, 0);
      await sleep(80);
      if (meridiemEl && !readTimeVal(meridiemEl).toUpperCase().includes(targetAmpm)) {
        meridiemEl.click();
        meridiemEl.focus();
        await sleep(50);
        dispatchKey(meridiemEl, 'ArrowUp', 'ArrowUp', 38);
        await sleep(100);
      }
      if (isMatched()) {
        return { ok: true, strategy: 'spinbutton_arrows', before, after: snapshot() };
      }
    } else if (singleTimeEl) {
      // Strategy 4: Dropdown listbox fallback for single time picker
      singleTimeEl.click();
      await sleep(300);
      const options = Array.from(document.querySelectorAll('[role="option"], [role="menuitem"]')).filter(isVisible);
      const matchOpt = options.find((opt) => {
        const txt = (opt.textContent || '').trim().toUpperCase();
        return txt === hhmm12.toUpperCase() || txt.includes(hhmm12.toUpperCase());
      });
      if (matchOpt) {
        matchOpt.click();
        await sleep(200);
        if (isMatched()) {
          return { ok: true, strategy: 'listbox_option', before, after: snapshot() };
        }
      }
    }

    const after = snapshot();
    return {
      ok: isMatched(),
      strategy: 'exhausted',
      before,
      after,
      detail: 'Time controls did not match target after all strategies',
    };
  }

  window.addEventListener('message', (event) => {
    if (event.source !== window) return;
    const data = event.data;
    if (!data || data.source !== 'fb-sched-isolated') return;

    if (data.type === 'SET_SCHEDULE_TIME') {
      setScheduleTimeInMainWorld(data.payload || {}).then((result) => {
        window.postMessage(
          {
            source: 'fb-sched-main',
            type: 'SET_SCHEDULE_TIME_RESULT',
            requestId: data.requestId || null,
            ...result,
          },
          '*'
        );
      });
      return;
    }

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
