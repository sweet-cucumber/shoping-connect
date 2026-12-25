(function () {
  'use strict';

  var $ = function (sel) { return document.querySelector(sel); };

  var els = {
    script: $('#script'),
    duration: $('#duration'),
    maxChars: $('#maxChars'),
    splitMode: $('#splitMode'),
    generate: $('#generate'),
    sample: $('#sample'),
    clear: $('#clear'),
    message: $('#message'),
    timeline: $('#timeline'),
    timelineEmpty: $('#timeline-empty'),
    addCue: $('#addCue'),
    reflow: $('#reflow'),
    previewCaption: $('#preview-caption'),
    previewTime: $('#preview-time'),
    play: $('#play'),
    scrub: $('#scrub'),
    download: $('#download'),
    copy: $('#copy'),
    exportNote: $('#export-note')
  };

  var cues = [];
  var nextId = 1;
  var totalMs = 30000;
  var playing = false;
  var rafId = null;
  var playStartStamp = 0;
  var playStartPos = 0;

  var SAMPLE = [
    'Here is the one trick that makes your Shorts subtitles look professional.',
    'Most people write long sentences that nobody can read in three seconds.',
    'Break your script into short captions instead.',
    'Set the total duration, hit generate, and download the SRT file.'
  ].join('\n');

  /* ---------- time helpers ---------- */

  function toMs(value) {
    var s = String(value == null ? '' : value).trim();
    if (!s) return NaN;
    if (/^\d+(\.\d+)?$/.test(s)) return Math.round(parseFloat(s) * 1000);
    var m = s.match(/^(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?$/);
    if (!m) return NaN;
    var h = m[1] ? parseInt(m[1], 10) : 0;
    var mi = parseInt(m[2], 10);
    var sec = parseInt(m[3], 10);
    if (mi >= 60 || sec >= 60) return NaN;
    var frac = m[4] ? parseInt((m[4] + '000').slice(0, 3), 10) : 0;
    return ((h * 3600 + mi * 60 + sec) * 1000) + frac;
  }

  function fmtTime(ms) {
    if (!isFinite(ms) || ms < 0) ms = 0;
    ms = Math.round(ms);
    var h = Math.floor(ms / 3600000);
    var m = Math.floor((ms % 3600000) / 60000);
    var s = Math.floor((ms % 60000) / 1000);
    var r = ms % 1000;
    return pad(h, 2) + ':' + pad(m, 2) + ':' + pad(s, 2) + ',' + pad(r, 3);
  }

  function fmtShort(ms) {
    if (!isFinite(ms) || ms < 0) ms = 0;
    var s = Math.floor(ms / 1000);
    var d = Math.floor((ms % 1000) / 100);
    return pad(Math.floor(s / 60), 2) + ':' + pad(s % 60, 2) + '.' + d;
  }

  function pad(n, w) {
    var str = String(n);
    while (str.length < w) str = '0' + str;
    return str;
  }

  /* ---------- text helpers ---------- */

  function visibleLen(text) {
    var count = 0;
    var chars = Array.from(String(text || ''));
    for (var i = 0; i < chars.length; i++) {
      if (!/\s/.test(chars[i])) count++;
    }
    return count;
  }

  function splitSentences(text) {
    var out = [];
    var lines = String(text || '').split(/\r?\n/);
    for (var li = 0; li < lines.length; li++) {
      var line = lines[li].trim();
      if (!line) continue;
      var parts = line.match(/[^.!?。！？]+(?:[.!?。！？]+["'\u201d\u2019)\]]*)?/g) || [line];
      for (var i = 0; i < parts.length; i++) {
        var p = parts[i].trim();
        if (p) out.push(p);
      }
    }
    return out;
  }

  function splitLong(piece, maxChars) {
    var words = piece.split(/\s+/).filter(Boolean);
    var chunks = [];
    var cur = '';

    function push() {
      if (cur.trim()) chunks.push(cur.trim());
      cur = '';
    }

    for (var i = 0; i < words.length; i++) {
      var w = words[i];
      if (visibleLen(w) > maxChars) {
        push();
        var chars = Array.from(w);
        var buf = '';
        for (var j = 0; j < chars.length; j++) {
          if (visibleLen(buf + chars[j]) > maxChars && buf) {
            chunks.push(buf);
            buf = '';
          }
          buf += chars[j];
        }
        cur = buf;
      } else if (visibleLen(cur ? cur + ' ' + w : w) <= maxChars) {
        cur = cur ? cur + ' ' + w : w;
      } else {
        push();
        cur = w;
      }
    }
    push();
    return chunks;
  }

  function splitToCaptions(text, maxChars, mode) {
    var units;
    if (mode === 'line') {
      units = text.split(/\r?\n/).map(function (s) { return s.trim(); }).filter(Boolean);
    } else {
      units = splitSentences(text);
    }

    var captions = [];
    for (var u = 0; u < units.length; u++) {
      var unit = units[u];
      if (visibleLen(unit) <= maxChars) {
        captions.push(unit);
        continue;
      }

      var clauses = unit.split(/(?<=[,，、;；:：])\s*/).map(function (s) { return s.trim(); }).filter(Boolean);
      var cur = '';
      for (var c = 0; c < clauses.length; c++) {
        var clause = clauses[c];
        if (visibleLen(clause) > maxChars) {
          if (cur) { captions.push(cur); cur = ''; }
          var pieces = splitLong(clause, maxChars);
          for (var p = 0; p < pieces.length; p++) captions.push(pieces[p]);
        } else if (visibleLen(cur ? cur + ' ' + clause : clause) <= maxChars) {
          cur = cur ? cur + ' ' + clause : clause;
        } else {
          if (cur) captions.push(cur);
          cur = clause;
        }
      }
      if (cur) captions.push(cur);
    }
    return captions;
  }

  function distributeTimings(texts, durationMs) {
    var weights = texts.map(function (t) { return Math.max(1, visibleLen(t) + 1); });
    var sum = weights.reduce(function (a, b) { return a + b; }, 0) || 1;
    var result = [];
    var acc = 0;
    var prev = 0;

    for (var i = 0; i < texts.length; i++) {
      acc += weights[i];
      var end = (i === texts.length - 1) ? durationMs : Math.round(durationMs * acc / sum);
      if (end <= prev) end = prev + 1;
      result.push({ id: nextId++, startMs: prev, endMs: end, text: texts[i] });
      prev = end;
    }
    return result;
  }

  /* ---------- validation ---------- */

  function checkCue(cue, index) {
    var err = '';
    var warn = '';
    if (!cue.text.trim()) {
      err = 'Caption text is empty.';
    } else if (!isFinite(cue.startMs) || !isFinite(cue.endMs)) {
      err = 'Invalid time — use HH:MM:SS,mmm.';
    } else if (cue.endMs <= cue.startMs) {
      err = 'End time must be after start time.';
    } else if (index > 0 && cue.startMs < cues[index - 1].endMs) {
      err = 'Overlaps the previous caption.';
    }

    if (!err && isFinite(cue.startMs) && isFinite(cue.endMs) && cue.endMs > cue.startMs) {
      var durSec = (cue.endMs - cue.startMs) / 1000;
      var cps = visibleLen(cue.text) / durSec;
      var maxChars = parseInt(els.maxChars.value, 10) || 18;
      if (cue.endMs - cue.startMs < 300) {
        warn = 'Very short — may flash too fast.';
      } else if (visibleLen(cue.text) > maxChars) {
        warn = 'Longer than the max characters per caption.';
      } else if (cps > 9) {
        warn = 'Too fast to read comfortably.';
      }
    }

    cue.err = err;
    cue.warn = warn;
    return !err;
  }

  function validateAll() {
    var ok = true;
    for (var i = 0; i < cues.length; i++) {
      if (!checkCue(cues[i], i)) ok = false;
    }
    return ok;
  }

  /* ---------- rendering ---------- */

  function rowById(id) {
    var nodes = els.timeline.querySelectorAll('li.cue');
    for (var i = 0; i < nodes.length; i++) {
      if (nodes[i].dataset.id === String(id)) return nodes[i];
    }
    return null;
  }

  function paintRow(row, cue, index) {
    row.classList.toggle('has-error', !!cue.err);
    row.classList.toggle('has-warn', !cue.err && !!cue.warn);
    var msg = row.querySelector('.cue-msg');
    if (msg) {
      msg.textContent = cue.err || cue.warn || '';
      msg.className = 'cue-msg' + (!cue.err && cue.warn ? ' warn' : '');
    }
    var startInput = row.querySelector('.in-start');
    var endInput = row.querySelector('.in-end');
    if (startInput && document.activeElement !== startInput) {
      startInput.value = fmtTime(cue.startMs);
      startInput.classList.toggle('invalid', !isFinite(cue.startMs));
    }
    if (endInput && document.activeElement !== endInput) {
      endInput.value = fmtTime(cue.endMs);
      endInput.classList.toggle('invalid', !isFinite(cue.endMs));
    }
    var num = row.querySelector('.cue-num');
    if (num) num.textContent = String(index + 1);
  }

  function refreshAll() {
    var rows = els.timeline.querySelectorAll('li.cue');
    validateAll();
    for (var i = 0; i < cues.length; i++) {
      var row = rowById(cues[i].id);
      if (row) paintRow(row, cues[i], i);
    }
    updatePreviewMax();
    renderPreview(currentPreviewMs());
    return rows;
  }

  function makeButton(label, cls, title) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn small ' + cls;
    b.textContent = label;
    if (title) b.title = title;
    return b;
  }

  function renderTimeline() {
    els.timeline.innerHTML = '';
    els.timelineEmpty.style.display = cues.length ? 'none' : 'block';

    for (var i = 0; i < cues.length; i++) {
      (function (index) {
        var cue = cues[index];
        var li = document.createElement('li');
        li.className = 'cue';
        li.dataset.id = String(cue.id);

        var top = document.createElement('div');
        top.className = 'cue-top';

        var num = document.createElement('span');
        num.className = 'cue-num';
        num.textContent = String(index + 1);
        top.appendChild(num);

        var timeWrap = document.createElement('div');
        timeWrap.className = 'cue-time';

        var startInput = document.createElement('input');
        startInput.type = 'text';
        startInput.className = 'in-start';
        startInput.value = fmtTime(cue.startMs);
        startInput.setAttribute('aria-label', 'Caption ' + (index + 1) + ' start time');
        startInput.spellcheck = false;

        var arrow = document.createElement('span');
        arrow.textContent = '→';

        var endInput = document.createElement('input');
        endInput.type = 'text';
        endInput.className = 'in-end';
        endInput.value = fmtTime(cue.endMs);
        endInput.setAttribute('aria-label', 'Caption ' + (index + 1) + ' end time');
        endInput.spellcheck = false;

        timeWrap.appendChild(startInput);
        timeWrap.appendChild(arrow);
        timeWrap.appendChild(endInput);
        top.appendChild(timeWrap);

        var tools = document.createElement('div');
        tools.className = 'cue-tools';

        var splitBtn = makeButton('Split', 'ghost', 'Split this caption at the cursor');
        var mergeBtn = makeButton('Merge', 'ghost', 'Merge with the next caption');
        var delBtn = makeButton('Delete', 'ghost', 'Delete this caption');

        splitBtn.addEventListener('click', function () {
          var ta = li.querySelector('textarea');
          splitCue(cue, ta.selectionStart);
        });

        mergeBtn.addEventListener('click', function () { mergeCue(cue); });
        delBtn.addEventListener('click', function () { deleteCue(cue); });

        if (index >= cues.length - 1) mergeBtn.disabled = true;

        tools.appendChild(splitBtn);
        tools.appendChild(mergeBtn);
        tools.appendChild(delBtn);
        top.appendChild(tools);

        var ta = document.createElement('textarea');
        ta.rows = 1;
        ta.value = cue.text;
        ta.spellcheck = false;
        ta.setAttribute('aria-label', 'Caption ' + (index + 1) + ' text');

        ta.addEventListener('input', function () {
          cue.text = ta.value;
          autoGrow(ta);
          refreshAll();
        });

        startInput.addEventListener('change', function () {
          cue.startMs = toMs(startInput.value);
          startInput.classList.toggle('invalid', !isFinite(cue.startMs));
          refreshAll();
        });
        endInput.addEventListener('change', function () {
          cue.endMs = toMs(endInput.value);
          endInput.classList.toggle('invalid', !isFinite(cue.endMs));
          refreshAll();
        });

        var msg = document.createElement('p');
        msg.className = 'cue-msg';

        li.appendChild(top);
        li.appendChild(ta);
        li.appendChild(msg);

        els.timeline.appendChild(li);
        autoGrow(ta);
        checkCue(cue, index);
        paintRow(li, cue, index);
      })(i);
    }
    updatePreviewMax();
    renderPreview(currentPreviewMs());
  }

  function autoGrow(ta) {
    ta.style.height = 'auto';
    ta.style.height = Math.max(42, ta.scrollHeight) + 'px';
  }

  /* ---------- editing operations ---------- */

  function snapToWordBoundary(text, pos) {
    if (pos <= 0 || pos >= text.length) return pos;
    if (/\s/.test(text[pos - 1]) || /\s/.test(text[pos])) return pos;
    var left = pos;
    var right = pos;
    while (left > 0 && !/\s/.test(text[left - 1])) left--;
    while (right < text.length && !/\s/.test(text[right])) right++;
    return (pos - left <= right - pos) ? left : right;
  }

  function splitCue(cue, cursorPos) {
    var row = rowById(cue.id);
    var ta = row ? row.querySelector('textarea') : null;
    var text = cue.text;
    if (ta && typeof cursorPos === 'number' && cursorPos >= 0 && cursorPos <= text.length) {
      // use the live textarea value (might be mid-edit)
      text = ta.value;
      cue.text = text;
    }
    if (!text || !text.trim()) {
      showMessage('Nothing to split — this caption is empty.', 'error');
      return;
    }
    if (typeof cursorPos !== 'number' || cursorPos <= 0 || cursorPos >= text.length) {
      showMessage('Place the cursor where you want to split, then press Split.', 'error');
      return;
    }
    cursorPos = snapToWordBoundary(text, cursorPos);
    if (cursorPos <= 0 || cursorPos >= text.length) {
      showMessage('Place the cursor inside the text to split it.', 'error');
      return;
    }

    var left = text.slice(0, cursorPos);
    var right = text.slice(cursorPos);
    if (!left.trim() || !right.trim()) {
      showMessage('Place the cursor inside the text to split it.', 'error');
      return;
    }

    left = left.trim();
    right = right.trim();
    var dur = cue.endMs - cue.startMs;
    if (dur < 2) {
      showMessage('This caption is too short to split.', 'error');
      return;
    }

    var lWeight = visibleLen(left);
    var rWeight = visibleLen(right);
    var ratio = (lWeight + rWeight) ? lWeight / (lWeight + rWeight) : 0.5;
    var splitAt = Math.round(cue.startMs + dur * ratio);
    splitAt = Math.max(cue.startMs + 1, Math.min(cue.endMs - 1, splitAt));

    var idx = cues.indexOf(cue);
    var rightCue = { id: nextId++, startMs: splitAt, endMs: cue.endMs, text: right };
    cue.endMs = splitAt;
    cue.text = left;

    cues.splice(idx + 1, 0, rightCue);
    showMessage('Caption split.', 'ok');
    renderTimeline();
    refreshAll();
  }

  function mergeCue(cue) {
    var idx = cues.indexOf(cue);
    if (idx < 0 || idx >= cues.length - 1) return;
    var next = cues[idx + 1];
    if (!cue.text.trim() || !next.text.trim()) {
      showMessage('Both captions need text before merging.', 'error');
      return;
    }
    if (!isFinite(next.endMs) || next.endMs <= cue.startMs) {
      showMessage('Cannot merge — the next caption ends before this one starts.', 'error');
      return;
    }
    cue.text = cue.text.replace(/\s+$/, '') + '\n' + next.text.replace(/^\s+/, '');
    cue.endMs = next.endMs;
    cues.splice(idx + 1, 1);
    showMessage('Captions merged.', 'ok');
    renderTimeline();
    refreshAll();
  }

  function deleteCue(cue) {
    var idx = cues.indexOf(cue);
    if (idx < 0) return;
    cues.splice(idx, 1);
    renderTimeline();
    refreshAll();
  }

  function reflowAll() {
    if (!cues.length) {
      showMessage('Generate captions first.', 'error');
      return;
    }
    var duration = toMs(els.duration.value);
    if (!isFinite(duration) || duration <= 0) duration = cues[cues.length - 1].endMs || 30000;
    distributeTimingsInPlace(duration);
    renderTimeline();
    refreshAll();
    showMessage('Timings re-distributed by character count.', 'ok');
  }

  function distributeTimingsInPlace(durationMs) {
    var weights = cues.map(function (c) { return Math.max(1, visibleLen(c.text) + 1); });
    var sum = weights.reduce(function (a, b) { return a + b; }, 0) || 1;
    var acc = 0;
    var prev = 0;
    for (var i = 0; i < cues.length; i++) {
      acc += weights[i];
      var end = (i === cues.length - 1) ? durationMs : Math.round(durationMs * acc / sum);
      if (end <= prev) end = prev + 1;
      cues[i].startMs = prev;
      cues[i].endMs = end;
      prev = end;
    }
  }

  function addCue() {
    var lastEnd = cues.length ? (isFinite(cues[cues.length - 1].endMs) ? cues[cues.length - 1].endMs : 0) : 0;
    var dur = toMs(els.duration.value);
    var end = (isFinite(dur) && dur > lastEnd) ? Math.min(dur, lastEnd + 2000) : lastEnd + 2000;
    cues.push({ id: nextId++, startMs: lastEnd, endMs: end, text: '' });
    renderTimeline();
    refreshAll();
    var rows = els.timeline.querySelectorAll('li.cue');
    var lastRow = rows[rows.length - 1];
    if (lastRow) {
      var ta = lastRow.querySelector('textarea');
      if (ta) ta.focus();
    }
  }

  /* ---------- preview ---------- */

  function currentPreviewMs() {
    return parseInt(els.scrub.value, 10) || 0;
  }

  function updatePreviewMax() {
    var max = cues.length ? Math.max(cues[cues.length - 1].endMs || 0, 1000) : 0;
    totalMs = max;
    els.scrub.max = String(max || 1000);
    if (currentPreviewMs() > (max || 1000)) {
      els.scrub.value = String(max || 1000);
    }
  }

  function findCue(ms) {
    for (var i = 0; i < cues.length; i++) {
      var c = cues[i];
      if (isFinite(c.startMs) && isFinite(c.endMs) && ms >= c.startMs && ms < c.endMs) return c;
    }
    return null;
  }

  function renderPreview(ms) {
    var cue = findCue(ms);
    els.previewCaption.textContent = cue ? cue.text : '';
    els.previewTime.textContent = fmtShort(ms);
  }

  function tick(now) {
    if (!playing) return;
    var elapsed = now - playStartStamp;
    var pos = playStartPos + elapsed;
    if (pos >= totalMs) {
      pos = totalMs;
      stopPlayback();
    }
    els.scrub.value = String(pos);
    renderPreview(pos);
    if (playing) rafId = requestAnimationFrame(tick);
  }

  function startPlayback() {
    if (!cues.length) {
      showMessage('Generate captions first.', 'error');
      return;
    }
    if (currentPreviewMs() >= totalMs) {
      els.scrub.value = '0';
    }
    playing = true;
    playStartStamp = performance.now();
    playStartPos = currentPreviewMs();
    els.play.textContent = '❚❚ Pause';
    els.play.setAttribute('aria-label', 'Pause preview');
    rafId = requestAnimationFrame(tick);
  }

  function stopPlayback() {
    playing = false;
    if (rafId) cancelAnimationFrame(rafId);
    rafId = null;
    els.play.textContent = '▶ Play';
    els.play.setAttribute('aria-label', 'Play preview');
  }

  /* ---------- export ---------- */

  function toSrt(list) {
    return list.map(function (c, i) {
      return String(i + 1) + '\n' + fmtTime(c.startMs) + ' --> ' + fmtTime(c.endMs) + '\n' + c.text.trim() + '\n';
    }).join('\n');
  }

  function canExport() {
    if (!cues.length) {
      showMessage('Nothing to export yet.', 'error');
      return false;
    }
    if (!validateAll()) {
      showMessage('Fix the highlighted captions before exporting.', 'error');
      return false;
    }
    return true;
  }

  function downloadSrt() {
    if (!canExport()) return;
    var blob = new Blob([toSrt(cues)], { type: 'application/x-subrip;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'subtitles.srt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    showExport('Downloaded subtitles.srt — ' + cues.length + ' captions.');
  }

  function copySrt() {
    if (!canExport()) return;
    var text = toSrt(cues);
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        showExport('SRT text copied to clipboard.');
      }, function () {
        fallbackCopy(text);
      });
    } else {
      fallbackCopy(text);
    }
  }

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
      showExport('SRT text copied to clipboard.');
    } catch (e) {
      showExport('Could not copy — select and copy manually.', true);
    }
    document.body.removeChild(ta);
  }

  /* ---------- messages ---------- */

  function showMessage(text, type) {
    els.message.textContent = text || '';
    els.message.className = 'message' + (type ? ' ' + type : '');
  }

  function showExport(text, isError) {
    els.exportNote.textContent = text || '';
    els.exportNote.className = 'message ' + (isError ? 'error' : 'ok');
  }

  /* ---------- generate ---------- */

  function generate() {
    var text = els.script.value;
    if (!text || !text.trim()) {
      showMessage('Paste a script first.', 'error');
      els.script.focus();
      return;
    }
    var duration = toMs(els.duration.value);
    if (!isFinite(duration) || duration <= 0) {
      showMessage('Enter a valid total duration (for example 00:30).', 'error');
      els.duration.focus();
      return;
    }
    var maxChars = parseInt(els.maxChars.value, 10);
    if (!isFinite(maxChars) || maxChars < 4) maxChars = 18;
    if (maxChars > 120) maxChars = 120;

    var captions = splitToCaptions(text, maxChars, els.splitMode.value);
    if (!captions.length) {
      showMessage('Could not find any caption text.', 'error');
      return;
    }

    var totalVisible = captions.reduce(function (a, c) { return a + visibleLen(c); }, 0);
    cues = distributeTimings(captions, duration);
    nextId = cues.reduce(function (m, c) { return Math.max(m, c.id); }, 0) + 1;
    els.scrub.value = '0';
    renderTimeline();
    refreshAll();

    var msg = captions.length + ' captions · ' + fmtShort(duration) + ' total';
    if (totalVisible / (duration / 1000) > 9) {
      showMessage(msg + ' — the script is dense for this duration; check the warnings.', 'error');
    } else {
      showMessage(msg + ' · review the timings before export.', 'ok');
    }
  }

  /* ---------- wiring ---------- */

  els.generate.addEventListener('click', generate);
  els.sample.addEventListener('click', function () {
    els.script.value = SAMPLE;
    els.duration.value = '00:30';
    els.maxChars.value = '24';
    showMessage('Sample script loaded. Press Generate subtitles.', 'ok');
  });
  els.clear.addEventListener('click', function () {
    els.script.value = '';
    cues = [];
    els.timeline.innerHTML = '';
    els.timelineEmpty.style.display = 'block';
    els.scrub.value = '0';
    els.scrub.max = '1000';
    totalMs = 0;
    els.previewCaption.textContent = '';
    els.previewTime.textContent = '00:00.0';
    stopPlayback();
    showMessage('', '');
    showExport('', false);
    els.script.focus();
  });

  els.addCue.addEventListener('click', addCue);
  els.reflow.addEventListener('click', reflowAll);

  els.play.addEventListener('click', function () {
    if (playing) stopPlayback(); else startPlayback();
  });

  els.scrub.addEventListener('input', function () {
    if (playing) stopPlayback();
    renderPreview(currentPreviewMs());
  });

  els.download.addEventListener('click', downloadSrt);
  els.copy.addEventListener('click', copySrt);

  // Let Ctrl/Cmd+Enter generate from the script box.
  els.script.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      generate();
    }
  });

  els.duration.addEventListener('change', function () {
    // keep scrub max in sync if there are no cues yet
    if (!cues.length) updatePreviewMax();
  });
})();
