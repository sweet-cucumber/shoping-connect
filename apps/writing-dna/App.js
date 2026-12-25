import React, { useState, useEffect, useMemo, useRef, useCallback } from 'react';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import {
  ScrollView, View, Text, TextInput, TouchableOpacity, StyleSheet,
  Platform, KeyboardAvoidingView, Share, ActivityIndicator, Linking
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import * as Clipboard from 'expo-clipboard';
import * as Haptics from 'expo-haptics';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { ExpoSpeechRecognitionModule, useSpeechRecognitionEvent } from 'expo-speech-recognition';
import Svg, { Path, Circle } from 'react-native-svg';

/* ------------------------------------------------------------------ */
/*  상수                                                               */
/* ------------------------------------------------------------------ */
const C = {
  bg: '#0B1020', card: '#121929', inside: '#0B1020', border: '#26314F', border2: '#2E3A5E',
  text: '#EEF2FF', sub: '#9AA5C9', dim: '#7F8BB0', accent: '#5BD6FF', purple: '#9B8CFF', err: '#FF8C8C'
};

const GRAD = ['#9B8CFF', '#5BD6FF'];

const SAMPLE = '오늘은 진짜 아무것도 안 한 날이다.\n\n' +
  '아침에 일어나서 커피 내리고, 창문 열고, 멍하니 바깥 좀 봤다 ㅋㅋㅋ\n' +
  '솔직히 생산성 말하면 F인데... 그냥 쉬는 날도 있어야지!\n\n' +
  '그런데 저녁에 문득 생각난 건, "아 나 요즘 너무 급하게 살고 있나?" 하는 거였다.\n' +
  '남들이 다 뭐 해내고 있는 거 같아서 조급해지는데, 사실 나도 나만의 속도로 가고 있더라 ㅎㅎ\n\n' +
  '오늘의 한 줄: 쉬는 것도 실력이다 😊\n\n' +
  '#일상 #자취 #주말';

const STOP = {
  '그리고': 1, '그런데': 1, '그래서': 1, '하지만': 1, '정말': 1, '너무': 1, '내가': 1, '근데': 1, '그냥': 1,
  '이거': 1, '그거': 1, '저거': 1, '있는': 1, '없는': 1, '하는': 1, '되는': 1, '같은': 1, '해서': 1,
  '하면': 1, '에서': 1, '으로': 1, '까지': 1, '부터': 1, '때문': 1, '우리': 1, '자기': 1, '하나': 1,
  '다시': 1, '조금': 1, '많이': 1, '이런': 1, '그런': 1, '어떤': 1, '때는': 1, '거는': 1, '것도': 1,
  '수도': 1, '없다': 1, '있다': 1, '한다': 1, '했다': 1, '이다': 1, '아니다': 1, '그것': 1, '이것': 1
};

const PICK_GROUPS = [
  { key: 'end', label: '말투', options: [['해요체', '해요체 (다정)'], ['반말', '반말 (털털)'], ['합쇼체', '합쇼체 (단정)'], ['음슴체', '음슴체 (건조)']] },
  { key: 'len', label: '문장 길이', options: [['short', '짧게 끊기'], ['mid', '보통'], ['long', '길게 술술']] },
  { key: 'emoji', label: '이모지', options: [['many', '많이'], ['some', '가끔'], ['none', '안 씀']] },
  { key: 'para', label: '문단', options: [['short', '짧게 끊기'], ['long', '길게']] },
  { key: 'tags', label: '해시태그', options: [['yes', '붙임'], ['no', '안 붙임']] }
];
const PICK_DEFAULTS = { end: '해요체', len: 'mid', emoji: 'some', para: 'short', tags: 'yes' };
const FONT_SIZES = { s: 14, m: 16, l: 18 };
const LINE_HEIGHTS = { s: 24, m: 28, l: 32 };

const EMOJI_RE = /\p{Extended_Pictographic}/gu;
const EMOJI_END_RE = /\p{Extended_Pictographic}\s*$/u;

/* ------------------------------------------------------------------ */
/*  유틸                                                               */
/* ------------------------------------------------------------------ */
function hashString(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return Math.abs(h) % 1000000;
}
function mean(arr) { return arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0; }
function pct(n, d) { return d ? Math.round(n / d * 100) : 0; }

function hslToHex(h, s, l) {
  h = ((h % 360) + 360) % 360; s /= 100; l /= 100;
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs((h / 60) % 2 - 1));
  const m = l - c / 2;
  let r = 0, g = 0, b = 0;
  if (h < 60) { r = c; g = x; } else if (h < 120) { r = x; g = c; }
  else if (h < 180) { g = c; b = x; } else if (h < 240) { g = x; b = c; }
  else if (h < 300) { r = x; b = c; } else { r = c; b = x; }
  const to = (v) => Math.round((v + m) * 255).toString(16).padStart(2, '0');
  return '#' + to(r) + to(g) + to(b);
}

/* ------------------------------------------------------------------ */
/*  분석                                                               */
/* ------------------------------------------------------------------ */
function analyze(text) {
  const raw = text.trim();
  if (raw.replace(/\s/g, '').length < 30) return null;

  const chars = raw.replace(/\s/g, '').length;
  const sentences = raw.split(/[.!?…]+|\n+/).map(s => s.trim())
    .filter(s => s.replace(/\s/g, '').length >= 2);
  if (!sentences.length) sentences.push(raw);
  const lens = sentences.map(s => s.replace(/\s/g, '').length);
  const avgLen = Math.round(mean(lens));
  const sentenceCount = sentences.length;

  // 종결어미
  const endings = { '해요체': 0, '합쇼체': 0, '반말': 0, '음슴체': 0, '평서체': 0 };
  sentences.forEach(s => {
    const t = s.replace(EMOJI_RE, '').replace(/[\s.!?…~ㅋㅎ]+$/g, '').trim();
    if (/(습니다|니다|십시오|시오)$/.test(t)) endings['합쇼체']++;
    else if (/(요|죠)$/.test(t)) endings['해요체']++;
    else if (/(음|함|임|됨)$/.test(t)) endings['음슴체']++;
    else if (/다$/.test(t)) endings['평서체']++;
    else if (/(어|아|지|네|자|까|잖아|거든|는데|던데|거야|할래|해|돼|줘|봐|야|와|가|라)$/.test(t)) endings['반말']++;
  });
  const endSorted = Object.keys(endings).sort((a, b) => endings[b] - endings[a]);
  const ending = endings[endSorted[0]] > 0 ? endSorted[0] : '평서체';
  let recognized = 0;
  Object.keys(endings).forEach(k => { recognized += endings[k]; });
  const endingPct = pct(endings[ending], recognized || sentenceCount);

  // 이모지
  const emojis = raw.match(EMOJI_RE) || [];
  const emojiCount = emojis.length;
  const emojiFreq = {};
  emojis.forEach(e => { emojiFreq[e] = (emojiFreq[e] || 0) + 1; });
  const topEmojis = Object.keys(emojiFreq).sort((a, b) => emojiFreq[b] - emojiFreq[a])
    .slice(0, 5).map(e => [e, emojiFreq[e]]);
  const emojiPer100 = chars ? emojiCount / chars * 100 : 0;
  let emojiSents = 0, emojiAtEnd = 0;
  sentences.forEach(s => {
    if (!s.match(EMOJI_RE)) return;
    emojiSents++;
    if (EMOJI_END_RE.test(s)) emojiAtEnd++;
  });
  const emojiSentPct = pct(emojiSents, sentenceCount);
  const emojiAtEndRatio = emojiSents ? emojiAtEnd / emojiSents : 0;

  const tags = raw.match(/#[^\s#]+/g) || [];
  const commas = (raw.match(/,/g) || []).length;
  const questions = (raw.match(/\?/g) || []).length;
  const excls = (raw.match(/!/g) || []).length;
  const laughs = (raw.match(/ㅋ/g) || []).length + (raw.match(/ㅎ/g) || []).length;

  const paras = raw.split(/\n\s*\n/).map(s => s.trim()).filter(Boolean);
  const avgPara = paras.length ? Math.round(mean(paras.map(p => p.replace(/\s/g, '').length))) : chars;

  const tokens = raw.replace(EMOJI_RE, ' ').match(/[\p{L}\p{N}]{2,}/gu) || [];
  const freq = {};
  tokens.forEach(t => { if (STOP[t] === 1) return; freq[t] = (freq[t] || 0) + 1; });
  const topWords = Object.keys(freq).filter(w => freq[w] >= 2)
    .sort((a, b) => freq[b] - freq[a]).slice(0, 5).map(w => [w, freq[w]]);

  const lengthTag = avgLen < 16 ? '짧게 끊는' : avgLen < 30 ? '리듬 타는' : '길게 흐르는';
  const emojiTag = emojiPer100 >= 1.2 ? '이모지 뿌리는' : emojiPer100 >= 0.2 ? '이모지 얹는' : '이모지 절제하는';
  const endingTag = { '해요체': '다정한', '합쇼체': '단정한', '평서체': '차분한', '반말': '털털한', '음슴체': '건조한' }[ending] || '담백한';
  const typeName = `${lengthTag} ${emojiTag} ${endingTag} 수다형`;
  const dnaCode = 'DNA-' + (hashString(raw) % 9000 + 1000);
  const hue = { '해요체': 32, '합쇼체': 215, '평서체': 190, '반말': 150, '음슴체': 270 }[ending] || 200;

  const desc = ending + '로 ' + (avgLen < 16 ? '짧게 끊어' : avgLen < 30 ? '적당한 길이로' : '길게') + ' 말하고, ' +
    (emojiCount
      ? '문장의 ' + emojiSentPct + '%에 이모지를 ' + (emojiAtEndRatio >= 0.5 ? '끝에 붙이는' : '중간에 섞는') + ' 타입'
      : '이모지를 거의 안 쓰는 타입') +
    (tags.length ? ' · 해시태그 ' + tags.length + '개를 다는 편' : ' · 해시태그는 잘 안 씀') + '.';

  const emojiLine = emojiCount
    ? '100자당 ' + emojiPer100.toFixed(1) + '개, 문장의 ' + emojiSentPct + '%에 사용' + (topEmojis.length ? ' / 자주 쓰는 이모지: ' + topEmojis.map(x => x[0]).join(' ') : '')
    : '거의 안 씀';
  const emojiPosLine = emojiCount ? (emojiAtEndRatio >= 0.5 ? '문장 끝에 붙이는 편' : '문장 중간에 섞는 편') : '안 씀';
  const paraLine = '평균 ' + avgPara + '자, 문단 ' + paras.length + '개';
  const tagLine = tags.length ? tags.slice(0, 5).join(' ') : '없음';

  const metricItems = [];
  metricItems.push(['문장 길이', '평균 ' + avgLen + '자 · 문장 ' + sentenceCount + '개 (' + (avgLen < 16 ? '짧음' : avgLen < 30 ? '보통' : '긺') + ')']);
  metricItems.push(['종결어미', ending + ' ' + endingPct + '%']);
  metricItems.push(['이모지', emojiLine]);
  if (emojiCount) metricItems.push(['이모지 위치', emojiPosLine]);
  metricItems.push(['문단', paraLine]);
  metricItems.push(['해시태그', tags.length ? tags.length + '개 (' + tags.slice(0, 4).join(' ') + ')' : '없음']);
  if (laughs || topWords.length) {
    const bits = [];
    if (laughs) bits.push('ㅋㅋ/ㅎㅎ ' + laughs + '회');
    if (topWords.length) bits.push('자주 쓰는 말: ' + topWords.map(x => x[0] + '(' + x[1] + ')').join(', '));
    metricItems.push(['말버릇', bits.join(' · ')]);
  }

  return {
    raw, chars, sentenceCount, avgLen, endings, ending, endingPct,
    emojiCount, emojiPer100, topEmojis, emojiSentPct, emojiAtEndRatio,
    tags, commas, questions, excls, laughs, paraCount: paras.length, avgPara, topWords,
    typeName, dnaCode, hue, desc, emojiLine, emojiPosLine, paraLine, tagLine, metricItems
  };
}

/* ------------------------------------------------------------------ */
/*  직접 고르기 프로필                                                  */
/* ------------------------------------------------------------------ */
function buildPickedProfile(pick) {
  const avgLen = { short: 12, mid: 20, long: 34 }[pick.len] || 20;
  const emojiPer100 = { many: 2.4, some: 0.6, none: 0 }[pick.emoji] || 0;
  const emojiSentPct = { many: 55, some: 20, none: 0 }[pick.emoji] || 0;
  const lengthTag = { short: '짧게 끊는', mid: '리듬 타는', long: '길게 흐르는' }[pick.len];
  const emojiTag = { many: '이모지 뿌리는', some: '이모지 얹는', none: '이모지 절제하는' }[pick.emoji];
  const endingTag = { '해요체': '다정한', '합쇼체': '단정한', '평서체': '차분한', '반말': '털털한', '음슴체': '건조한' }[pick.end] || '담백한';
  const hue = { '해요체': 32, '합쇼체': 215, '평서체': 190, '반말': 150, '음슴체': 270 }[pick.end] || 200;
  const key = 'pick:' + pick.end + '|' + pick.len + '|' + pick.emoji + '|' + pick.para + '|' + pick.tags;

  const emojiLine = pick.emoji === 'many'
    ? '이모지를 자주 씀 (문장의 절반 정도에 1~2개)'
    : pick.emoji === 'some' ? '가끔 포인트로 씀 (다섯 문장에 한 번꼴)' : '거의 안 씀';
  const emojiPosLine = pick.emoji === 'none' ? '안 씀' : '문장 끝에 붙이는 편';
  const paraLine = pick.para === 'short' ? '2~3문장씩 짧게 끊어 씀' : '한 문단을 길게(5문장 이상) 씀';
  const tagLine = pick.tags === 'yes' ? '글 끝에 해시태그 3~5개 붙임' : '없음';

  const metricItems = [
    ['문장 길이', '평균 약 ' + avgLen + '자 (' + lengthTag + ')'],
    ['종결어미', pick.end],
    ['이모지', emojiLine],
    ['문단', paraLine],
    ['해시태그', tagLine]
  ];

  return {
    raw: key, chars: 0, sentenceCount: 0, avgLen, endings: {}, ending: pick.end, endingPct: 80,
    emojiCount: emojiPer100 ? Math.max(1, Math.round(emojiPer100)) : 0,
    emojiPer100, topEmojis: [], emojiSentPct, emojiAtEndRatio: 1,
    tags: [], commas: 0, questions: 0, excls: 0, laughs: 0,
    paraCount: 0, avgPara: pick.para === 'short' ? 60 : 180, topWords: [],
    typeName: lengthTag + ' ' + emojiTag + ' ' + endingTag + ' 수다형',
    dnaCode: 'DNA-' + (hashString(key) % 9000 + 1000),
    hue,
    desc: pick.end + '로 ' + (pick.len === 'short' ? '짧게 끊어' : pick.len === 'mid' ? '적당한 길이로' : '길게') + ' 말하고, ' + emojiLine + ' · ' + paraLine + '.',
    emojiLine, emojiPosLine, paraLine, tagLine, metricItems, synthetic: true
  };
}

/* ------------------------------------------------------------------ */
/*  지문 무늬 (SVG)                                                    */
/* ------------------------------------------------------------------ */
function fingerprintData(p) {
  const cx = 60, cy = 60;
  const rings = Math.max(14, Math.min(26, 28 - Math.round(p.avgLen / 4)));
  const baseR = 49;
  let seed = hashString(p.raw) % 9973;
  const rnd = () => { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; };
  const paths = [];
  const hue = p.hue;
  for (let i = rings; i >= 1; i--) {
    const rr = baseR * (i / rings);
    let d = '';
    const start = rnd() * Math.PI * 2;
    const sweep = Math.PI * (1.2 + rnd() * 0.8);
    let drawn = 0, a = start, first = true;
    while (drawn < sweep) {
      const step = 0.22;
      const wob = 1 + 0.055 * Math.sin(a * 3 + i * 0.6 + p.avgLen * 0.12) + 0.04 * Math.sin(a * 5 - i * 0.4);
      const r2 = rr * wob;
      const x = cx + Math.cos(a) * r2;
      const y = cy + Math.sin(a) * r2;
      d += (first ? 'M' : 'L') + x.toFixed(1) + ' ' + y.toFixed(1);
      first = false;
      a += step; drawn += step;
    }
    paths.push({
      d,
      color: hslToHex((hue + i * 3) % 360, 85, 66 - Math.round(i * 1.1)),
      w: i % 4 === 0 ? 1.6 : 1,
      opacity: 0.35 + 0.4 * (i / rings)
    });
  }
  const dots = [];
  const n = Math.min(10, p.emojiCount || 0);
  for (let k = 0; k < n; k++) {
    const ang = (k / Math.max(1, n)) * Math.PI * 2 + 0.4;
    const dr = 20 + (k % 3) * 7;
    dots.push({ x: cx + Math.cos(ang) * dr, y: cy + Math.sin(ang) * dr, color: hslToHex((hue + k * 14) % 360, 95, 72) });
  }
  return { paths, dots, hue };
}

function Fingerprint({ profile }) {
  const data = useMemo(() => fingerprintData(profile), [profile]);
  return (
    <View style={styles.fpBox}>
      <Svg width={128} height={128} viewBox="0 0 120 120">
        {data.paths.map((p, i) => (
          <Path key={i} d={p.d} stroke={p.color} strokeWidth={p.w} opacity={p.opacity} fill="none" strokeLinecap="round" />
        ))}
        {data.dots.map((d, i) => (
          <Circle key={'d' + i} cx={d.x} cy={d.y} r={2} fill={d.color} />
        ))}
        <Circle cx={60} cy={60} r={8} fill={hslToHex(data.hue, 90, 62)} />
        <Circle cx={60} cy={60} r={4} fill="#0B1020" />
      </Svg>
    </View>
  );
}

/* ------------------------------------------------------------------ */
/*  글 생성                                                            */
/* ------------------------------------------------------------------ */
function buildPrompt(p, topic, kind) {
  const sample = p.raw.slice(0, 1600);
  let out = '';
  out += '너는 사용자의 말투를 똑같이 따라 쓰는 대필 작가다. 아래 [문체 프로필]과 [샘플 글]을 보고, 사용자가 직접 쓴 것처럼 새 글을 써라.\n\n';
  out += '[문체 프로필]\n';
  out += '- 유형: ' + p.typeName + '\n';
  out += '- 평균 문장 길이: ' + p.avgLen + '자\n';
  out += '- 종결어미: ' + p.ending + ' (' + p.endingPct + '%)\n';
  out += '- 이모지: ' + p.emojiLine + '\n';
  out += '- 이모지 위치: ' + p.emojiPosLine + '\n';
  out += '- 문단: ' + p.paraLine + '\n';
  out += '- 해시태그: ' + p.tagLine + '\n';
  out += '- 자주 쓰는 표현: ' + (p.topWords.length ? p.topWords.map(x => x[0]).join(', ') : '없음') + '\n';
  out += '- 웃음 표현(ㅋㅋ/ㅎㅎ): ' + p.laughs + '회\n\n';
  if (p.synthetic) {
    out += '[문체 지시]\n사용자가 직접 고른 취향이다. 위 프로필의 말투·문장 길이·이모지·문단·해시태그 설정을 정확히 지켜라.\n\n';
  } else {
    out += '[샘플 글]\n"""\n' + sample + '\n"""\n\n';
  }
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
  out += '- 위 프로필의 말투·문장 길이·이모지 습관·줄바꿈을 그대로 따라간다. 샘플 문장을 그대로 베끼지 말고 새 내용을 그 말투로 쓴다.\n';
  out += '- 모르는 사실·경험·수치를 지어내지 말고, 사용자가 채워야 할 자리는 [ ]로 남겨 둔다.\n';
  out += '- 설명이나 머리말 없이 결과 글만 출력한다.';
  return out;
}

function localDraft(p, topic, kind) {
  const intro = {
    '해요체': '오늘은 ' + topic + '에 대해 얘기해 볼게요.',
    '합쇼체': '오늘은 ' + topic + '에 대해 말씀드리겠습니다.',
    '평서체': '오늘은 ' + topic + '에 대해 쓴다.',
    '반말': '오늘은 ' + topic + ' 얘기 좀 해 볼게.',
    '음슴체': topic + ' 관련 기록함.'
  }[p.ending] || ('오늘은 ' + topic + '에 대해 쓴다.');

  if (kind === 'thread') {
    const e = p.emojiCount ? (p.topEmojis.length ? p.topEmojis[0][0] : '😊') : '';
    return '[훅] ' + topic + ' — 여기 한 줄로 궁금하게\n\n---\n\n' + intro + ' [첫 번째 내용]\n\n---\n\n[두 번째 내용: 겪은 일이나 생각]\n\n---\n\n[세 번째 내용: 꿀팁이나 결론]\n\n---\n\n마무리 한 줄 ' + e;
  }
  return '제목: ' + topic + '\n\n' + intro + '\n\n[도입: 왜 이 글을 쓰게 됐는지 한두 문단]\n\n' +
    '소제목 1\n[내용]\n\n소제목 2\n[내용]\n\n소제목 3\n[내용]\n\n[마무리: 오늘의 한 줄]';
}

async function callGemini(key, prompt) {
  const models = ['gemini-2.5-flash', 'gemini-2.0-flash'];
  let i = 0;
  const attempt = async () => {
    const model = models[i];
    const url = 'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent?key=' + encodeURIComponent(key);
    let res;
    try {
      res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contents: [{ parts: [{ text: prompt }] }],
          generationConfig: { temperature: 0.95, maxOutputTokens: 2048 }
        })
      });
    } catch (netErr) {
      throw new Error('네트워크에 연결하지 못했어요. 인터넷을 확인해 줘.');
    }
    if (!res.ok) {
      let msg = '';
      try { msg = await res.text(); } catch (e) {}
      let clean = msg;
      try { const j = JSON.parse(msg); clean = (j.error && j.error.message) || msg; } catch (e) {}
      const err = new Error(clean);
      err.status = res.status;
      if ((res.status === 404 || res.status === 400) && i < models.length - 1) { i++; return attempt(); }
      throw err;
    }
    const data = await res.json();
    const parts = (data.candidates && data.candidates[0] && data.candidates[0].content && data.candidates[0].content.parts) || [];
    const text = parts.map(x => x.text || '').join('').trim();
    if (!text) throw new Error('빈 응답이 왔어요. 다시 시도해 주세요.');
    return text;
  };
  return attempt();
}

/* ------------------------------------------------------------------ */
/*  작은 부품들                                                        */
/* ------------------------------------------------------------------ */
function Chip({ label, active, onPress }) {
  return (
    <TouchableOpacity activeOpacity={0.8} onPress={onPress} style={[styles.chip, active && styles.chipOn]}>
      <Text style={[styles.chipText, active && styles.chipTextOn]}>{label}</Text>
    </TouchableOpacity>
  );
}

function GradientButton({ label, onPress, disabled, style }) {
  return (
    <TouchableOpacity activeOpacity={0.85} onPress={onPress} disabled={disabled} style={[{ flex: 1 }, style]}>
      <LinearGradient colors={GRAD} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={[styles.gradBtn, disabled && { opacity: 0.5 }]}>
        <Text style={styles.gradBtnText}>{label}</Text>
      </LinearGradient>
    </TouchableOpacity>
  );
}

function GhostButton({ label, onPress, style }) {
  return (
    <TouchableOpacity activeOpacity={0.8} onPress={onPress} style={[styles.ghostBtn, style]}>
      <Text style={styles.ghostBtnText}>{label}</Text>
    </TouchableOpacity>
  );
}

function SectionCard({ num, title, children }) {
  return (
    <View style={styles.card}>
      <View style={styles.cardHead}>
        <View style={styles.numCircle}><Text style={styles.numText}>{num}</Text></View>
        <Text style={styles.cardTitle}>{title}</Text>
      </View>
      {children}
    </View>
  );
}

/* ------------------------------------------------------------------ */
/*  App                                                                */
/* ------------------------------------------------------------------ */
function Main() {
  const [mode, setMode] = useState('paste'); // paste | pick
  const [sampleText, setSampleText] = useState('');
  const [pick, setPick] = useState(PICK_DEFAULTS);
  const [profile, setProfile] = useState(null);
  const [topic, setTopic] = useState('');
  const [purpose, setPurpose] = useState('blog');
  const [apiKey, setApiKey] = useState('');
  const [keyDraft, setKeyDraft] = useState('');
  const [result, setResult] = useState('');
  const [resultNote, setResultNote] = useState(false);
  const [loading, setLoading] = useState(false);
  const [err1, setErr1] = useState('');
  const [err2, setErr2] = useState('');
  const [msg, setMsg] = useState('');
  const [prefs, setPrefs] = useState({ font: 'gothic', size: 'm' });

  const scrollRef = useRef(null);

  // 음성 입력
  const [micTarget, setMicTarget] = useState(null); // null | 'sample' | 'topic'
  const voiceRef = useRef({ target: null, base: '' });

  useSpeechRecognitionEvent('start', () => {});
  useSpeechRecognitionEvent('end', () => { setMicTarget(null); voiceRef.current.target = null; });
  useSpeechRecognitionEvent('error', (e) => {
    setMicTarget(null); voiceRef.current.target = null;
    setMsg('음성인식: ' + ((e && e.message) || '잠시 후 다시 해 봐.'));
  });
  useSpeechRecognitionEvent('result', (e) => {
    const transcript = (e && e.results && e.results[0] && e.results[0].transcript) || '';
    const tgt = voiceRef.current.target;
    if (!tgt || !transcript) return;
    const base = voiceRef.current.base.trim();
    const next = base ? base + ' ' + transcript : transcript;
    if (tgt === 'topic') setTopic(next); else setSampleText(next);
  });

  const toggleVoice = async (which) => {
    tap();
    if (micTarget) { try { ExpoSpeechRecognitionModule.stop(); } catch (e) {} return; }
    try {
      const perm = await ExpoSpeechRecognitionModule.requestPermissionsAsync();
      if (!perm || !perm.granted) { setMsg('마이크·음성인식 권한이 필요해.'); return; }
      voiceRef.current = { target: which, base: which === 'topic' ? topic : sampleText };
      setMicTarget(which);
      ExpoSpeechRecognitionModule.start({
        lang: 'ko-KR',
        interimResults: true,
        continuous: true,
        requiresOnDeviceRecognition: true,
        addsPunctuation: true
      });
    } catch (err) {
      setMicTarget(null);
      setMsg('음성인식을 시작하지 못했어. ' + (err && err.message ? err.message : ''));
    }
  };

  useEffect(() => {
    (async () => {
      try {
        const rawPrefs = await AsyncStorage.getItem('writing-dna.prefs');
        if (rawPrefs) {
          const p = JSON.parse(rawPrefs);
          if (p.prefs) setPrefs({ font: p.prefs.font === 'myungjo' ? 'myungjo' : 'gothic', size: ['s', 'm', 'l'].includes(p.prefs.size) ? p.prefs.size : 'm' });
          if (p.pick) setPick({ ...PICK_DEFAULTS, ...p.pick });
        }
        const k = await AsyncStorage.getItem('writing-dna.geminiKey');
        if (k) { setApiKey(k); setKeyDraft(k); }
      } catch (e) {}
    })();
  }, []);

  const persistPrefs = useCallback((nextPrefs, nextPick) => {
    AsyncStorage.setItem('writing-dna.prefs', JSON.stringify({ prefs: nextPrefs, pick: nextPick })).catch(() => {});
  }, []);

  const tap = () => { Haptics.selectionAsync().catch(() => {}); };

  const changePrefs = (patch) => {
    tap();
    const next = { ...prefs, ...patch };
    setPrefs(next);
    persistPrefs(next, pick);
  };
  const changePick = (key, value) => {
    tap();
    const next = { ...pick, [key]: value };
    setPick(next);
    persistPrefs(prefs, next);
  };

  const runAnalyze = () => {
    setErr1('');
    const p = analyze(sampleText);
    if (!p) { setErr1('글이 너무 짧아. 두세 문장 이상 붙여넣어 줘.'); return; }
    setProfile(p);
    setResult(''); setMsg('');
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
    setTimeout(() => scrollRef.current && scrollRef.current.scrollTo({ y: 340, animated: true }), 60);
  };

  const runPick = () => {
    setErr1('');
    setProfile(buildPickedProfile(pick));
    setResult(''); setMsg('');
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
    setTimeout(() => scrollRef.current && scrollRef.current.scrollTo({ y: 340, animated: true }), 60);
  };

  const saveKey = async () => {
    tap();
    const k = keyDraft.trim();
    setApiKey(k);
    try { await AsyncStorage.setItem('writing-dna.geminiKey', k); } catch (e) {}
    setMsg(k ? '키 저장했어.' : '키를 비웠어.');
  };

  const generate = async () => {
    const t = topic.trim();
    if (!t) { setErr2('주제를 한 줄 적어 줘.'); return; }
    if (!profile) { setErr2('먼저 내 글을 분석해 줘.'); return; }
    setErr2(''); setMsg('');
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light).catch(() => {});

    if (!apiKey) {
      setResult('※ 지금은 키 없이 만든 뼈대야. 제미나이 키를 넣으면 말투까지 입혀서 완성해 줘.\n\n' + localDraft(profile, t, purpose));
      setResultNote(true);
      setTimeout(() => scrollRef.current && scrollRef.current.scrollToEnd({ animated: true }), 80);
      return;
    }

    setLoading(true); setResultNote(false); setResult('');
    setTimeout(() => scrollRef.current && scrollRef.current.scrollToEnd({ animated: true }), 80);
    try {
      const text = await callGemini(apiKey, buildPrompt(profile, t, purpose));
      setResult(text);
      setMsg('다른 주제로 또 써도 돼 — 이 말투 그대로 써 줄게.');
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
    } catch (e) {
      const m = e && e.message ? e.message : String(e);
      let pretty = '글을 쓰지 못했어요: ' + m;
      if (e && e.status === 400 && /API key/i.test(m)) pretty = 'API 키가 올바르지 않은 것 같아요. 다시 확인해 줘.';
      else if (e && e.status === 429) pretty = '지금은 무료 한도를 다 쓴 것 같아요. 잠시 뒤에 다시 해 봐요.';
      else if (e && e.status === 403) pretty = 'API 키에 권한이 없어요. 키를 다시 확인해 줘.';
      setResult(pretty);
      setResultNote(true);
    } finally {
      setLoading(false);
      setTimeout(() => scrollRef.current && scrollRef.current.scrollToEnd({ animated: true }), 80);
    }
  };

  const copyResult = async () => {
    if (!result) return;
    try { await Clipboard.setStringAsync(result); } catch (e) {}
    setMsg('복사했어! 어디든 붙여넣어 보면 돼.');
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
  };

  const shareResult = async () => {
    if (!result) return;
    try { await Share.share({ message: result }); } catch (e) {}
  };

  const resultFontFamily = prefs.font === 'myungjo'
    ? Platform.select({ ios: 'AppleMyungjo', android: 'serif', default: 'serif' })
    : undefined;

  return (
    <KeyboardAvoidingView style={{ flex: 1, backgroundColor: C.bg }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView
        ref={scrollRef}
        style={{ flex: 1 }}
        contentContainerStyle={styles.content}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        {/* 헤더 */}
        <View style={styles.header}>
          <Text style={styles.kicker}>WRITE YOUR VOICE</Text>
          <Text style={styles.title}>Writing DNA</Text>
          <Text style={styles.subtitle}>내가 쓴 글 한 편이면, 내 말투를 분석해서 같은 말투로 써 준다.</Text>
        </View>

        {/* 1. 내 글 넣기 */}
        <SectionCard num="1" title="내 글 넣기">
          <View style={styles.chipsRow}>
            <Chip label="기존 글 붙여넣기" active={mode === 'paste'} onPress={() => { tap(); setMode('paste'); setErr1(''); }} />
            <Chip label="직접 고르기" active={mode === 'pick'} onPress={() => { tap(); setMode('pick'); setErr1(''); }} />
          </View>

          {mode === 'paste' ? (
            <>
              <TextInput
                style={[styles.input, styles.textArea]}
                multiline
                textAlignVertical="top"
                placeholder="블로그 글 1편, 또는 스레드에 올린 글 몇 개를 그대로 붙여넣어 줘."
                placeholderTextColor={C.dim}
                value={sampleText}
                onChangeText={setSampleText}
              />
              <View style={styles.row}>
                <GradientButton label="내 글 분석하기" onPress={runAnalyze} />
                <GhostButton label="샘플 넣어 보기" onPress={() => { tap(); setSampleText(SAMPLE); setErr1(''); }} />
                <GhostButton label={micTarget === 'sample' ? '● 듣는 중' : '🎤 말로 쓰기'} onPress={() => toggleVoice('sample')} />
              </View>
            </>
          ) : (
            <>
              <Text style={styles.hint}>기존 글이 없어도 괜찮아. 몇 가지만 고르면 그 취향으로 써 줄게.</Text>
              {PICK_GROUPS.map(g => (
                <View key={g.key} style={styles.optGroup}>
                  <Text style={styles.optLabel}>{g.label}</Text>
                  <View style={styles.chipsRow}>
                    {g.options.map(([v, lab]) => (
                      <Chip key={v} label={lab} active={pick[g.key] === v} onPress={() => changePick(g.key, v)} />
                    ))}
                  </View>
                </View>
              ))}
              <View style={styles.row}>
                <GradientButton label="이 스타일로 시작" onPress={runPick} />
              </View>
            </>
          )}
          {!!err1 && <Text style={styles.err}>{err1}</Text>}
        </SectionCard>

        {/* 2. 내 글 DNA */}
        {profile && (
          <SectionCard num="2" title="내 글 DNA">
            <View style={styles.dnaTop}>
              <Fingerprint profile={profile} />
              <View style={styles.dnaInfo}>
                <Text style={styles.dnaCode}>{profile.dnaCode}</Text>
                <Text style={styles.typeName}>{profile.typeName}</Text>
                <Text style={styles.desc}>{profile.desc}</Text>
              </View>
            </View>

            <View style={{ marginTop: 12, gap: 7 }}>
              {profile.metricItems.map(([k, v], i) => (
                <View key={i} style={styles.metricRow}>
                  <Text style={styles.metricKey}>{k}</Text>
                  <Text style={styles.metricVal}>{v}</Text>
                </View>
              ))}
            </View>

            <View style={styles.prefWrap}>
              <View style={styles.prefRow}>
                <Text style={styles.optLabel}>글꼴</Text>
                <Chip label="고딕" active={prefs.font === 'gothic'} onPress={() => changePrefs({ font: 'gothic' })} />
                <Chip label="명조" active={prefs.font === 'myungjo'} onPress={() => changePrefs({ font: 'myungjo' })} />
              </View>
              <View style={styles.prefRow}>
                <Text style={styles.optLabel}>글자 크기</Text>
                <Chip label="작게" active={prefs.size === 's'} onPress={() => changePrefs({ size: 's' })} />
                <Chip label="보통" active={prefs.size === 'm'} onPress={() => changePrefs({ size: 'm' })} />
                <Chip label="크게" active={prefs.size === 'l'} onPress={() => changePrefs({ size: 'l' })} />
              </View>
            </View>
          </SectionCard>
        )}

        {/* 3. 주제 넣고 글 쓰기 */}
        {profile && (
          <SectionCard num="3" title="주제 넣고 글 쓰기">
            <View style={styles.topicRow}>
              <TextInput
                style={[styles.input, { flex: 1 }]}
                placeholder="주제를 적어 줘. 예) 크리스마스에 혼자 보낸 하루"
                placeholderTextColor={C.dim}
                value={topic}
                onChangeText={setTopic}
                maxLength={120}
              />
              <TouchableOpacity activeOpacity={0.8} onPress={() => toggleVoice('topic')}
                style={[styles.micBtn, micTarget === 'topic' && styles.micBtnOn]}>
                <Text style={{ fontSize: 20 }}>🎤</Text>
              </TouchableOpacity>
            </View>
            <View style={[styles.chipsRow, { marginTop: 10 }]}>
              <Chip label="블로그" active={purpose === 'blog'} onPress={() => { tap(); setPurpose('blog'); }} />
              <Chip label="스레드" active={purpose === 'thread'} onPress={() => { tap(); setPurpose('thread'); }} />
            </View>

            <View style={styles.keyBox}>
              <Text style={styles.optLabel}>제미나이 무료 API 키</Text>
              <View style={styles.keyRow}>
                <TextInput
                  style={[styles.input, { flex: 1 }]}
                  secureTextEntry
                  autoCapitalize="none"
                  autoCorrect={false}
                  placeholder="AIza..."
                  placeholderTextColor={C.dim}
                  value={keyDraft}
                  onChangeText={setKeyDraft}
                />
                <GhostButton label="저장" onPress={saveKey} />
              </View>
              <Text style={styles.hint}>
                {apiKey ? '키 저장됨 (이 폰에만 저장, 서버로 안 보내져)' : '키가 없으면 뼈대만 만들어 줘. 키는 이 폰에만 저장돼.'}
              </Text>
            </View>

            <View style={styles.row}>
              <GradientButton label={loading ? '쓰는 중...' : '이 말투로 써줘'} onPress={generate} disabled={loading} />
            </View>
            {!!err2 && <Text style={styles.err}>{err2}</Text>}
          </SectionCard>
        )}

        {/* 4. 결과 */}
        {(!!result || loading) && (
          <SectionCard num="4" title="결과">
            {loading ? (
              <View style={styles.loadingBox}>
                <ActivityIndicator color={C.accent} />
                <Text style={{ color: C.dim, marginTop: 10 }}>내 말투로 쓰는 중...</Text>
              </View>
            ) : (
              <>
                <View style={styles.resultBox}>
                  <Text
                    selectable
                    style={[
                      styles.resultText,
                      { fontSize: FONT_SIZES[prefs.size], lineHeight: LINE_HEIGHTS[prefs.size] },
                      resultFontFamily ? { fontFamily: resultFontFamily } : null,
                      resultNote && { color: C.dim }
                    ]}
                  >
                    {result}
                  </Text>
                </View>
                <View style={styles.row}>
                  <GradientButton label="복사" onPress={copyResult} />
                  <GhostButton label="공유" onPress={shareResult} />
                  <GhostButton label="다시 쓰기" onPress={generate} />
                </View>
                {!!msg && <Text style={styles.hint}>{msg}</Text>}
              </>
            )}
          </SectionCard>
        )}

        <Text style={styles.foot}>분석은 전부 이 기기 안에서만 · 글은 내 제미나이 키로만 전송 · 업로드 없음</Text>
        <TouchableOpacity onPress={() => Linking.openURL('https://sweet-cucumber.github.io/shoping-connect/writing-dna/privacy.html')}>
          <Text style={[styles.foot, { color: C.accent, marginTop: 4, textDecorationLine: 'underline' }]}>개인정보 처리방침</Text>
        </TouchableOpacity>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

export default function App() {
  return (
    <SafeAreaProvider>
      <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right']}>
        <StatusBar style="light" />
        <Main />
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

/* ------------------------------------------------------------------ */
/*  스타일                                                             */
/* ------------------------------------------------------------------ */
const styles = StyleSheet.create({
  content: { paddingHorizontal: 16, paddingTop: 10, paddingBottom: 48 },
  header: { alignItems: 'center', marginBottom: 16 },
  kicker: { color: C.accent, fontSize: 11, letterSpacing: 2, fontWeight: '700', marginBottom: 4 },
  title: { color: C.text, fontSize: 30, fontWeight: '800', letterSpacing: -0.6 },
  subtitle: { color: C.sub, fontSize: 14, textAlign: 'center', marginTop: 6, lineHeight: 20, paddingHorizontal: 12 },

  card: { backgroundColor: C.card, borderRadius: 20, borderWidth: 1, borderColor: C.border, padding: 14, marginBottom: 14 },
  cardHead: { flexDirection: 'row', alignItems: 'center', marginBottom: 10 },
  numCircle: { width: 24, height: 24, borderRadius: 12, backgroundColor: '#2B385B', alignItems: 'center', justifyContent: 'center', marginRight: 8 },
  numText: { color: '#B9C4EE', fontSize: 12, fontWeight: '700' },
  cardTitle: { color: '#DFE6FF', fontSize: 16, fontWeight: '700' },

  input: { backgroundColor: C.inside, color: C.text, borderWidth: 1, borderColor: '#2B385B', borderRadius: 12, paddingHorizontal: 12, paddingVertical: 10, fontSize: 15 },
  textArea: { minHeight: 140, lineHeight: 22 },

  row: { flexDirection: 'row', alignItems: 'center', gap: 8, marginTop: 10, flexWrap: 'wrap' },
  chipsRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center' },
  chip: { backgroundColor: '#1B2440', borderRadius: 999, borderWidth: 1, borderColor: C.border2, paddingHorizontal: 13, minHeight: 38, justifyContent: 'center' },
  chipOn: { backgroundColor: '#8E9EFF', borderColor: '#8E9EFF' },
  chipText: { color: '#CFD8FF', fontSize: 13, fontWeight: '600' },
  chipTextOn: { color: '#0B1020', fontWeight: '800' },

  gradBtn: { borderRadius: 14, minHeight: 48, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 18 },
  gradBtnText: { color: '#0B1020', fontSize: 15, fontWeight: '800' },
  ghostBtn: { backgroundColor: '#1B2440', borderRadius: 14, borderWidth: 1, borderColor: C.border2, minHeight: 48, paddingHorizontal: 16, alignItems: 'center', justifyContent: 'center' },
  ghostBtnText: { color: '#CFD8FF', fontSize: 14, fontWeight: '700' },

  hint: { color: C.dim, fontSize: 12, marginTop: 6, lineHeight: 17 },
  err: { color: C.err, fontSize: 13, marginTop: 8 },
  optGroup: { marginTop: 10 },
  optLabel: { color: '#8C98BD', fontSize: 12, marginRight: 2, marginBottom: 5 },

  dnaTop: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  fpBox: { width: 128, height: 128, borderRadius: 16, borderWidth: 1, borderColor: C.border, backgroundColor: C.inside, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' },
  dnaInfo: { flex: 1 },
  dnaCode: { color: C.accent, fontSize: 11, letterSpacing: 1, fontWeight: '700', marginBottom: 4 },
  typeName: { color: C.text, fontSize: 17, fontWeight: '800', lineHeight: 23 },
  desc: { color: C.sub, fontSize: 12.5, lineHeight: 18, marginTop: 6 },

  metricRow: { backgroundColor: C.inside, borderWidth: 1, borderColor: '#222D4A', borderRadius: 11, paddingHorizontal: 11, paddingVertical: 9, flexDirection: 'row', flexWrap: 'wrap', gap: 6 },
  metricKey: { color: '#8C98BD', fontSize: 12.5 },
  metricVal: { color: C.text, fontSize: 12.5, flexShrink: 1 },

  prefWrap: { marginTop: 12, paddingTop: 10, borderTopWidth: 1, borderTopColor: C.border, borderStyle: 'dashed' },
  prefRow: { flexDirection: 'row', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginTop: 6 },

  topicRow: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  micBtn: { width: 48, height: 48, borderRadius: 24, backgroundColor: 'rgba(255,255,255,0.07)', borderWidth: 1, borderColor: C.border2, alignItems: 'center', justifyContent: 'center' },
  micBtnOn: { backgroundColor: '#7c5cff', borderColor: '#7c5cff' },
  keyBox: { marginTop: 12 },
  keyRow: { flexDirection: 'row', gap: 8, alignItems: 'center' },

  loadingBox: { alignItems: 'center', paddingVertical: 24 },
  resultBox: { backgroundColor: C.inside, borderWidth: 1, borderColor: '#2B385B', borderRadius: 12, padding: 14 },
  resultText: { color: C.text },
  foot: { color: '#7883A8', fontSize: 11.5, textAlign: 'center', marginTop: 6, lineHeight: 17 }
});
