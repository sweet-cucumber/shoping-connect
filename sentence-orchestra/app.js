(function () {
  'use strict';

  var $ = function (s) { return document.querySelector(s); };
  var els = {
    text: $('#text'), play: $('#play'), stop: $('#stop'), mood: $('#mood'),
    stage: $('#stage'), now: $('#now'), list: $('#list'), empty: $('#empty'),
    count: $('#count'), clear: $('#clear')
  };

  /* ---------------- 기분(무드) 사전 ---------------- */
  var MOODS = {
    happy: {
      name: '환한', mode: 'major', scale: [0, 2, 4, 7, 9], root: 60, bpm: 112,
      palette: ['#ffd166', '#ff9f68', '#ff6b9a'],
      words: ['좋', '행복', '웃', '설레', '기쁘', '사랑', '반짝', '신나', '즐거', '빛', '웃음', '행운']
    },
    sad: {
      name: '가라앉은', mode: 'minor', scale: [0, 3, 5, 7, 10], root: 57, bpm: 72,
      palette: ['#6c7bd9', '#3e4c8a', '#98a6ff'],
      words: ['슬프', '우울', '눈물', '그리', '외롭', '아프', '이별', '죽', '후회', '쓸쓸', '비', '끝']
    },
    angry: {
      name: '단단한', mode: 'minor', scale: [0, 3, 5, 7, 10], root: 62, bpm: 132,
      palette: ['#ff5c5c', '#ff8a00', '#8e0e00'],
      words: ['화', '짜증', '미움', '분노', '빡', '싫', '지긋', '어이', '미치']
    },
    tired: {
      name: '나른한', mode: 'major', scale: [0, 2, 4, 7, 9], root: 57, bpm: 66,
      palette: ['#7b6cf6', '#4a4e69', '#c9c9ff'],
      words: ['지치', '피곤', '하품', '멍', '나른', '졸', '힘들', '버겁']
    },
    calm: {
      name: '잔잔한', mode: 'major', scale: [0, 2, 4, 7, 9], root: 55, bpm: 84,
      palette: ['#33d6a6', '#5bd6ff', '#243b6b'],
      words: ['조용', '고요', '평온', '바람', '하늘', '잔잔', '구름', '별', '달', '아무']
    }
  };
  var MOOD_KEYS = Object.keys(MOODS);

  function detectMood(text) {
    var bestKey = 'calm', bestScore = 0;
    MOOD_KEYS.forEach(function (key) {
      var score = 0;
      MOODS[key].words.forEach(function (w) {
        if (text.indexOf(w) >= 0) score++;
      });
      if (score > bestScore) { bestScore = score; bestKey = key; }
    });
    if (text.indexOf('!') >= 0 && bestScore === 0) bestKey = 'happy';
    if (text.indexOf('…') >= 0 && bestScore === 0) bestKey = 'sad';
    return MOODS[bestKey];
  }

  /* ---------------- 문장 → 음표 배열 ---------------- */
  function buildSequence(text, mood) {
    var beat = 60 / mood.bpm;
    var unit = Math.max(0.115, beat / 2);
    var events = [];
    var t = 0;
    var prevIdx = 2;
    var count = 0;
    var last = null;
    var chars = Array.from(text);

    for (var i = 0; i < chars.length; i++) {
      var ch = chars[i];

      if (/[가-힣a-zA-Z0-9]/.test(ch)) {
        var code = ch.codePointAt(0);
        var step = (code % 5) - 2;
        var idx = Math.max(0, Math.min(mood.scale.length - 1, prevIdx + step));
        if (count > 0 && count % 7 === 0) {
          idx = code % mood.scale.length;
        }
        prevIdx = idx;
        var ev = {
          kind: 'note', t: t, dur: unit * 0.94, ch: ch,
          midi: mood.root + mood.scale[idx], idx: idx, accent: false
        };
        events.push(ev);
        last = ev;
        t += unit;
        count++;

      } else if (ch === ' ' || ch === '\t') {
        t += unit * 0.45;

      } else if (ch === ',' || ch === '·') {
        t += beat * 0.8;

      } else if (ch === '.') {
        t += beat * 1.4;

      } else if (ch === '?') {
        if (last) last.midi += 2;
        t += beat;

      } else if (ch === '!') {
        if (last) last.accent = true;
        t += beat * 0.8;

      } else if (ch === '~' || ch === '…') {
        if (last) last.dur += unit * 1.4;
        t += unit * 0.9;

      } else if (ch === '\n') {
        t += beat * 1.5;
      }
    }

    return { events: events, duration: Math.max(1.5, t + beat), beat: beat, unit: unit };
  }

  /* ---------------- 오디오 ---------------- */
  var audioCtx = null;
  var activeNodes = [];
  var playing = false;
  var raf = null;
  var current = null; // {seq, mood, startAt}

  function ensureAudio() {
    if (!audioCtx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      audioCtx = new AC();
    }
    if (audioCtx.state === 'suspended') audioCtx.resume();
    return audioCtx;
  }

  function midiToFreq(m) { return 440 * Math.pow(2, (m - 69) / 12); }

  function stopSound() {
    activeNodes.forEach(function (n) { try { n.stop(); } catch (e) {} });
    activeNodes = [];
  }

  function schedule(seq, mood) {
    var ctx = ensureAudio();
    var t0 = ctx.currentTime + 0.1;
    var endAt = t0 + seq.duration + 0.4;

    var master = ctx.createGain();
    master.gain.value = 0.9;
    master.connect(ctx.destination);
    activeNodes.push({ stop: function () { master.disconnect(); }, _master: true });

    // low pad chord
    var padGain = ctx.createGain();
    padGain.gain.setValueAtTime(0.0001, t0);
    padGain.gain.exponentialRampToValueAtTime(0.09, t0 + 0.5);
    padGain.gain.setValueAtTime(0.09, Math.max(t0 + 0.6, endAt - 0.7));
    padGain.gain.exponentialRampToValueAtTime(0.0001, endAt);
    padGain.connect(master);

    var chord = mood.mode === 'minor' ? [0, 3, 7, 12] : [0, 4, 7, 12];
    chord.forEach(function (off) {
      var o = ctx.createOscillator();
      o.type = 'sine';
      o.frequency.value = midiToFreq(mood.root - 12 + off);
      var g = ctx.createGain();
      g.gain.value = 0.32 / chord.length;
      o.connect(g); g.connect(padGain);
      o.start(t0); o.stop(endAt + 0.1);
      activeNodes.push(o);
    });

    // melody notes
    seq.events.forEach(function (ev) {
      var st = t0 + ev.t;
      var en = st + ev.dur;

      var o = ctx.createOscillator();
      o.type = mood.mode === 'minor' ? 'triangle' : 'sine';
      o.frequency.value = midiToFreq(ev.midi);

      var g = ctx.createGain();
      var peak = ev.accent ? 0.36 : 0.24;
      g.gain.setValueAtTime(0.0001, st);
      g.gain.exponentialRampToValueAtTime(peak, st + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, en + 0.06);

      o.connect(g); g.connect(master);
      o.start(st); o.stop(en + 0.1);
      activeNodes.push(o);

      // soft octave shimmer for every accent
      if (ev.accent) {
        var o2 = ctx.createOscillator();
        o2.type = 'sine';
        o2.frequency.value = midiToFreq(ev.midi + 12);
        var g2 = ctx.createGain();
        g2.gain.setValueAtTime(0.0001, st);
        g2.gain.exponentialRampToValueAtTime(0.12, st + 0.012);
        g2.gain.exponentialRampToValueAtTime(0.0001, en + 0.08);
        o2.connect(g2); g2.connect(master);
        o2.start(st); o2.stop(en + 0.1);
        activeNodes.push(o2);
      }
    });

    return t0;
  }

  /* ---------------- 그림 (Canvas) ---------------- */
  var canvas = els.stage;
  var c2d = canvas.getContext('2d');
  var dpr = 1;

  function resizeCanvas() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    var rect = canvas.getBoundingClientRect();
    canvas.width = Math.round(rect.width * dpr);
    canvas.height = Math.round(rect.height * dpr);
  }
  window.addEventListener('resize', resizeCanvas);

  function hexToRgba(hex, a) {
    var n = parseInt(hex.slice(1), 16);
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }

  function draw(elapsed, seq, mood) {
    var W = canvas.width, H = canvas.height;
    c2d.setTransform(dpr, 0, 0, dpr, 0, 0);
    var w = W / dpr, h = H / dpr;
    c2d.clearRect(0, 0, w, h);

    var pal = mood ? mood.palette : ['#3e4c8a', '#243b6b', '#5bd6ff'];
    var bg = c2d.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#0a0f1d');
    bg.addColorStop(0.55, hexToRgba(pal[2], 0.35));
    bg.addColorStop(1, '#0a0f1d');
    c2d.fillStyle = bg;
    c2d.fillRect(0, 0, w, h);

    var t = elapsed || 0;

    // flowing ribbons
    for (var k = 0; k < 3; k++) {
      c2d.beginPath();
      for (var x = 0; x <= w; x += 10) {
        var y = h * 0.55 +
          Math.sin(x * 0.012 + t * 1.3 + k * 1.9) * (12 + 7 * Math.sin(t * 0.8 + k)) +
          Math.sin(x * 0.031 - t * 0.9 + k) * 5;
        if (x === 0) c2d.moveTo(x, y); else c2d.lineTo(x, y);
      }
      c2d.strokeStyle = hexToRgba(pal[k % pal.length], 0.35);
      c2d.lineWidth = 1.6;
      c2d.stroke();
    }

    if (!seq || !seq.events.length) return;

    // pitch range
    var minM = 127, maxM = 0;
    seq.events.forEach(function (ev) { if (ev.midi < minM) minM = ev.midi; if (ev.midi > maxM) maxM = ev.midi; });
    if (minM === maxM) { minM -= 2; maxM += 2; }

    var padX = w * 0.06;
    var usable = w - padX * 2;
    var topY = h * 0.24;
    var botY = h * 0.78;

    function noteX(ev) { return padX + (ev.t / seq.duration) * usable; }
    function noteY(ev) { return botY - ((ev.midi - minM) / (maxM - minM)) * (botY - topY); }

    // trajectory
    c2d.beginPath();
    seq.events.forEach(function (ev, i) {
      var x = noteX(ev), y = noteY(ev);
      if (i === 0) c2d.moveTo(x, y); else c2d.lineTo(x, y);
    });
    c2d.strokeStyle = hexToRgba('#ffffff', 0.22);
    c2d.lineWidth = 1.4;
    c2d.stroke();

    var curIdx = -1;
    for (var i = 0; i < seq.events.length; i++) {
      if (seq.events[i].t <= elapsed) curIdx = i; else break;
    }

    // notes
    seq.events.forEach(function (ev, i) {
      var x = noteX(ev), y = noteY(ev);
      var passed = i < curIdx;
      var r = ev.accent ? 4.4 : 3.2;
      c2d.beginPath();
      c2d.arc(x, y, r, 0, Math.PI * 2);
      c2d.fillStyle = passed ? hexToRgba(pal[i % pal.length], 0.25) : hexToRgba(pal[i % pal.length], 0.9);
      c2d.fill();
    });

    // current note glow
    if (curIdx >= 0 && elapsed <= seq.duration) {
      var ev = seq.events[curIdx];
      var x = noteX(ev), y = noteY(ev);
      var pulse = 0.5 + 0.5 * Math.sin(t * 10);
      var grad = c2d.createRadialGradient(x, y, 0, x, y, 34 + pulse * 14);
      grad.addColorStop(0, hexToRgba(pal[curIdx % pal.length], 0.95));
      grad.addColorStop(0.35, hexToRgba(pal[curIdx % pal.length], 0.45));
      grad.addColorStop(1, hexToRgba(pal[curIdx % pal.length], 0));
      c2d.fillStyle = grad;
      c2d.beginPath();
      c2d.arc(x, y, 34 + pulse * 14, 0, Math.PI * 2);
      c2d.fill();

      c2d.beginPath();
      c2d.arc(x, y, 7 + pulse * 5, 0, Math.PI * 2);
      c2d.strokeStyle = hexToRgba('#ffffff', 0.55);
      c2d.lineWidth = 1.2;
      c2d.stroke();
    }
  }

  function staticDraw() {
    resizeCanvas();
    draw(0, null, null);
  }

  /* ---------------- 재생 흐름 ---------------- */
  function stopAll() {
    playing = false;
    stopSound();
    if (raf) { cancelAnimationFrame(raf); raf = null; }
    els.stop.disabled = true;
    els.now.textContent = '';
    staticDraw();
  }

  function playSentence(rawText, opts) {
    var text = (rawText || '').trim();
    if (!text) { els.text.focus(); return; }

    stopAll();
    var mood = detectMood(text);
    var seq = buildSequence(text, mood);

    var ctx = ensureAudio();
    var t0 = schedule(seq, mood);
    playing = true;
    current = { seq: seq, mood: mood, t0: t0 };
    els.stop.disabled = false;
    els.mood.textContent = '기분: ' + mood.name + ' · ' + (mood.mode === 'minor' ? '단조' : '장조') + ' · ' + mood.bpm + ' BPM';

    if (!opts || !opts.silent) saveEntry(text, mood);

    var lastIdx = -1;
    function frame() {
      if (!playing) return;
      var elapsed = ctx.currentTime - t0;
      if (elapsed > seq.duration + 0.2) {
        stopAll();
        return;
      }
      draw(Math.max(0, elapsed), seq, mood);

      var idx = -1;
      for (var i = 0; i < seq.events.length; i++) {
        if (seq.events[i].t <= elapsed) idx = i; else break;
      }
      if (idx !== lastIdx) {
        lastIdx = idx;
        els.now.textContent = idx >= 0 && idx < seq.events.length ? seq.events[idx].ch : '';
      }
      raf = requestAnimationFrame(frame);
    }
    raf = requestAnimationFrame(frame);
  }

  /* ---------------- 저장 목록 ---------------- */
  var STORE_KEY = 'sentence-orchestra.list.v1';

  function loadList() {
    try { return JSON.parse(localStorage.getItem(STORE_KEY) || '[]'); } catch (e) { return []; }
  }
  function saveList(arr) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(arr)); } catch (e) {}
  }

  function saveEntry(text, mood) {
    var arr = loadList();
    arr = arr.filter(function (x) { return x.text !== text; });
    arr.unshift({ text: text, mood: mood.name, ts: Date.now() });
    if (arr.length > 30) arr = arr.slice(0, 30);
    saveList(arr);
    renderList();
  }

  function timeAgo(ts) {
    var d = Math.floor((Date.now() - ts) / 60000);
    if (d < 1) return '방금';
    if (d < 60) return d + '분 전';
    if (d < 1440) return Math.floor(d / 60) + '시간 전';
    return Math.floor(d / 1440) + '일 전';
  }

  function renderList() {
    var arr = loadList();
    els.list.innerHTML = '';
    els.count.textContent = arr.length ? arr.length + '곡' : '';
    els.empty.style.display = arr.length ? 'none' : '';
    els.clear.style.display = arr.length ? '' : 'none';

    arr.forEach(function (item) {
      var li = document.createElement('li');

      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'play-item';
      btn.textContent = '▶';
      btn.setAttribute('aria-label', '다시 연주: ' + item.text);
      btn.addEventListener('click', function () {
        els.text.value = item.text;
        playSentence(item.text, { silent: true });
      });

      var body = document.createElement('div');
      body.className = 'body';
      var txt = document.createElement('span');
      txt.className = 'txt';
      txt.textContent = item.text;
      var meta = document.createElement('span');
      meta.className = 'meta';
      meta.textContent = item.mood + ' · ' + timeAgo(item.ts);
      body.appendChild(txt); body.appendChild(meta);

      li.appendChild(btn); li.appendChild(body);
      els.list.appendChild(li);
    });
  }

  /* ---------------- 이벤트 ---------------- */
  els.play.addEventListener('click', function () { playSentence(els.text.value); });
  els.stop.addEventListener('click', stopAll);
  els.clear.addEventListener('click', function () {
    saveList([]);
    renderList();
  });

  // enter (ctrl/cmd) to play
  els.text.addEventListener('keydown', function (e) {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      e.preventDefault();
      playSentence(els.text.value);
    }
  });

  renderList();
  staticDraw();
})();
