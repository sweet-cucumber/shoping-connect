(function () {
  'use strict';

  var $ = function (s) { return document.querySelector(s); };
  var els = {
    text: $('#sampleText'), analyzeBtn: $('#analyzeBtn'), sampleBtn: $('#sampleBtn'), err1: $('#err1'),
    dnaSection: $('#dnaSection'), fp: $('#fp'), dnaCode: $('#dnaCode'), typeName: $('#typeName'), typeDesc: $('#typeDesc'),
    metrics: $('#metrics'),
    writeSection: $('#writeSection'), topic: $('#topic'), purposeChips: $('#purposeChips'),
    apiKey: $('#apiKey'), saveKey: $('#saveKey'), keyState: $('#keyState'), writeBtn: $('#writeBtn'), err2: $('#err2'),
    resultSection: $('#resultSection'), result: $('#result'), copyBtn: $('#copyBtn'), regenBtn: $('#regenBtn'), copyMsg: $('#copyMsg'),
    modeChips: $('#modeChips'), pasteBox: $('#pasteBox'), pickBox: $('#pickBox'), pickBtn: $('#pickBtn'),
    micSampleBtn: $('#micSampleBtn'), micTopicBtn: $('#micTopicBtn'),
    cardBtn: $('#cardBtn'), cardModal: $('#cardModal'), cardCanvas: $('#cardCanvas'), cardSave: $('#cardSave'), cardShare: $('#cardShare'), cardClose: $('#cardClose'),
    shareBtn: $('#shareBtn'), shareModal: $('#shareModal'), shareText: $('#shareText'), shareGo: $('#shareGo'), shareCancel: $('#shareCancel')
  };

  var EMOJI_RE = /\p{Extended_Pictographic}/gu;
  var EMOJI_END_RE = /\p{Extended_Pictographic}\s*$/u;

  var SAMPLE = '오늘은 진짜 아무것도 안 한 날이다.\n\n' +
    '아침에 일어나서 커피 내리고, 창문 열고, 멍하니 바깥 좀 봤다 ㅋㅋㅋ\n' +
    '솔직히 생산성 말하면 F인데... 그냥 쉬는 날도 있어야지!\n\n' +
    '그런데 저녁에 문득 생각난 건, "아 나 요즘 너무 급하게 살고 있나?" 하는 거였다.\n' +
    '남들이 다 뭐 해내고 있는 거 같아서 조급해지는데, 사실 나도 나만의 속도로 가고 있더라 ㅎㅎ\n\n' +
    '오늘의 한 줄: 쉬는 것도 실력이다 😊\n\n' +
    '#일상 #자취 #주말';

  var STOP = {
    '그리고': 1, '그런데': 1, '그래서': 1, '하지만': 1, '진짜': 0, '정말': 1, '너무': 1, '오늘': 0,
    '내가': 1, '근데': 1, '그냥': 1, '이거': 1, '그거': 1, '저거': 1, '있는': 1, '없는': 1, '하는': 1,
    '되는': 1, '같은': 1, '해서': 1, '하면': 1, '에서': 1, '으로': 1, '까지': 1, '부터': 1, '때문': 1,
    '우리': 1, '자기': 1, '사람': 0, '생각': 0, '하나': 1, '다시': 1, '조금': 1, '많이': 1, '이런': 1,
    '그런': 1, '어떤': 1, '때는': 1, '거는': 1, '것도': 1, '수도': 1, '있는': 1, '없다': 1, '있다': 1,
    '한다': 1, '했다': 1, '이다': 1, '아니다': 1, '그것': 1, '이것': 1
  };

  var prefs = loadPrefs();

  /* ---------------- 유틸 ---------------- */
  function hashString(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return Math.abs(h) % 1000000;
  }
  function mean(arr) { return arr.length ? arr.reduce(function (a, b) { return a + b; }, 0) / arr.length : 0; }
  function pct(n, d) { return d ? Math.round(n / d * 100) : 0; }

  function loadPrefs() {
    try {
      var p = JSON.parse(localStorage.getItem('writing-dna.prefs') || '{}');
      return { font: p.font === 'myungjo' ? 'myungjo' : 'gothic', size: ['s', 'm', 'l'].indexOf(p.size) >= 0 ? p.size : 'm' };
    } catch (e) { return { font: 'gothic', size: 'm' }; }
  }
  function savePrefs() { try { localStorage.setItem('writing-dna.prefs', JSON.stringify(prefs)); } catch (e) {} }

  /* ---------------- 분석 ---------------- */
  function analyze(text) {
    var raw = text.trim();
    if (raw.replace(/\s/g, '').length < 30) return null;

    var chars = raw.replace(/\s/g, '').length;
    var sentences = raw.split(/[.!?…]+|\n+/).map(function (s) { return s.trim(); })
      .filter(function (s) { return s.replace(/\s/g, '').length >= 2; });
    if (!sentences.length) sentences.push(raw);
    var lens = sentences.map(function (s) { return s.replace(/\s/g, '').length; });
    var avgLen = Math.round(mean(lens));
    var sentenceCount = sentences.length;

    // 종결어미
    var endings = { '해요체': 0, '합쇼체': 0, '반말': 0, '음슴체': 0, '평서체': 0 };
    sentences.forEach(function (s) {
      var t = s.replace(EMOJI_RE, '').replace(/[\s.!?…~ㅋㅎ]+$/g, '').trim();
      if (/(습니다|니다|십시오|시오)$/.test(t)) endings['합쇼체']++;
      else if (/(요|죠)$/.test(t)) endings['해요체']++;
      else if (/(음|함|임|됨)$/.test(t)) endings['음슴체']++;
      else if (/다$/.test(t)) endings['평서체']++;
      else if (/(어|아|지|네|자|까|잖아|거든|는데|던데|거야|할래|해|돼|줘|봐|야|와|가|라)$/.test(t)) endings['반말']++;
    });
    var endSorted = Object.keys(endings).sort(function (a, b) { return endings[b] - endings[a]; });
    var ending = endings[endSorted[0]] > 0 ? endSorted[0] : '평서체';
    var recognized = 0;
    Object.keys(endings).forEach(function (k) { recognized += endings[k]; });
    var endingPct = pct(endings[ending], recognized || sentenceCount);

    // 이모지
    var emojis = raw.match(EMOJI_RE) || [];
    var emojiCount = emojis.length;
    var emojiFreq = {};
    emojis.forEach(function (e) { emojiFreq[e] = (emojiFreq[e] || 0) + 1; });
    var topEmojis = Object.keys(emojiFreq).sort(function (a, b) { return emojiFreq[b] - emojiFreq[a]; })
      .slice(0, 5).map(function (e) { return [e, emojiFreq[e]]; });
    var emojiPer100 = chars ? emojiCount / chars * 100 : 0;
    var emojiSents = 0, emojiAtEnd = 0;
    sentences.forEach(function (s) {
      if (!s.match(EMOJI_RE)) return;
      emojiSents++;
      if (EMOJI_END_RE.test(s)) emojiAtEnd++;
    });
    var emojiSentPct = pct(emojiSents, sentenceCount);
    var emojiAtEndRatio = emojiSents ? emojiAtEnd / emojiSents : 0;

    // 해시태그
    var tags = raw.match(/#[^\s#]+/g) || [];

    // 문장부호·말버릇
    var commas = (raw.match(/,/g) || []).length;
    var questions = (raw.match(/\?/g) || []).length;
    var excls = (raw.match(/!/g) || []).length;
    var laughs = (raw.match(/ㅋ/g) || []).length + (raw.match(/ㅎ/g) || []).length;

    // 접속사 빈도
    var CONJ = ['그리고', '그런데', '그래서', '하지만', '근데', '그러니까', '그래도', '왜냐하면', '즉', '또는', '및'];
    var conjCount = 0, conjTop = [];
    CONJ.forEach(function (w) {
      var n = raw.split(w).length - 1;
      if (n > 0) { conjCount += n; conjTop.push([w, n]); }
    });
    conjTop.sort(function (a, b) { return b[1] - a[1]; });
    var conjPerSent = sentenceCount ? conjCount / sentenceCount : 0;
    var specRaw = (raw.match(/[!?~…]/g) || []).length + laughs;
    var specPct = chars ? Math.round(specRaw / chars * 1000) / 10 : 0;

    // 문단
    var paras = raw.split(/\n\s*\n/).map(function (s) { return s.trim(); }).filter(Boolean);
    var avgPara = paras.length ? Math.round(mean(paras.map(function (p) { return p.replace(/\s/g, '').length; }))) : chars;

    // 반복 단어
    var tokens = raw.replace(EMOJI_RE, ' ').match(/[\p{L}\p{N}]{2,}/gu) || [];
    var freq = {};
    tokens.forEach(function (t) {
      if (STOP[t] === 1) return;
      freq[t] = (freq[t] || 0) + 1;
    });
    var topWords = Object.keys(freq).filter(function (w) { return freq[w] >= 2; })
      .sort(function (a, b) { return freq[b] - freq[a]; }).slice(0, 5)
      .map(function (w) { return [w, freq[w]]; });

    // 유형 이름
    var lengthTag = avgLen < 16 ? '짧게 끊는' : avgLen < 30 ? '리듬 타는' : '길게 흐르는';
    var emojiTag = emojiPer100 >= 1.2 ? '이모지 뿌리는' : emojiPer100 >= 0.2 ? '이모지 얹는' : '이모지 절제하는';
    var endingTag = { '해요체': '다정한', '합쇼체': '단정한', '평서체': '차분한', '반말': '털털한', '음슴체': '건조한' }[ending] || '담백한';
    var typeName = lengthTag + ' ' + emojiTag + ' ' + endingTag + ' 수다형';
    var dnaCode = 'DNA-' + (hashString(raw) % 9000 + 1000);
    var hue = { '해요체': 32, '합쇼체': 215, '평서체': 190, '반말': 150, '음슴체': 270 }[ending] || 200;

    var desc = ending + '로 ' + (avgLen < 16 ? '짧게 끊어' : avgLen < 30 ? '적당한 길이로' : '길게') + ' 말하고, ' +
      (emojiCount
        ? '문장의 ' + emojiSentPct + '%에 이모지를 ' + (emojiAtEndRatio >= 0.5 ? '끝에 붙이는' : '중간에 섞는') + ' 타입'
        : '이모지를 거의 안 쓰는 타입') +
      (tags.length ? ' · 해시태그 ' + tags.length + '개를 다는 편' : ' · 해시태그는 잘 안 씀') + '.';

    var emojiLine = emojiCount
      ? '100자당 ' + emojiPer100.toFixed(1) + '개, 문장의 ' + emojiSentPct + '%에 사용' + (topEmojis.length ? ' / 자주 쓰는 이모지: ' + topEmojis.map(function (x) { return x[0]; }).join(' ') : '')
      : '거의 안 씀';
    var emojiPosLine = emojiCount ? (emojiAtEndRatio >= 0.5 ? '문장 끝에 붙이는 편' : '문장 중간에 섞는 편') : '안 씀';
    var paraLine = '평균 ' + avgPara + '자, 문단 ' + paras.length + '개';
    var tagLine = tags.length ? tags.slice(0, 5).join(' ') : '없음';

    var metricItems = [];
    metricItems.push(['문장 길이', '평균 ' + avgLen + '자 · 문장 ' + sentenceCount + '개 (' + (avgLen < 16 ? '짧음' : avgLen < 30 ? '보통' : '긺') + ')']);
    metricItems.push(['종결어미', ending + ' ' + endingPct + '%']);
    metricItems.push(['이모지', emojiLine]);
    if (emojiCount) metricItems.push(['이모지 위치', emojiPosLine]);
    metricItems.push(['문단', paraLine]);
    metricItems.push(['해시태그', tags.length ? tags.length + '개 (' + tags.slice(0, 4).join(' ') + ')' : '없음']);
    if (laughs || topWords.length) {
      var bits = [];
      if (laughs) bits.push('ㅋㅋ/ㅎㅎ ' + laughs + '회');
      if (topWords.length) bits.push('자주 쓰는 말: ' + topWords.map(function (x) { return x[0] + '(' + x[1] + ')'; }).join(', '));
      metricItems.push(['말버릇', bits.join(' · ')]);
    }
    metricItems.push(['접속사', '문장당 ' + conjPerSent.toFixed(1) + '회' + (conjTop.length ? ' (' + conjTop.slice(0, 2).map(function (x) { return x[0]; }).join(', ') + ')' : '')]);
    metricItems.push(['특수문자', '비율 ' + specPct + '% (ㅋㅋ/ㅎㅎ ' + laughs + ' · ! ' + excls + ' · ? ' + questions + ' · ~ ' + (raw.match(/~/g) || []).length + ')']);

    return {
      raw: raw, chars: chars, sentenceCount: sentenceCount, avgLen: avgLen,
      endings: endings, ending: ending, endingPct: endingPct,
      emojiCount: emojiCount, emojiPer100: emojiPer100, topEmojis: topEmojis,
      emojiSentPct: emojiSentPct, emojiAtEndRatio: emojiAtEndRatio,
      tags: tags, commas: commas, questions: questions, excls: excls, laughs: laughs,
      paraCount: paras.length, avgPara: avgPara, topWords: topWords,
      typeName: typeName, dnaCode: dnaCode, hue: hue, desc: desc,
      emojiLine: emojiLine, emojiPosLine: emojiPosLine, paraLine: paraLine, tagLine: tagLine,
      conjPerSent: conjPerSent, conjTop: conjTop, specPct: specPct,
      metricItems: metricItems
    };
  }

  /* ---------------- 지문 무늬 ---------------- */
  function drawFingerprint(p) {
    var canvas = els.fp;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = 128, h = 128;
    canvas.width = w * dpr; canvas.height = h * dpr;
    var c = canvas.getContext('2d');
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, w, h);

    c.fillStyle = '#06070f';
    c.fillRect(0, 0, w, h);

    var cx = w / 2, cy = h / 2;
    var seed = hashString(p.raw) % 9973;
    function rnd() { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; }

    var rings = Math.max(14, Math.min(26, 28 - Math.round(p.avgLen / 4)));
    var baseR = 52;
    var hue = p.hue;

    for (var i = rings; i >= 1; i--) {
      var rr = baseR * (i / rings);
      c.beginPath();
      var start = rnd() * Math.PI * 2;
      var sweep = Math.PI * (1.2 + rnd() * 0.8);
      var drawn = 0;
      var a = start;
      while (drawn < sweep) {
        var step = 0.12 + rnd() * 0.06;
        var wob = 1 + 0.055 * Math.sin(a * 3 + i * 0.6 + p.avgLen * 0.12) + 0.04 * Math.sin(a * 5 - i * 0.4);
        var r2 = rr * wob;
        var x = cx + Math.cos(a) * r2;
        var y = cy + Math.sin(a) * r2;
        if (drawn === 0) c.moveTo(x, y); else c.lineTo(x, y);
        a += step; drawn += step;
      }
      c.strokeStyle = 'hsla(' + ((hue + i * 3) % 360) + ', 85%, ' + (66 - Math.round(i * 1.1)) + '%, ' + (0.35 + 0.4 * (i / rings)) + ')';
      c.lineWidth = (i % 4 === 0) ? 1.6 : 1;
      c.lineCap = 'round';
      c.stroke();
    }

    // 중심 이모지 점 (개수 비례)
    var dots = Math.min(10, p.emojiCount);
    for (var d = 0; d < dots; d++) {
      var ang = (d / Math.max(1, dots)) * Math.PI * 2 + 0.4;
      var dr = 20 + (d % 3) * 7;
      c.beginPath();
      c.arc(cx + Math.cos(ang) * dr, cy + Math.sin(ang) * dr, 2, 0, Math.PI * 2);
      c.fillStyle = 'hsla(' + ((hue + d * 14) % 360) + ', 95%, 72%, 0.9)';
      c.fill();
    }

    c.beginPath();
    c.arc(cx, cy, 9, 0, Math.PI * 2);
    c.fillStyle = 'hsla(' + hue + ', 90%, 62%, 0.95)';
    c.fill();
    c.fillStyle = '#f2f5ff';
    c.font = '800 8px -apple-system, sans-serif';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('DNA', cx, cy + 0.5);
  }

  /* ---------------- 화면 그리기 ---------------- */
  function renderProfile(p) {
    els.dnaCode.textContent = p.dnaCode;
    els.typeName.textContent = p.typeName;
    els.typeDesc.textContent = p.desc;

    var items = p.metricItems || [];

    els.metrics.innerHTML = '';
    items.forEach(function (it) {
      var li = document.createElement('li');
      if (String(it[1]).length > 18) li.classList.add('wide');
      var k = document.createElement('span');
      k.className = 'k'; k.textContent = it[0];
      var v = document.createElement('span');
      v.className = 'v'; v.textContent = it[1];
      li.appendChild(k); li.appendChild(v);
      els.metrics.appendChild(li);
    });

    drawFingerprint(p);
    els.dnaSection.classList.remove('hidden');
    els.writeSection.classList.remove('hidden');
    syncPrefButtons();
  }

  /* ---------------- 취향 설정 ---------------- */
  function syncPrefButtons() {
    document.querySelectorAll('[data-font]').forEach(function (b) {
      b.classList.toggle('on', b.getAttribute('data-font') === prefs.font);
    });
    document.querySelectorAll('[data-size]').forEach(function (b) {
      b.classList.toggle('on', b.getAttribute('data-size') === prefs.size);
    });
    applyResultStyle();
  }
  function applyResultStyle() {
    els.result.classList.remove('gothic', 'myungjo', 'size-s', 'size-m', 'size-l');
    els.result.classList.add(prefs.font);
    els.result.classList.add('size-' + prefs.size);
  }

  /* ---------------- 직접 고르기 ---------------- */
  var pick = { end: '해요체', len: 'mid', emoji: 'some', para: 'short', tags: 'yes' };
  var PICK_LEN = { short: 12, mid: 20, long: 34 };

  function buildPickedProfile() {
    var avgLen = PICK_LEN[pick.len] || 20;
    var emojiPer100 = { many: 2.4, some: 0.6, none: 0 }[pick.emoji] || 0;
    var emojiSentPct = { many: 55, some: 20, none: 0 }[pick.emoji] || 0;
    var lengthTag = { short: '짧게 끊는', mid: '리듬 타는', long: '길게 흐르는' }[pick.len];
    var emojiTag = { many: '이모지 뿌리는', some: '이모지 얹는', none: '이모지 절제하는' }[pick.emoji];
    var endingTag = { '해요체': '다정한', '합쇼체': '단정한', '평서체': '차분한', '반말': '털털한', '음슴체': '건조한' }[pick.end] || '담백한';
    var hue = { '해요체': 32, '합쇼체': 215, '평서체': 190, '반말': 150, '음슴체': 270 }[pick.end] || 200;
    var key = 'pick:' + pick.end + '|' + pick.len + '|' + pick.emoji + '|' + pick.para + '|' + pick.tags;

    var emojiLine = pick.emoji === 'many'
      ? '이모지를 자주 씀 (문장의 절반 정도에 1~2개)'
      : pick.emoji === 'some' ? '가끔 포인트로 씀 (다섯 문장에 한 번꼴)' : '거의 안 씀';
    var emojiPosLine = pick.emoji === 'none' ? '안 씀' : '문장 끝에 붙이는 편';
    var paraLine = pick.para === 'short' ? '2~3문장씩 짧게 끊어 씀' : '한 문단을 길게(5문장 이상) 씀';
    var tagLine = pick.tags === 'yes' ? '글 끝에 해시태그 3~5개 붙임' : '없음';

    var metricItems = [
      ['문장 길이', '평균 약 ' + avgLen + '자 (' + lengthTag + ')'],
      ['종결어미', pick.end],
      ['이모지', emojiLine],
      ['문단', paraLine],
      ['해시태그', tagLine]
    ];

    return {
      raw: key, chars: 0, sentenceCount: 0, avgLen: avgLen,
      endings: {}, ending: pick.end, endingPct: 80,
      emojiCount: emojiPer100 ? Math.max(1, Math.round(emojiPer100)) : 0,
      emojiPer100: emojiPer100, topEmojis: [],
      emojiSentPct: emojiSentPct, emojiAtEndRatio: 1,
      tags: [], commas: 0, questions: 0, excls: 0, laughs: 0,
      paraCount: 0, avgPara: pick.para === 'short' ? 60 : 180,
      topWords: [],
      typeName: lengthTag + ' ' + emojiTag + ' ' + endingTag + ' 수다형',
      dnaCode: 'DNA-' + (hashString(key) % 9000 + 1000),
      hue: hue,
      desc: pick.end + '로 ' + (pick.len === 'short' ? '짧게 끊어' : pick.len === 'mid' ? '적당한 길이로' : '길게') + ' 말하고, ' + emojiLine + ' · ' + paraLine + '.',
      emojiLine: emojiLine, emojiPosLine: emojiPosLine, paraLine: paraLine, tagLine: tagLine,
      metricItems: metricItems,
      synthetic: true
    };
  }

  /* ---------------- 상태 ---------------- */
  var profile = null;
  var purpose = 'blog';
  var lastResult = '';

  /* ---------------- 키 저장 ---------------- */
  function getKey() { try { return localStorage.getItem('writing-dna.geminiKey') || ''; } catch (e) { return ''; } }
  function setKey(k) { try { localStorage.setItem('writing-dna.geminiKey', k); } catch (e) {} }
  function refreshKeyState() {
    var k = getKey();
    els.apiKey.value = k;
    els.keyState.textContent = k
      ? '키 저장됨 (이 폰에만 저장, 서버로 안 보내져)'
      : '키가 없으면 뼈대만 만들어 줘. 키는 이 폰에만 저장돼.';
  }

  /* ---------------- 글 생성 ---------------- */
  function buildPrompt(p, topic, kind) {
    var sample = p.raw.slice(0, 1600);
    var out = '';
    out += '너는 사용자의 말투를 똑같이 따라 쓰는 대필 작가다. 아래 [문체 프로필]과 [샘플 글]을 보고, 사용자가 직접 쓴 것처럼 새 글을 써라.\n\n';
    out += '[문체 프로필]\n';
    out += '- 유형: ' + p.typeName + '\n';
    out += '- 평균 문장 길이: ' + p.avgLen + '자\n';
    out += '- 종결어미: ' + p.ending + ' (' + p.endingPct + '%)\n';
    out += '- 이모지: ' + p.emojiLine + '\n';
    out += '- 이모지 위치: ' + p.emojiPosLine + '\n';
    out += '- 문단: ' + p.paraLine + '\n';
    out += '- 해시태그: ' + p.tagLine + '\n';
    out += '- 자주 쓰는 표현: ' + (p.topWords.length ? p.topWords.map(function (x) { return x[0]; }).join(', ') : '없음') + '\n';
    out += '- 웃음 표현(ㅋㅋ/ㅎㅎ): ' + p.laughs + '회\n';
    if (typeof p.conjPerSent === 'number') out += '- 접속사: 문장당 ' + p.conjPerSent.toFixed(1) + '회' + (p.conjTop && p.conjTop.length ? ' (' + p.conjTop.slice(0, 3).map(function (x) { return x[0]; }).join(', ') + ')' : '') + '\n';
    if (typeof p.specPct === 'number') out += '- 특수문자 비율: ' + p.specPct + '% (ㅋㅋ/ㅎㅎ ' + p.laughs + '회, 느낌표 ' + p.excls + ', 물음표 ' + p.questions + ')\n';
    out += '\n';
    out += '[샘플 글]\n"""\n' + sample + '\n"""\n\n';
    out += '[요청]\n';
    out += '주제: ' + topic + '\n';
    out += '목적: ' + (kind === 'thread' ? '스레드(Threads) 게시물' : '네이버 블로그 글') + '\n\n';
    out += '[형식]\n';
    if (kind === 'thread') {
      out += '- 5~7개의 짧은 글로 나눠 쓰고, 각 글은 "---" 한 줄로 구분한다. 각 글은 280자 이내.\n';
      out += '- 첫 글은 눈길을 끄는 훅, 마지막 글은 가볍게 마무리.\n';
    } else {
      out += '- 맨 앞에 제목 한 줄, 빈 줄, 도입 문단, 소제목 2~3개와 본문, 마무리 문단 순서로 쓴다.\n';
    }
    out += '- 샘플의 말투·문장 길이·줄바꿈을 그대로 따라간다. 특히 샘플 첫 2~3문장의 리듬(문장 길이·쉼표 위치·종결어미)을 기준 삼아 새 내용을 그 말투로 쓴다.\n';
    out += '- 샘플의 이모지 개수·위치, ㅋㅋ/ㅎㅎ 사용 빈도, 해시태그 습관을 같은 비율로 맞춘다. 샘플 문장을 그대로 베끼지는 않는다.\n';
    out += '- 모르는 사실·경험·수치를 지어내지 말고, 사용자가 채워야 할 자리는 [ ]로 남겨 둔다.\n';
    out += '- 설명이나 머리말 없이 결과 글만 출력한다.';
    return out;
  }

  function localDraft(p, topic, kind) {
    var intro = {
      '해요체': '오늘은 ' + topic + '에 대해 얘기해 볼게요.',
      '합쇼체': '오늘은 ' + topic + '에 대해 말씀드리겠습니다.',
      '평서체': '오늘은 ' + topic + '에 대해 쓴다.',
      '반말': '오늘은 ' + topic + ' 얘기 좀 해 볼게.',
      '음슴체': topic + ' 관련 기록함.'
    }[p.ending] || ('오늘은 ' + topic + '에 대해 쓴다.');

    if (kind === 'thread') {
      return '[훅] ' + topic + ' — 여기 한 줄로 궁금하게\n\n---\n\n' + intro + ' [첫 번째 내용]\n\n---\n\n[두 번째 내용: 겪은 일이나 생각]\n\n---\n\n[세 번째 내용: 꿀팁이나 결론]\n\n---\n\n마무리 한 줄 ' + (p.emojiCount ? (p.topEmojis.length ? p.topEmojis[0][0] : '😊') : '');
    }
    return '제목: ' + topic + '\n\n' + intro + '\n\n[도입: 왜 이 글을 쓰게 됐는지 한두 문단]\n\n' +
      '소제목 1\n[내용]\n\n소제목 2\n[내용]\n\n소제목 3\n[내용]\n\n[마무리: 오늘의 한 줄]';
  }

  function callGemini(key, prompt) {
    var models = ['gemini-2.5-flash', 'gemini-2.0-flash'];
    var i = 0;
    function attempt() {
      var model = models[i];
      var url = 'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent?key=' + encodeURIComponent(key);
      return fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contents: [{ parts: [{ text: prompt }] }],
          generationConfig: { temperature: 0.95, maxOutputTokens: 2048 }
        })
      }).then(function (res) {
        if (!res.ok) {
          return res.text().then(function (t) {
            var msg = t;
            try { var j = JSON.parse(t); msg = (j.error && j.error.message) || t; } catch (e) {}
            var err = new Error(msg);
            err.status = res.status;
            throw err;
          });
        }
        return res.json();
      }).then(function (data) {
        var parts = (data.candidates && data.candidates[0] && data.candidates[0].content && data.candidates[0].content.parts) || [];
        var text = parts.map(function (x) { return x.text || ''; }).join('').trim();
        if (!text) throw new Error('빈 응답이 왔어요. 다시 시도해 주세요.');
        return text;
      }).catch(function (e) {
        if ((e.status === 404 || e.status === 400) && i < models.length - 1) { i++; return attempt(); }
        throw e;
      });
    }
    return attempt();
  }

  function setResult(text, isNote) {
    lastResult = text;
    els.result.textContent = text;
    els.result.classList.remove('loading');
    if (isNote) els.result.classList.add('loading');
    applyResultStyle();
    els.resultSection.classList.remove('hidden');
  }

  function generate() {
    var topic = els.topic.value.trim();
    if (!topic) { els.err2.textContent = '주제를 한 줄 적어 줘.'; els.topic.focus(); return; }
    if (!profile) { els.err2.textContent = '먼저 내 글을 분석해 줘.'; return; }
    els.err2.textContent = '';
    els.copyMsg.textContent = '';

    var key = getKey();
    var btn = els.writeBtn;
    btn.disabled = true;

    if (!key) {
      var draft = localDraft(profile, topic, purpose);
      setResult('※ 지금은 키 없이 만든 뼈대야. 제미나이 키를 넣으면 말투까지 입혀서 완성해 줘.\n\n' + draft, true);
      btn.disabled = false;
      return;
    }

    setResult('내 말투로 쓰는 중...', true);
    btn.textContent = '쓰는 중...';

    var prompt = buildPrompt(profile, topic, purpose);
    callGemini(key, prompt).then(function (text) {
      setResult(text, false);
      els.copyMsg.textContent = '다른 주제로 또 써도 돼 — 이 말투 그대로 써 줄게.';
    }).catch(function (e) {
      var m = e && e.message ? e.message : String(e);
      var pretty = '글을 쓰지 못했어요: ' + m;
      if (e && e.status === 400 && /API key/i.test(m)) pretty = 'API 키가 올바르지 않은 것 같아요. 다시 확인해 줘.';
      else if (e && e.status === 429) pretty = '지금은 무료 한도를 다 쓴 것 같아요. 잠시 뒤에 다시 해 봐요.';
      else if (e && e.status === 403) pretty = 'API 키에 권한이 없어요. 키를 다시 확인해 줘.';
      setResult(pretty, true);
    }).then(function () {
      btn.disabled = false;
      btn.textContent = '이 말투로 써줘';
    });
  }

  /* ---------------- 이벤트 ---------------- */
  els.sampleBtn.addEventListener('click', function () {
    els.text.value = SAMPLE;
    els.err1.textContent = '';
  });

  els.modeChips.addEventListener('click', function (e) {
    var b = e.target.closest('[data-mode]');
    if (!b) return;
    els.modeChips.querySelectorAll('.chip').forEach(function (c) { c.classList.toggle('on', c === b); });
    var mode = b.getAttribute('data-mode');
    els.pasteBox.classList.toggle('hidden', mode !== 'paste');
    els.pickBox.classList.toggle('hidden', mode !== 'pick');
    els.err1.textContent = '';
  });

  els.pickBox.addEventListener('click', function (e) {
    var b = e.target.closest('[data-v]');
    if (!b) return;
    var group = b.closest('[data-pick]');
    if (!group) return;
    pick[group.getAttribute('data-pick')] = b.getAttribute('data-v');
    group.querySelectorAll('.chip').forEach(function (c) { c.classList.toggle('on', c === b); });
  });

  els.pickBtn.addEventListener('click', function () {
    profile = buildPickedProfile();
    renderProfile(profile);
    els.writeSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  els.analyzeBtn.addEventListener('click', function () {
    els.err1.textContent = '';
    var p = analyze(els.text.value);
    if (!p) { els.err1.textContent = '글이 너무 짧아. 두세 문장 이상 붙여넣어 줘.'; return; }
    profile = p;
    renderProfile(p);
    els.writeSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  document.querySelectorAll('[data-font]').forEach(function (b) {
    b.addEventListener('click', function () {
      prefs.font = b.getAttribute('data-font');
      savePrefs(); syncPrefButtons();
    });
  });
  document.querySelectorAll('[data-size]').forEach(function (b) {
    b.addEventListener('click', function () {
      prefs.size = b.getAttribute('data-size');
      savePrefs(); syncPrefButtons();
    });
  });

  els.purposeChips.addEventListener('click', function (e) {
    var b = e.target.closest('[data-purpose]');
    if (!b) return;
    purpose = b.getAttribute('data-purpose');
    els.purposeChips.querySelectorAll('.chip').forEach(function (c) { c.classList.toggle('on', c === b); });
  });

  els.saveKey.addEventListener('click', function () {
    var k = els.apiKey.value.trim();
    setKey(k);
    refreshKeyState();
    els.copyMsg.textContent = k ? '키 저장했어.' : '키를 비웠어.';
  });

  els.writeBtn.addEventListener('click', generate);
  els.regenBtn.addEventListener('click', generate);

  els.copyBtn.addEventListener('click', function () {
    if (!lastResult) return;
    var done = function () { els.copyMsg.textContent = '복사했어! 어디든 붙여넣어 보면 돼.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(lastResult).then(done).catch(function () { fallbackCopy(lastResult); done(); });
    } else { fallbackCopy(lastResult); done(); }
  });

  function fallbackCopy(t) {
    var ta = document.createElement('textarea');
    ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
  }

  /* ---------------- 음성 인식 (말로 입력) ---------------- */
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  var rec = null, recBtn = null, recBase = '';

  function stopRec() {
    if (rec) { try { rec.stop(); } catch (e) {} }
    if (recBtn) recBtn.classList.remove('listening');
    rec = null; recBtn = null;
  }

  function startRec(btn, target, errEl) {
    if (!SR) {
      errEl.textContent = '이 브라우저는 음성인식을 지원하지 않아. 아이폰 키보드의 🎤 버튼을 눌러 써 봐.';
      return;
    }
    var same = recBtn === btn;
    stopRec();
    if (same) return;
    try { rec = new SR(); } catch (e) { errEl.textContent = '음성인식을 시작하지 못했어.'; return; }
    rec.lang = 'ko-KR';
    rec.continuous = true;
    rec.interimResults = true;
    recBtn = btn;
    recBase = target.value || '';
    btn.classList.add('listening');
    errEl.textContent = '듣고 있어… 말해 줘';

    rec.onresult = function (e) {
      var text = '';
      for (var i = 0; i < e.results.length; i++) text += e.results[i][0].transcript;
      var base = recBase.trim();
      target.value = base ? base + ' ' + text : text;
    };
    rec.onerror = function (e) {
      var map = { 'not-allowed': '마이크 권한이 필요해요. 직접 입력해 주세요.', 'no-speech': '잘 못 들었어요. 다시 말하거나, 직접 입력해 주세요.', 'service-not-allowed': '지금은 음성인식을 쓸 수 없어요. 직접 입력해 주세요.' };
      errEl.textContent = map[e.error] || ('음성인식 오류: ' + e.error);
    };
    rec.onend = function () {
      if (recBtn) recBtn.classList.remove('listening');
      rec = null; recBtn = null;
      if (errEl.textContent === '듣고 있어… 말해 줘') errEl.textContent = '';
    };
    try { rec.start(); } catch (e) { errEl.textContent = '음성인식을 시작하지 못했어.'; }
  }

  if (els.micSampleBtn) els.micSampleBtn.addEventListener('click', function () { startRec(els.micSampleBtn, els.text, els.err1); });
  if (els.micTopicBtn) els.micTopicBtn.addEventListener('click', function () { startRec(els.micTopicBtn, els.topic, els.err2); });


  /* ---------------- 공유 카드 ---------------- */
  function wrapLines(c, text, maxWidth) {
    var lines = [], line = '';
    for (var i = 0; i < text.length; i++) {
      var ch = text[i];
      if (ch === '\n') { lines.push(line); line = ''; continue; }
      if (c.measureText(line + ch).width > maxWidth && line) { lines.push(line); line = ch; }
      else line += ch;
    }
    if (line) lines.push(line);
    return lines;
  }

  function drawCard() {
    if (!profile) return;
    var cv = els.cardCanvas, c = cv.getContext('2d');
    var W = 1080, H = 1350, p = profile;
    c.clearRect(0, 0, W, H);

    var bg = c.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#0a0d1e'); bg.addColorStop(0.55, '#141a3d'); bg.addColorStop(1, '#06070f');
    c.fillStyle = bg; c.fillRect(0, 0, W, H);

    var g1 = c.createRadialGradient(W * 0.15, H * 0.1, 10, W * 0.15, H * 0.1, W * 0.8);
    g1.addColorStop(0, 'rgba(124,92,255,0.55)'); g1.addColorStop(1, 'rgba(124,92,255,0)');
    c.fillStyle = g1; c.fillRect(0, 0, W, H);
    var g2 = c.createRadialGradient(W * 0.9, H * 0.85, 10, W * 0.9, H * 0.85, W * 0.8);
    g2.addColorStop(0, 'rgba(34,211,238,0.35)'); g2.addColorStop(1, 'rgba(34,211,238,0)');
    c.fillStyle = g2; c.fillRect(0, 0, W, H);

    // brand
    c.fillStyle = 'rgba(242,245,255,0.92)';
    c.font = '800 34px -apple-system, "Apple SD Gothic Neo", sans-serif';
    c.textAlign = 'left'; c.textBaseline = 'alphabetic';
    c.fillText('Writing DNA', 72, 104);
    c.font = '700 26px -apple-system, sans-serif';
    c.fillStyle = '#22d3ee';
    c.textAlign = 'right';
    c.fillText(p.dnaCode, W - 72, 104);

    // fingerprint rings
    var cx = W / 2, cy = 470, radius = 300;
    var rings = Math.max(14, Math.min(26, 28 - Math.round(p.avgLen / 4)));
    var seed = hashString(p.raw) % 9973;
    var rnd = function () { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; };
    for (var i = rings; i >= 1; i--) {
      var rr = radius * (i / rings);
      c.beginPath();
      var start = rnd() * Math.PI * 2, sweep = Math.PI * (1.2 + rnd() * 0.8), drawn = 0, a = start, first = true;
      while (drawn < sweep) {
        var step = 0.07;
        var wob = 1 + 0.055 * Math.sin(a * 3 + i * 0.6 + p.avgLen * 0.12) + 0.04 * Math.sin(a * 5 - i * 0.4);
        var x = cx + Math.cos(a) * rr * wob, y = cy + Math.sin(a) * rr * wob;
        if (first) { c.moveTo(x, y); first = false; } else c.lineTo(x, y);
        a += step; drawn += step;
      }
      c.strokeStyle = 'hsla(' + ((p.hue + i * 3) % 360) + ', 85%, ' + (66 - Math.round(i * 1.1)) + '%, ' + (0.4 + 0.45 * (i / rings)) + ')';
      c.lineWidth = i % 4 === 0 ? 7 : 4;
      c.lineCap = 'round';
      c.stroke();
    }
    var dots = Math.min(10, p.emojiCount || 0);
    for (var d = 0; d < dots; d++) {
      var ang = (d / Math.max(1, dots)) * Math.PI * 2 + 0.4;
      var dr = 110 + (d % 3) * 34;
      c.beginPath();
      c.arc(cx + Math.cos(ang) * dr, cy + Math.sin(ang) * dr, 11, 0, Math.PI * 2);
      c.fillStyle = 'hsla(' + ((p.hue + d * 14) % 360) + ', 95%, 72%, 0.95)';
      c.fill();
    }
    c.beginPath(); c.arc(cx, cy, 40, 0, Math.PI * 2);
    c.fillStyle = 'hsla(' + p.hue + ', 90%, 62%, 1)'; c.fill();
    c.fillStyle = '#06070f'; c.font = '800 26px -apple-system, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('DNA', cx, cy + 1);

    // type name
    c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    c.fillStyle = '#ffffff';
    c.font = '800 78px -apple-system, "Apple SD Gothic Neo", sans-serif';
    var lines = wrapLines(c, p.typeName, W - 160);
    var ty = 900;
    lines.slice(0, 2).forEach(function (ln) { c.fillText(ln, cx, ty); ty += 92; });

    // metric line
    c.fillStyle = 'rgba(210,220,255,0.85)';
    c.font = '600 32px -apple-system, "Apple SD Gothic Neo", sans-serif';
    var bits = ['문장 평균 ' + p.avgLen + '자', '이모지 ' + p.emojiSentPct + '%', p.tags.length ? '해시태그 ' + p.tags.length + '개' : '해시태그 없음'];
    c.fillText(bits.join('  ·  '), cx, Math.min(H - 170, ty + 24));

    // footer
    c.fillStyle = 'rgba(160,172,214,0.85)';
    c.font = '600 28px -apple-system, "Apple SD Gothic Neo", sans-serif';
    c.fillText('당신의 글쓰기 DNA는?', cx, H - 76);

    els.cardModal.classList.remove('hidden');
  }

  function cardBlob() {
    return new Promise(function (resolve) { els.cardCanvas.toBlob(resolve, 'image/png'); });
  }

  if (els.cardBtn) els.cardBtn.addEventListener('click', drawCard);
  if (els.cardClose) els.cardClose.addEventListener('click', function () { els.cardModal.classList.add('hidden'); });
  if (els.cardModal) els.cardModal.addEventListener('click', function (e) { if (e.target === els.cardModal) els.cardModal.classList.add('hidden'); });
  if (els.cardSave) els.cardSave.addEventListener('click', function () {
    cardBlob().then(function (blob) {
      if (!blob) return;
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url; a.download = 'writing-dna-card.png';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
    });
  });
  if (els.cardShare) els.cardShare.addEventListener('click', function () {
    if (!navigator.share) { els.cardSave.click(); return; }
    cardBlob().then(function (blob) {
      if (!blob) return;
      var file = new File([blob], 'writing-dna-card.png', { type: 'image/png' });
      var nav = navigator;
      if (nav.canShare && nav.canShare({ files: [file] })) {
        nav.share({ files: [file], title: 'Writing DNA', text: '내 글쓰기 DNA는 ' + (profile ? profile.typeName : '') }).catch(function () {});
      } else {
        nav.share({ title: 'Writing DNA', text: '내 글쓰기 DNA는 ' + (profile ? profile.typeName : '') + ' — Writing DNA' }).catch(function () {});
      }
    });
  });


  /* ---------------- 초안 공유 미리보기 ---------------- */
  if (els.shareBtn) els.shareBtn.addEventListener('click', function () {
    if (!lastResult) return;
    els.shareText.value = lastResult;
    els.shareModal.classList.remove('hidden');
  });
  if (els.shareCancel) els.shareCancel.addEventListener('click', function () { els.shareModal.classList.add('hidden'); });
  if (els.shareModal) els.shareModal.addEventListener('click', function (e) { if (e.target === els.shareModal) els.shareModal.classList.add('hidden'); });
  if (els.shareGo) els.shareGo.addEventListener('click', function () {
    var text = (els.shareText.value || '').trim();
    if (!text) return;
    els.shareModal.classList.add('hidden');
    if (navigator.share) {
      navigator.share({ title: 'Writing DNA', text: text }).then(function () {
        els.copyMsg.textContent = '공유했어요. 내 말투로 쓴 새 글이 나갔어요.';
      }).catch(function () {
        els.copyMsg.textContent = '괜찮아요. 초안은 그대로 남아 있어요.';
      });
    } else {
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).catch(function () {});
      els.copyMsg.textContent = '복사했어요! 어디든 붙여넣어 보내면 돼.';
    }
  });

  refreshKeyState();
  applyResultStyle();
})();
