# -*- coding: utf-8 -*-
"""치이카와(먼작귀) 굿즈뽑기 게임 페이지 생성: products.json → chiikawa-game.html

- chiikawa.html 과 같은 상품 풀(LEGACY+NEW)을 재사용한다.
- 5초 완결 크레인 게임: 집게가 좌우로 왕복 → '뽑기!' 탭 → 하강/집기/들어올리기/배출구 → 당첨 팝업.
"""
import json, os

import build_chiikawa as base

BASE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(BASE, 'data', 'products.json')
OUT_PATH = os.path.join(BASE, 'chiikawa-game.html')

KIND_LABEL = dict(base.KINDS)

def build_items():
    raw = json.loads(open(PRODUCTS_PATH, encoding='utf-8').read())
    by_id = {p['i']: p for p in raw}
    items = []
    for idx, (char, kind) in {**base.LEGACY, **base.NEW}.items():
        p = by_id.get(idx)
        if not p:
            continue
        price = base.to_int(p.get('p'))
        orig = base.to_int(p.get('o'))
        disc = round((1 - price / orig) * 100) if orig > price > 0 else 0
        label, color = base.cta(p['u'])
        items.append({
            'i': p['i'],
            'n': p['n'],
            'p': price,
            'o': orig if orig > price else 0,
            'disc': disc,
            'g': p['g'],
            'u': p['u'],
            'c': char,
            'k': kind,
            'kl': KIND_LABEL.get(kind, ''),
            'cta': label,
            'cc': color,
            'hit': 'coupang' if 'naver.me' not in str(p['u']) else 'naver',
        })
    return items


TEMPLATE = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<!-- PWA: 홈 화면 앱 설치 -->
<link rel="manifest" href="./manifest.json" />
<link rel="apple-touch-icon" href="./apple-touch-icon.png" sizes="180x180" />
<link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png" />
<link rel="icon" type="image/png" sizes="512x512" href="./icon-512.png" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="default" />
<meta name="apple-mobile-web-app-title" content="Buying sense" />
<script defer src="./pwa.js"></script>
<title>🕹️ 치이카와 굿즈뽑기 (5초 완결) | Buying sense</title>
<meta name="description" content="5초면 끝나는 치이카와 굿즈뽑기. 집게를 움직여 굿즈를 뽑고, 뽑힌 굿즈를 바로 구경하세요. 인형·키링·문구·홈웨어 __COUNT__." />
<meta name="theme-color" content="#ffe3ee" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet" />
<style>
  *,*::before,*::after{box-sizing:border-box}
  :root{
    --pink:#ff8fb1; --pink-d:#ff6f9c; --pink-dd:#e0507a;
    --ink:#43323b; --sub:#8d7a84; --line:#ffe0ea;
  }
  html,body{margin:0;padding:0}
  html{-webkit-text-size-adjust:100%}
  body{
    font-family:'Noto Sans KR',system-ui,-apple-system,'Apple SD Gothic Neo',sans-serif;
    color:var(--ink);
    min-height:100dvh;
    overscroll-behavior:none;
    -webkit-tap-highlight-color:transparent;
    background:
      radial-gradient(60% 40% at 12% 4%, #ffe4ef 0%, rgba(255,228,239,0) 70%),
      radial-gradient(55% 38% at 92% 10%, #ddf6ea 0%, rgba(221,246,234,0) 70%),
      radial-gradient(70% 45% at 50% 104%, #eee4ff 0%, rgba(238,228,255,0) 70%),
      #fffaf6;
  }
  body::before{
    content:'';position:fixed;inset:0;pointer-events:none;z-index:0;
    background-image:radial-gradient(rgba(255,143,177,.14) 1px, transparent 1px);
    background-size:22px 22px;
    mask-image:linear-gradient(180deg,rgba(0,0,0,.55),transparent 55%);
    -webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,.55),transparent 55%);
  }
  a{color:inherit;text-decoration:none}
  button{font:inherit;color:inherit;cursor:pointer}

  .wrap{
    position:relative;z-index:1;
    width:100%;max-width:430px;margin:0 auto;
    padding:calc(10px + env(safe-area-inset-top)) 14px calc(22px + env(safe-area-inset-bottom));
    display:flex;flex-direction:column;gap:12px;
  }
  .topbar{display:flex;align-items:center;justify-content:space-between;gap:8px}
  .brand{display:flex;align-items:center;gap:7px;font-size:12px;font-weight:900;letter-spacing:-.02em;color:#6b5560}
  .brand img{width:26px;height:26px;border-radius:9px;object-fit:cover;border:1px solid #ffe0ea;background:#fff}
  .topbar-right{display:flex;align-items:center;gap:6px}
  .mini-link{
    font-size:11px;font-weight:900;padding:6px 10px;border-radius:999px;
    background:#fff;border:1.5px solid var(--line);color:#c9507a;box-shadow:0 2px 0 #ffe6ee;
  }
  .icon-btn{
    width:32px;height:32px;border-radius:12px;border:1.5px solid var(--line);background:#fff;
    font-size:14px;line-height:1;display:grid;place-items:center;box-shadow:0 2px 0 #ffe6ee;padding:0;
  }

  /* ===== machine ===== */
  .machine{
    position:relative;border-radius:30px;padding:11px 11px 13px;
    background:linear-gradient(180deg,#ffd9e7 0%,#ffc7dc 45%,#ffd5e4 100%);
    box-shadow:0 20px 38px -16px rgba(224,80,122,.55), 0 0 0 1.5px rgba(255,255,255,.85) inset;
  }
  .machine::before,.machine::after{
    content:'';position:absolute;width:9px;height:9px;border-radius:50%;
    background:rgba(255,255,255,.9);box-shadow:0 1px 2px rgba(180,90,120,.35);
  }
  .machine::before{top:8px;left:8px}
  .machine::after{top:8px;right:8px}

  .marquee{
    position:relative;border-radius:17px;padding:7px 10px 6px;margin-bottom:10px;text-align:center;
    background:linear-gradient(180deg,#fff7fb,#ffe6f0);
    border:2px solid #fff;
    box-shadow:inset 0 -3px 0 rgba(255,255,255,.95), 0 5px 12px -8px rgba(214,84,124,.8);
  }
  .marquee-title{font-family:'Jua',sans-serif;font-size:19px;line-height:1.15;color:#dd4a76;letter-spacing:-.01em}
  .marquee-sub{margin-top:2px;font-size:9.5px;font-weight:900;letter-spacing:.16em;color:#bb8194}
  .bulbs{display:flex;justify-content:center;gap:6px;margin-top:5px}
  .bulbs i{width:4px;height:4px;border-radius:50%;background:#fff;box-shadow:0 0 5px #ffb7cf;animation:blink 1.5s infinite}
  .bulbs i:nth-child(2n){animation-delay:.18s}
  .bulbs i:nth-child(3n){animation-delay:.36s}
  .bulbs i:nth-child(4n){animation-delay:.52s}
  @keyframes blink{0%,100%{opacity:.35;box-shadow:0 0 3px #ffb7cf}50%{opacity:1;box-shadow:0 0 8px #ff8fb1}}

  .glass{
    position:relative;height:min(47vh,326px);min-height:246px;border-radius:21px;overflow:hidden;
    background:linear-gradient(180deg,#eaf8ff 0%,#f5f0ff 52%,#ffedf5 100%);
    border:3px solid #fff;
    box-shadow:inset 0 12px 26px rgba(120,140,180,.18), inset 0 -16px 30px rgba(255,255,255,.85), 0 4px 10px -6px rgba(214,84,124,.5);
    touch-action:manipulation;
  }
  .glass::after{
    content:'';position:absolute;inset:0;z-index:8;pointer-events:none;
    background:linear-gradient(118deg,rgba(255,255,255,.7) 0 12%,rgba(255,255,255,0) 24% 58%,rgba(255,255,255,.5) 68% 74%,rgba(255,255,255,0) 82% 100%);
    opacity:.6;
  }
  .glass .floor{
    position:absolute;left:0;right:0;bottom:0;height:30%;z-index:2;
    background:linear-gradient(180deg,#ffdbe8,rgba(255,214,228,.35));
    border-top:2px dashed rgba(255,255,255,.9);
  }
  .rail{
    position:absolute;left:3%;right:3%;top:3px;height:7px;z-index:6;border-radius:4px;
    background:linear-gradient(180deg,#f6faff,#c6d4e2 60%,#a9bacb);
    box-shadow:0 2px 4px rgba(90,110,140,.28), inset 0 -1px 0 #9dadbf;
  }
  .rail::before,.rail::after{
    content:'';position:absolute;top:-2px;width:7px;height:11px;border-radius:3px;background:#b9c9d9;box-shadow:0 1px 2px rgba(90,110,140,.3);
  }
  .rail::before{left:-3px}
  .rail::after{right:-3px}
  .bgcap{position:absolute;border-radius:50%;z-index:1;opacity:.55;filter:blur(.3px)}

  /* claw rig */
  .rig{position:absolute;top:2px;left:0;z-index:7;margin-left:-29px;will-change:transform;transform:translate3d(0,0,0)}
  .rig>*{pointer-events:none}
  .carriage{
    width:20px;height:11px;margin:0 auto;border-radius:4px;
    background:linear-gradient(180deg,#ffffff,#ffb3ca);
    border:1.5px solid #ef8dae;box-shadow:0 2px 4px rgba(160,70,100,.28);
  }
  .cable{
    width:3px;height:14px;margin:0 auto;border-radius:2px;
    background:linear-gradient(90deg,#e6d3dd,#fff,#e6d3dd);
    transition:height .34s cubic-bezier(.35,0,.25,1);
  }
  .head{position:relative;width:58px;height:38px;margin:0 auto;transform-origin:50% 4px}
  .head .cap{
    position:absolute;left:50%;top:0;transform:translateX(-50%);
    width:18px;height:11px;border-radius:4px;
    background:linear-gradient(180deg,#f4f8fc,#b3c3d4);border:1.5px solid #93a3b5;
    box-shadow:0 2px 3px rgba(80,100,120,.25);
  }
  .head .arm{
    position:absolute;top:8px;width:6px;height:26px;border-radius:4px;
    background:linear-gradient(180deg,#dbe4ee,#93a3b5);
    transform-origin:50% 0;transition:transform .24s cubic-bezier(.4,0,.2,1);
    box-shadow:0 1px 2px rgba(80,100,120,.3);
  }
  .head .arm.l{left:9px;transform:rotate(19deg)}
  .head .arm.r{right:9px;transform:rotate(-19deg)}
  .head .arm.c{left:50%;margin-left:-3px;height:21px;transform:rotate(0deg)}
  .head.close .arm.l{transform:rotate(-7deg)}
  .head.close .arm.r{transform:rotate(7deg)}
  .head.close .arm.c{transform:translateY(3px) scaleY(.86)}
  .head.wobble{animation:wobble .5s ease-in-out 2}
  @keyframes wobble{0%,100%{transform:rotate(0)}25%{transform:rotate(7deg)}75%{transform:rotate(-7deg)}}
  .held{
    position:absolute;left:50%;top:24px;width:58px;height:58px;border-radius:14px;overflow:hidden;
    background:#fff;border:2px solid #fff;box-shadow:0 6px 12px -6px rgba(90,50,70,.6);
    transform:translate(-50%,0) scale(.3);opacity:0;transition:transform .26s cubic-bezier(.2,1.6,.4,1),opacity .18s;
  }
  .held img{width:100%;height:100%;object-fit:cover;display:block}
  .held.show{transform:translate(-50%,0) scale(1);opacity:1}
  .held.drop{transform:translate(-50%,180px) scale(.55);opacity:0;transition:transform .3s ease-in,opacity .3s ease-in}
  .held.slipdrop{transform:translate(-50%,120px) scale(.62) rotate(-12deg);opacity:0;transition:transform .26s ease-in,opacity .22s ease-in}

  /* prizes */
  .prizes{position:absolute;inset:0;z-index:3}
  .prize{
    position:absolute;transform:translate(-50%,-50%) rotate(var(--r,0deg));
    transition:transform .18s ease;
    will-change:transform;
  }
  .prize .pwrap{
    width:100%;height:100%;border-radius:18px;overflow:hidden;background:#fff;
    border:2px solid #ffe4ee;
    box-shadow:0 7px 13px -7px rgba(120,70,95,.6), inset 0 -3px 0 rgba(255,255,255,.95);
    display:grid;place-items:center;
  }
  .prize img{width:100%;height:100%;object-fit:cover;display:block}
  .prize.aimed{
    transform:translate(-50%,-50%) rotate(var(--r,0deg)) translateY(-6px) scale(1.04);
    z-index:6 !important;
  }
  .prize.aimed .pwrap{
    border-color:#ff5c8a;
    box-shadow:0 0 0 3px rgba(255,92,138,.85), 0 12px 18px -8px rgba(255,92,138,.7);
  }
  .prize.aimed::after{
    content:'';position:absolute;inset:-9px;border-radius:20px;
    border:2px dashed rgba(255,92,138,.75);animation:ring 1s linear infinite;
  }
  @keyframes ring{to{transform:rotate(360deg)}}
  .prize.grabbed{transform:translate(-50%,-62%) rotate(var(--r,0deg)) scale(.86);transition:transform .34s cubic-bezier(.34,1.5,.64,1)}
  .prize.gone{opacity:0;transform:translate(-50%,-70%) rotate(var(--r,0deg)) scale(.5);transition:opacity .14s,transform .2s}
  /* 놓쳤을 때: 집게에서 풀린 상품이 바닥으로 뚝 떨어진다 */
  .prize.fall{animation:prizeFall .46s cubic-bezier(.3,.85,.4,1.15) both}
  @keyframes prizeFall{
    from{transform:translate(-50%,-215%) rotate(var(--r,0deg)) scale(.58);opacity:0}
    55%{transform:translate(-50%,-44%) rotate(var(--r,0deg)) scale(1.05);opacity:1}
    78%{transform:translate(-50%,-58%) rotate(var(--r,0deg)) scale(1)}
    to{transform:translate(-50%,-50%) rotate(var(--r,0deg)) scale(1);opacity:1}
  }

  /* 배출구 = 유리창 '아래' 별도 트레이. 유리창 밖이라 상품 4개를 절대 가리지 않는다. */
  .chute{
    position:relative;margin:10px 1px 0;height:46px;border-radius:15px;
    background:linear-gradient(180deg,#ffe9f1,#ffd0e1);
    box-shadow:inset 0 2px 0 rgba(255,255,255,.95), 0 3px 9px -5px rgba(214,84,124,.9);
    display:flex;align-items:center;gap:8px;padding:6px 8px;
  }
  .chute .label{
    flex:0 0 auto;display:flex;align-items:center;gap:3px;white-space:nowrap;
    font-size:10px;font-weight:900;letter-spacing:-.03em;color:#c9507a;padding:0 0 0 3px;
  }
  .chute .label em{font-style:normal;font-size:14px;line-height:1}
  .chute .slot{
    position:relative;flex:1;height:34px;border-radius:10px;overflow:hidden;
    background:linear-gradient(180deg,#6d4d5a,#3a2b32 62%,#2b2026);
    box-shadow:inset 0 5px 9px rgba(0,0,0,.62), inset 0 -2px 0 rgba(255,255,255,.12);
  }
  .chute .slot::before{
    content:'';position:absolute;left:7%;right:7%;top:6px;height:2px;border-radius:2px;
    background:rgba(255,255,255,.14);
  }
  .chute .slot .hint{
    position:absolute;inset:0;display:grid;place-items:center;z-index:1;
    font-size:9px;font-weight:900;letter-spacing:.01em;color:#ffd7e5;opacity:.72;
    text-shadow:0 1px 2px rgba(0,0,0,.55);
  }
  .chute .won{
    position:absolute;left:50%;top:50%;width:30px;height:30px;transform:translate(-50%,-50%);
    object-fit:cover;border-radius:8px;border:1.5px solid #fff;z-index:3;
    box-shadow:0 3px 7px -2px rgba(0,0,0,.7);
    animation:popInSlot .34s cubic-bezier(.2,1.6,.4,1);
  }
  @keyframes popIn{from{transform:scale(.4);opacity:0}to{transform:scale(1);opacity:1}}
  @keyframes popInSlot{from{transform:translate(-50%,-50%) scale(.3);opacity:0}to{transform:translate(-50%,-50%) scale(1);opacity:1}}

  /* 놓침 연출 */
  .machine.shake{animation:mshake .34s ease-in-out}
  @keyframes mshake{0%,100%{transform:translateX(0)}18%{transform:translateX(-4px)}42%{transform:translateX(4px)}68%{transform:translateX(-2px)}}
  .splish{
    position:absolute;z-index:9;pointer-events:none;font-size:17px;
    transform:translate(-50%,0);animation:splish .85s ease-out forwards;
  }
  @keyframes splish{
    0%{transform:translate(-50%,0) scale(.7);opacity:0}
    22%{opacity:1}
    100%{transform:translate(-50%,-34px) scale(1.15);opacity:0}
  }

  /* controls */
  .controls{display:flex;align-items:center;gap:9px;margin-top:12px}
  .pad{
    flex:0 0 56px;height:54px;border-radius:17px;padding:0;
    border:2px solid #fff;background:linear-gradient(180deg,#fff,#ffe9f1);
    color:#e0507a;font-size:18px;font-weight:900;line-height:1;
    box-shadow:0 4px 0 #f0a6c0, 0 9px 14px -9px rgba(214,84,124,.9);
    transition:transform .06s, box-shadow .06s;
    touch-action:manipulation;
  }
  .pad:active{transform:translateY(3px);box-shadow:0 1px 0 #f0a6c0}
  .grab{
    flex:1;height:54px;border-radius:17px;border:2px solid #fff;padding:0;
    background:linear-gradient(180deg,#ffa1bb,#ff6f9c);
    color:#fff;font-family:'Jua',sans-serif;font-size:21px;letter-spacing:.02em;
    box-shadow:0 5px 0 #e04c7c, 0 14px 22px -12px rgba(224,76,124,1);
    transition:transform .06s, box-shadow .06s;
    animation:grabPulse 1.8s ease-in-out infinite;
    touch-action:manipulation;
  }
  .grab:active{transform:translateY(4px);box-shadow:0 1px 0 #e04c7c}
  .grab[disabled]{opacity:.6;animation:none;transform:none;box-shadow:0 2px 0 #e04c7c}
  @keyframes grabPulse{0%,100%{filter:brightness(1)}50%{filter:brightness(1.06)}}
  .controls-sub{display:flex;gap:9px;margin-top:8px}
  .shuffle{
    flex:1;height:42px;border-radius:14px;padding:0;
    border:2px solid #fff;background:linear-gradient(180deg,#f2f8ff,#dcecff);
    color:#3c6ea6;font-family:'Jua',sans-serif;font-size:15px;letter-spacing:.01em;
    box-shadow:0 4px 0 #b9d4f2, 0 9px 16px -11px rgba(60,110,166,.9);
    transition:transform .06s, box-shadow .06s;
    touch-action:manipulation;
  }
  .shuffle:active{transform:translateY(3px);box-shadow:0 1px 0 #b9d4f2}
  .shuffle[disabled]{opacity:.55;transform:none}

  .foot{display:flex;flex-direction:column;gap:8px;padding:0 4px}
  .legend{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
  .legend span{
    font-size:10.5px;font-weight:800;color:#8a6f7b;background:#fff;
    border:1.5px solid var(--line);border-radius:999px;padding:4px 9px;
  }
  .all-link{
    display:block;text-align:center;font-size:12px;font-weight:900;color:#c2456f;
    background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:10px;
    box-shadow:0 3px 0 #ffe6ee;
  }
  .disclaimer{margin:0;font-size:9.5px;line-height:1.55;color:#a08e97;text-align:center}

  /* ===== result sheet ===== */
  .overlay{
    position:fixed;inset:0;z-index:60;display:flex;align-items:flex-end;justify-content:center;
    background:rgba(67,50,59,.45);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);
    opacity:0;pointer-events:none;transition:opacity .22s ease;
  }
  .overlay.show{opacity:1;pointer-events:auto}
  .overlay[hidden]{display:none}
  .sheet{
    position:relative;width:100%;max-width:430px;max-height:93dvh;overflow-y:auto;
    -webkit-overflow-scrolling:touch;
    background:#fffaf6;border-radius:28px 28px 0 0;
    padding:16px 15px calc(18px + env(safe-area-inset-bottom));
    box-shadow:0 -12px 34px -14px rgba(90,50,70,.55);
    transform:translateY(26px);transition:transform .28s cubic-bezier(.2,1.15,.4,1);
  }
  .overlay.show .sheet{transform:translateY(0)}
  .sheet::-webkit-scrollbar{width:0}
  .win-badge{
    display:block;text-align:center;font-family:'Jua',sans-serif;font-size:15px;line-height:1.3;
    padding:8px 12px;border-radius:13px;margin:0 auto 12px;width:max-content;max-width:100%;
    border:1.5px solid transparent;box-shadow:0 3px 0 rgba(0,0,0,.06);
  }
  .main-card{
    background:#fff;border:2px solid var(--line);border-radius:22px;padding:11px;
    box-shadow:0 16px 28px -20px rgba(120,70,95,.8);
  }
  .main-card .ph{width:100%;height:clamp(150px,26vh,205px);border-radius:15px;overflow:hidden;background:#f7eef3}
  .main-card .ph img{width:100%;height:100%;object-fit:cover;display:block}
  .main-card .meta{padding:9px 3px 3px}
  .chips{display:flex;gap:5px;margin-bottom:5px}
  .chip{font-size:9.5px;font-weight:900;padding:2px 7px;border-radius:6px}

  .chip.kind{background:#f2f4f7;color:#7a8794}
  .main-card .name{margin:0 0 7px;font-size:13.5px;line-height:1.4;font-weight:900;letter-spacing:-.02em;
    display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .price-line{display:flex;align-items:baseline;gap:6px;flex-wrap:wrap}
  .price-line b{font-size:19px;font-weight:900;letter-spacing:-.02em}
  .disc{font-size:11px;font-weight:900;color:#e03e3e}
  .po{font-size:11px;color:#b3a4ac}
  .cta{
    display:block;margin-top:9px;text-align:center;color:#fff;font-size:13.5px;font-weight:900;
    padding:12px;border-radius:14px;box-shadow:0 4px 0 rgba(0,0,0,.14);
  }
  .cta:active{transform:translateY(2px);box-shadow:0 2px 0 rgba(0,0,0,.14)}

  .more-title{margin:15px 2px 7px;font-size:11px;font-weight:900;color:#8d7a84;letter-spacing:.02em}
  .more{display:flex;flex-direction:column;gap:8px}
  .mini{
    display:flex;align-items:center;gap:9px;background:#fff;border:1.5px solid var(--line);
    border-radius:16px;padding:7px;box-shadow:0 3px 0 #fff2f7;overflow:hidden;
  }
  .mini .thumb{flex:0 0 52px;width:52px;height:52px;border-radius:11px;overflow:hidden;background:#f7eef3}
  .mini .thumb img{width:100%;height:100%;object-fit:cover;display:block}
  .mini-body{flex:1;min-width:0}
  .mini-name{font-size:11.5px;font-weight:700;line-height:1.35;color:#4a3a43;
    display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .mini-price{margin-top:3px;display:flex;align-items:baseline;gap:5px}
  .mini-price b{font-size:12.5px;font-weight:900}
  .mini-cta{flex:0 0 auto;margin-left:auto;color:#fff;font-size:10.5px;font-weight:900;padding:7px 9px;border-radius:10px}

  .actions{display:flex;flex-direction:column;gap:8px;margin-top:15px}
  .btn{
    display:block;width:100%;text-align:center;border-radius:15px;padding:13px;font-size:13.5px;font-weight:900;
    border:2px solid transparent;
  }
  .btn-primary{background:linear-gradient(180deg,#ffa1bb,#ff6f9c);color:#fff;border-color:#fff;box-shadow:0 4px 0 #e04c7c}
  .btn-ghost{background:#fff;border-color:var(--line);color:#c2456f;box-shadow:0 3px 0 #ffe6ee}
  .btn:active{transform:translateY(2px)}
  .tiny{margin:12px 0 0;font-size:9px;line-height:1.6;color:#a99aa2;text-align:center}

  #confetti{position:fixed;inset:0;z-index:70;pointer-events:none;overflow:hidden}
  #confetti span{position:absolute;top:-14px;animation:fall 1.5s cubic-bezier(.3,.6,.5,1) forwards}
  @keyframes fall{
    0%{transform:translate(0,-10px) rotate(0);opacity:1}
    100%{transform:translate(var(--dx,0),92vh) rotate(320deg);opacity:0}
  }

  #toast{
    position:fixed;left:50%;bottom:26px;transform:translate(-50%,12px);z-index:80;
    background:#43323b;color:#fff;font-size:12px;font-weight:800;padding:10px 16px;border-radius:12px;
    border:2px solid transparent;
    opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;box-shadow:0 8px 20px -8px rgba(0,0,0,.6);
    max-width:86vw;text-align:center;line-height:1.45;letter-spacing:-.01em;
  }
  #toast.show{opacity:1;transform:translate(-50%,0)}
  /* 캐릭터 대사 토스트: 캐릭터 고유색 테두리 + 연한 배경 + 진한 같은 계열 글자 */
  #toast.char{font-weight:900;padding:11px 17px}

  @media (prefers-reduced-motion:reduce){
    .grab,.bulbs i,.head.wobble,.prize.aimed::after,.prize.fall,.machine.shake,.splish{animation:none !important}
  }
</style>
</head>
<body>
<div class="wrap">

  <header class="topbar">
    <a class="brand" href="./index.html">
      <img src="./logo.png" alt="Buying sense" />
      <span>Buying sense</span>
    </a>
    <div class="topbar-right">
      <a class="mini-link" href="./chiikawa.html">🐹 굿즈 __COUNT__</a>
      <button id="soundBtn" class="icon-btn" type="button" aria-label="소리 켜기/끄기">🔊</button>
    </div>
  </header>

  <div class="machine">
    <div class="marquee">
      <div class="marquee-title">🌿 치이카와 굿즈뽑기</div>
      <div class="marquee-sub">GOODS CRANE · 무한 도전 · 5초 완결</div>
      <div class="bulbs"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
    </div>

    <div class="glass" id="glass">
      <div class="floor"></div>
      <div class="prizes" id="prizes"></div>
      <div class="rail"></div>

      <div class="rig" id="rig">
        <div class="carriage"></div>
        <div class="cable" id="cable"></div>
        <div class="head" id="head">
          <div class="cap"></div>
          <div class="arm l"></div>
          <div class="arm c"></div>
          <div class="arm r"></div>
          <div class="held" id="held"></div>
        </div>
      </div>
    </div>

    <div class="chute" id="chute">
      <div class="label"><em>🎁</em>배출구</div>
      <div class="slot" id="chuteSlot"><span class="hint">여기로 나와요</span></div>
    </div>

    <div class="controls">
      <button id="leftBtn" class="pad" type="button" aria-label="집게 왼쪽으로">◀</button>
      <button id="grabBtn" class="grab" type="button">👇 뽑기!</button>
      <button id="rightBtn" class="pad" type="button" aria-label="집게 오른쪽으로">▶</button>
    </div>
    <div class="controls-sub">
      <button id="shuffleBtn" class="shuffle" type="button" aria-label="진열된 굿즈 4개를 새로 바꾸기">🔄 굿즈 바꾸기</button>
    </div>
  </div>

  <div class="foot">
    <div class="legend">
      <span>🎯 원하는 굿즈 앞에</span>
      <span>👇 뽑기 한 번</span>
      <span>🎲 __COUNT__ 중 4개 진열</span>
    </div>
    <a class="all-link" href="./chiikawa.html">🐹 치이카와 __COUNT__ 전체 보기 →</a>
    <p class="disclaimer">
      본 게임은 재미로 즐기는 콘텐츠이며 실제 상품 증정이 아닙니다.<br />
      뽑힌 굿즈는 제휴 링크에서 구경·구매할 수 있고, 구매 시 일정액의 수수료를 받습니다.
    </p>
  </div>
</div>

<div class="overlay" id="overlay" hidden>
  <div class="sheet" role="dialog" aria-modal="true" aria-label="뽑기 결과">
    <div class="win-badge" id="winBadge">🍀 이거 뽑았다</div>
    <div class="main-card" id="mainCard"></div>
    <div class="more-title">같이 구경하기 좋은 굿즈</div>
    <div class="more" id="more"></div>
    <div class="actions">
      <button class="btn btn-primary" id="againBtn" type="button">다시 뽑기 🔄</button>
      <button class="btn btn-ghost" id="shuffleAgainBtn" type="button">🔄 다른 굿즈 4개로 바꾸기</button>
      <button class="btn btn-ghost" id="shareBtn" type="button">이거 사줘!! 결과 공유하기 📤</button>
      <a class="btn btn-ghost" href="./chiikawa.html">치이카와 __COUNT__ 전체 보기 →</a>
    </div>
    <p class="tiny">
      재미용 게임이며 실제 상품 증정 이벤트가 아닙니다.<br />
      본 페이지는 네이버 쇼핑커넥트 및 쿠팡 파트너스 활동의 일환으로, 구매 발생 시 일정액의 수수료를 제공받습니다.<br />
      가격·재고·배송 조건은 판매처 사정에 따라 달라질 수 있습니다.
    </p>
  </div>
</div>

<div id="confetti"></div>
<div id="toast"></div>

<script>
(function(){
  'use strict';

  var ITEMS = __ITEMS__;

  /* ---------- 캐릭터별 색 팔레트 (굿즈 태그와 같은 캐릭터) ----------
     main: 대표색(포인트) / bd: 테두리 / bg·bg2: 연한 배경 그라데이션 / ink: 대비 확보한 글자색 */
  var CHAR_THEME = {
    chiikawa:  { main:'#FFB6C9', bd:'#FFB6C9', bg:'#FFFDFD', bg2:'#FFF4F8', ink:'#4A3F45' },  /* 화이트 + 연핑크 볼터치 */
    hachiware: { main:'#2D8CE8', bd:'#2D8CE8', bg:'#E7F3FE', bg2:'#D5EAFD', ink:'#12599E' },  /* 스카이블루 */
    usagi:     { main:'#D98200', bd:'#D98200', bg:'#FFF4DC', bg2:'#FFE9BE', ink:'#8A5100' },  /* 골드옐로 */
    momonga:   { main:'#7E5BEF', bd:'#7E5BEF', bg:'#F1ECFE', bg2:'#E4DAFD', ink:'#4F2FB0' },  /* 라벤더퍼플 */
    kurimanju: { main:'#8D5223', bd:'#8D5223', bg:'#F8EFE5', bg2:'#EFE0CE', ink:'#5F310C' },  /* 체스트넛 브라운 */
    rakko:     { main:'#B05C36', bd:'#B05C36', bg:'#FDEEE7', bg2:'#F9DCCE', ink:'#7A3819' },  /* 웜카라멜 */
    sisa:      { main:'#EA6A17', bd:'#EA6A17', bg:'#FFEEE1', bg2:'#FDDBC6', ink:'#9C3D00' },  /* 오렌지 */
    kani:      { main:'#FF5D9E', bd:'#FF9EC7', bg:'#FFF0F6', bg2:'#FFE2EE', ink:'#C2185B' },  /* 핑크 */
    armor:     { main:'#526273', bd:'#526273', bg:'#EEF1F4', bg2:'#DFE5EB', ink:'#333F4B' },  /* 스틸그레이 */
    chimera:   { main:'#6D28D9', bd:'#6D28D9', bg:'#F1EAFD', bg2:'#E4D7FC', ink:'#4A16A0' },  /* 다크바이올렛 */
    mint:      { main:'#2D9D78', bd:'#2D9D78', bg:'#E6F6F0', bg2:'#D1EEE3', ink:'#146345' }   /* 민트그린(토벌·풀뽑기) */
  };
  var FALLBACK_THEME = { main:'#43323b', bg:'#43323b', bg2:'#43323b', ink:'#ffffff' };

  function themeOf(key){ return CHAR_THEME[key] || FALLBACK_THEME; }

  /* 실패 토스트: 캐릭터 색 배경·테두리·글자 */
  function paintCharToast(el, key){
    var th = CHAR_THEME[key];
    if (!th){ return false; }
    el.style.background = 'linear-gradient(180deg,' + th.bg + ' 0%,' + th.bg2 + ' 100%)';
    el.style.color = th.ink;
    el.style.borderColor = th.bd || th.main;
    el.style.boxShadow = '0 10px 22px -10px ' + th.main + '99, 0 3px 0 ' + th.bg2;
    el.classList.add('char');
    return true;
  }

  /* ---------- 놓쳤을 때 대사 (10종, 셔플 순환 — 직전 대사와 겹치지 않음) ---------- */
  var SLIP_MESSAGES = [
    { c:'momonga',   t:'으윽! 모몽가가 괴롭혔어!' },
    { c:'armor',     t:'으악! 갑옷씨 건드리지 말라니까요!' },
    { c:'usagi',     t:'우라! 우사기가 집게를 휙 채갔어!' },
    { c:'kurimanju', t:"쿠리만쥬: '이건 내 거.'" },
    { c:'rakko',     t:"랏코가 '아깝다아~' 하고 웃었어" },
    { c:'chimera',   t:'키메라가 스르륵 삼켜버렸어!' },
    { c:'mint',      t:'토벌 실패! 집게가 힘을 잃었어…' },
    { c:'mint',      t:'풀뽑기 100개 하고 왔더니 손이 후들후들…' },
    { c:'hachiware', t:"하치와레: '냥… 내가 놓쳤어…'" },
    { c:'chiikawa',  t:"치이카와: '으앙… 다음엔 꼭 잡을게…'" }
  ];
  var slipBag = [];
  var lastSlipIdx = -1;
  function nextSlipMessage(){
    if (!slipBag.length){
      slipBag = shuffle(SLIP_MESSAGES.map(function(_, i){ return i; }));
      // 새 바퀴의 첫 대사가 직전 대사와 겹치면 맨 뒤로 보낸다
      if (slipBag.length > 1 && slipBag[0] === lastSlipIdx){
        var t = slipBag[0];
        slipBag[0] = slipBag[slipBag.length - 1];
        slipBag[slipBag.length - 1] = t;
      }
    }
    lastSlipIdx = slipBag.shift();
    return SLIP_MESSAGES[lastSlipIdx];
  }

  /* ---------- 결과 모달 상단 문구 (주요 캐릭터 8명, 셔플 순환) ---------- */
  var WIN_QUOTES = [
    { c:'chiikawa',  t:'치이카와: "으아… 해냈다!! 이거 봐봐!!"' },
    { c:'hachiware', t:'하치와레: "대단해!! 진짜로 뽑아냈어!"' },
    { c:'usagi',     t:'우사기: "우나 아햐 우랴"' },
    { c:'momonga',   t:'모몽가: "너무 탐나잖아! 이리 내놔!!"' },
    { c:'kurimanju', t:'쿠리만쥬: "캬!!! (술을 마시며)"' },
    { c:'rakko',     t:'랏코: "훌륭한 솜씨군. 1위 감이야!"' },
    { c:'sisa',      t:'시사: "와아!! 대단하십니다 시사~!"' },
    { c:'kani',      t:'카니: "…✨ (기뻐서 집게를 딸깍거린다)"' }
  ];
  var winBag = [], lastWinIdx = -1;
  function nextWinQuote(){
    if (!winBag.length){
      winBag = shuffle(WIN_QUOTES.map(function(_, i){ return i; }));
      if (winBag.length > 1 && winBag[0] === lastWinIdx){
        var t = winBag[0];
        winBag[0] = winBag[winBag.length - 1];
        winBag[winBag.length - 1] = t;
      }
    }
    lastWinIdx = winBag.shift();
    return WIN_QUOTES[lastWinIdx];
  }

  var glass = document.getElementById('glass');
  var rig = document.getElementById('rig');
  var cable = document.getElementById('cable');
  var head = document.getElementById('head');
  var heldEl = document.getElementById('held');
  var prizeLayer = document.getElementById('prizes');
  var chute = document.getElementById('chute');
  var chuteSlot = document.getElementById('chuteSlot');
  var machineEl = document.querySelector('.machine');
  var grabBtn = document.getElementById('grabBtn');
  var leftBtn = document.getElementById('leftBtn');
  var rightBtn = document.getElementById('rightBtn');
  var shuffleBtn = document.getElementById('shuffleBtn');
  var shuffleAgainBtn = document.getElementById('shuffleAgainBtn');
  var overlay = document.getElementById('overlay');
  var mainCard = document.getElementById('mainCard');
  var moreBox = document.getElementById('more');
  var winBadge = document.getElementById('winBadge');
  var soundBtn = document.getElementById('soundBtn');
  var toastEl = document.getElementById('toast');
  var againBtn = document.getElementById('againBtn');
  var shareBtn = document.getElementById('shareBtn');

  var COLS = [0.145, 0.388, 0.632, 0.86];
  var ROWS = [0.775];
  // 바닥 진열 자리(좌→우). 4개를 화면 폭에 꽉 차게 균등 배치한다.
  var FLOOR_SLOTS = [0.14, 0.38, 0.62, 0.86];

  var W = 320, GH = 300, DROP_RATIO = 0.5;   // 배출구가 유리창 아래 가운데 → 집게도 가운데서 떨어뜨린다
  var mode = 'sweep';           // sweep | aim | travel | hold
  var sweepX = 0.34, dir = 1;
  var SPEED = 0.00315;          // 집게 좌우 왕복 속도(기존 0.0021 대비 1.5배)
  var EDGE_HOLD = 30;           // 좌우 끝 정지 30ms — 1.5배 빨라진 리듬에 맞춰 줄임
  var edgeHold = 0;
  var aimTarget = 0.5, travelTarget = 0.5;
  var prizes = [];
  var busy = false, current = null, resizeTimer = null;

  function clamp(v, a, b){ return Math.max(a, Math.min(b, v)); }
  function fmt(n){ return Number(n || 0).toLocaleString('ko-KR'); }
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function esc(s){
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function shuffle(a){
    for (var i = a.length - 1; i > 0; i--){
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  /* ---------- sound ---------- */
  var AC = null, soundOn = true;
  try { soundOn = localStorage.getItem('cc_sound') !== '0'; } catch (e) {}
  function actx(){
    if (!AC){
      try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { AC = null; }
    }
    return AC;
  }
  function beep(f, dur, type, vol, when, f2){
    var a = actx(); if (!a) return;
    if (a.state === 'suspended') { try { a.resume(); } catch (e) {} }
    var t0 = a.currentTime + (when || 0);
    var o = a.createOscillator(), g = a.createGain();
    o.type = type || 'sine';
    o.frequency.setValueAtTime(f, t0);
    if (f2) o.frequency.exponentialRampToValueAtTime(Math.max(30, f2), t0 + dur);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(vol || 0.05, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(a.destination);
    o.start(t0); o.stop(t0 + dur + 0.03);
  }
  function sfx(name){
    if (!soundOn) return;
    if (name === 'tick') beep(660, 0.06, 'square', 0.025, 0, 520);
    else if (name === 'start') beep(300, 0.14, 'sawtooth', 0.04, 0, 540);
    else if (name === 'motor') beep(150, 0.38, 'sawtooth', 0.04, 0, 110);
    else if (name === 'grab') beep(120, 0.12, 'square', 0.06, 0, 80);
    else if (name === 'lift') beep(520, 0.18, 'triangle', 0.045, 0, 800);
    else if (name === 'drop') beep(300, 0.16, 'sine', 0.05, 0, 140);
    else if (name === 'win'){
      [523, 659, 784, 1047].forEach(function(f, i){ beep(f, 0.22, 'triangle', 0.06, i * 0.09); });
      beep(1319, 0.4, 'sine', 0.04, 0.36);
    }
  }
  function paintSound(){
    soundBtn.textContent = soundOn ? '🔊' : '🔇';
    soundBtn.setAttribute('aria-label', soundOn ? '소리 끄기' : '소리 켜기');
  }
  soundBtn.addEventListener('click', function(){
    soundOn = !soundOn;
    try { localStorage.setItem('cc_sound', soundOn ? '1' : '0'); } catch (e) {}
    paintSound();
    if (soundOn) sfx('tick');
  });
  paintSound();

  /* ---------- toast ---------- */
  var toastTimer = null;
  function toast(msg, charKey){
    toastEl.textContent = msg;
    if (!charKey || !paintCharToast(toastEl, charKey)){
      toastEl.removeAttribute('style');
      toastEl.classList.remove('char');
    }
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ toastEl.classList.remove('show'); }, 2600);
  }

  /* ---------- layout ---------- */
  function measure(){
    var r = glass.getBoundingClientRect();
    W = r.width || 320;
    GH = r.height || 300;
  }

  function layout(pool){
    if (!pool){
      // 화면 크기가 바뀌어 다시 그릴 때는 지금 진열된 4개를 그대로 유지한다
      var keep = [];
      for (var q = 0; q < prizes.length; q++) keep.push(prizes[q].item);
      pool = keep.length ? keep : shuffle(ITEMS.slice()).slice(0, FLOOR_SLOTS.length);
    }
    measure();
    prizeLayer.innerHTML = '';
    prizes = [];

    // 배경 캡슐(장식)
    for (var b = 0; b < 12; b++){
      var cap = document.createElement('div');
      var s = 16 + Math.random() * 26;
      cap.className = 'bgcap';
      cap.style.width = s.toFixed(0) + 'px';
      cap.style.height = s.toFixed(0) + 'px';
      cap.style.left = (4 + Math.random() * 88).toFixed(1) + '%';
      cap.style.top = (40 + Math.random() * 46).toFixed(1) + '%';
      var hue = [ '#ffc6da', '#cdb8ff', '#b7e6cf', '#ffe39a', '#b9dcff' ][b % 5];
      cap.style.background = 'radial-gradient(circle at 32% 28%, #ffffff, ' + hue + ' 68%, rgba(255,255,255,.2))';
      prizeLayer.appendChild(cap);
    }

    // 기계 바닥에 4개를 큼직하게 균등 진열 (배출구는 유리창 밖 아래 트레이로 빼서 절대 가리지 않는다)
    var base = Math.round(clamp(W * 0.225, 56, 88));
    var floorBottom = GH * 0.855;
    for (var k = 0; k < FLOOR_SLOTS.length; k++){
      var it = pool[k];
      if (!it) break;
      var size = base;
      var lp = FLOOR_SLOTS[k] * 100 + (Math.random() * 0.7 - 0.35);
      var tp = Math.round(floorBottom - size / 2 + (Math.random() * 4 - 2));
      var el = document.createElement('div');
      el.className = 'prize';
      el.dataset.i = it.i;
      el.style.width = size + 'px';
      el.style.height = size + 'px';
      el.style.left = lp.toFixed(2) + '%';
      el.style.top = tp + 'px';
      el.style.zIndex = String(3 + (k % 2));
      el.style.setProperty('--r', (Math.random() * 10 - 5).toFixed(1) + 'deg');
      el.innerHTML = '<div class="pwrap"><img alt="' + esc(it.n) + '" src="' + esc(it.g) + '" loading="lazy" decoding="async"></div>';
      prizeLayer.appendChild(el);
      prizes.push({ el: el, item: it, row: 2, size: size, cx: lp / 100 * W, cy: tp });
    }
  }

  /* ---------- 굿즈 바꾸기 (🔄) ---------- */
  // 지금 진열된 4개와 겹치지 않도록 나머지에서 새 4개를 고른다
  function pickFreshPool(){
    var used = {};
    for (var i = 0; i < prizes.length; i++) used[prizes[i].item.i] = 1;
    var fresh = ITEMS.filter(function(x){ return !used[x.i]; });
    if (fresh.length < FLOOR_SLOTS.length) fresh = ITEMS.slice();
    return shuffle(fresh.slice()).slice(0, FLOOR_SLOTS.length);
  }

  function shufflePrizes(){
    if (busy) return;
    // 집게가 집었거나 떨어뜨리는 중이면 건너뛴다(모드가 sweep/aim일 때만)
    if (mode !== 'sweep' && mode !== 'aim'){ toast('뽑는 중엔 바꿀 수 없어요!'); return; }
    busy = true;
    shuffleBtn.disabled = true;

    // 배출구에 남아 있던 결과물을 깔끔하게 지운다
    var won = chuteSlot.querySelectorAll('.won');
    for (var i = 0; i < won.length; i++) won[i].remove();
    heldEl.className = 'held';
    heldEl.innerHTML = '';

    layout(pickFreshPool());
    highlight();
    sfx('tick');
    toast('새 굿즈 4개로 바꿨어요! 🔄');

    setTimeout(function(){
      busy = false;
      shuffleBtn.disabled = false;
    }, 200);
  }
  shuffleBtn.addEventListener('click', function(){ shufflePrizes(); });
  if (shuffleAgainBtn){
    shuffleAgainBtn.addEventListener('click', function(){
      closeOverlay();
      setTimeout(shufflePrizes, 60);
    });
  }

  /* ---------- claw ---------- */
  function clawPx(){ return 0.1 * W + sweepX * 0.8 * W; }

  function nearest(){
    var cx = clawPx(), best = null, bd = 1e9;
    for (var i = 0; i < prizes.length; i++){
      var p = prizes[i];
      if (p.el.classList.contains('gone')) continue;
      var d = Math.abs(p.cx - cx);
      if (d < bd){ bd = d; best = p; }
    }
    return best;
  }

  function highlight(){
    var b = nearest();
    for (var i = 0; i < prizes.length; i++){
      var p = prizes[i];
      var on = (p === b) && (mode === 'sweep' || mode === 'aim');
      if (p.el.classList.contains('aimed') !== on) p.el.classList.toggle('aimed', on);
    }
    return b;
  }

  var lastT = 0;
  function frame(ts){
    if (!lastT) lastT = ts;
    var dt = Math.min(48, ts - lastT);
    lastT = ts;

    if (mode === 'sweep'){
      if (edgeHold > 0){
        edgeHold -= dt;
      } else {
        sweepX += dir * SPEED * dt;
        if (sweepX >= 1){ sweepX = 1; dir = -1; edgeHold = EDGE_HOLD; }
        if (sweepX <= 0){ sweepX = 0; dir = 1; edgeHold = EDGE_HOLD; }
      }
    } else if (mode === 'aim'){
      sweepX += (aimTarget - sweepX) * Math.min(1, dt / 70);
      if (Math.abs(aimTarget - sweepX) < 0.002) sweepX = aimTarget;
    } else if (mode === 'travel'){
      sweepX += (travelTarget - sweepX) * Math.min(1, dt / 110);
      if (Math.abs(travelTarget - sweepX) < 0.002) sweepX = travelTarget;
    }

    rig.style.transform = 'translate3d(' + clawPx().toFixed(1) + 'px,0,0)';
    if (mode === 'sweep' || mode === 'aim') highlight();
    requestAnimationFrame(frame);
  }

  function nudge(d){
    if (busy) return;
    mode = 'sweep';
    edgeHold = 0;
    sweepX = clamp(sweepX + d * 0.075, 0, 1);
    dir = d > 0 ? 1 : -1;
    sfx('tick');
    highlight();
  }
  leftBtn.addEventListener('click', function(){ nudge(-1); });
  rightBtn.addEventListener('click', function(){ nudge(1); });

  /* ---------- grab sequence ---------- */
  function showInChute(it){
    var old = chuteSlot.querySelectorAll('.won');
    for (var i = 0; i < old.length; i++) old[i].remove();
    var img = document.createElement('img');
    img.className = 'won';
    img.alt = '';
    img.src = it.g;
    chuteSlot.appendChild(img);
    setTimeout(function(){ if (img.parentNode) img.remove(); }, 6000);
  }

  function splishAt(x, y){
    var s = document.createElement('div');
    s.className = 'splish';
    s.textContent = '💦';
    s.style.left = Math.round(x) + 'px';
    s.style.top = Math.round(y) + 'px';
    glass.appendChild(s);
    setTimeout(function(){ if (s.parentNode) s.remove(); }, 900);
  }

  function playGrab(){
    if (busy) return;
    busy = true;
    grabBtn.disabled = true;
    grabBtn.textContent = '뽑는 중...';
    shuffleBtn.disabled = true;
    sfx('start');

    var p = nearest() || prizes[0];
    if (!p){ reset(); return; }

    var k = (p.cx - 0.1 * W) / (0.8 * W);
    aimTarget = clamp(k, 0, 1);
    mode = 'aim';

    var headOffset = 14 + 36;
    var targetH = clamp(p.cy - p.size * 0.34 - headOffset, 14, GH * 0.72);
    var midH = Math.round(targetH * 0.42);   // 중간 높이에서 힘이 빠지는지 판정
    var failed = false;

    function unlock(){
      busy = false;
      grabBtn.disabled = false;
      grabBtn.textContent = '👇 뽑기!';
      shuffleBtn.disabled = false;
      mode = 'sweep';
    }

    // 80%: 중간 높이에서 집게가 스르륵 풀리고 상품이 바닥으로 뚝 떨어진다
    function slipAway(){
      failed = true;
      head.classList.remove('close');
      head.classList.add('wobble');
      cable.style.height = '14px';
      heldEl.classList.remove('show');
      heldEl.classList.add('slipdrop');
      p.el.classList.remove('gone', 'grabbed');
      p.el.classList.add('fall');
      splishAt(clawPx(), GH * 0.42);
      sfx('drop');
      if (navigator.vibrate) navigator.vibrate([12, 26, 22]);
      var slip = nextSlipMessage();
      toast(slip.t, slip.c);
      if (machineEl) machineEl.classList.add('shake');
      return sleep(620).then(function(){
        if (machineEl) machineEl.classList.remove('shake');
        head.classList.remove('wobble');
        heldEl.classList.remove('slipdrop');
        heldEl.innerHTML = '';
        p.el.classList.remove('fall');
        unlock();
      });
    }

    sleep(200).then(function(){
      mode = 'hold';
      p.el.classList.add('grabbed');
      sfx('motor');
      cable.style.height = Math.round(targetH) + 'px';
      return sleep(410);
    }).then(function(){
      head.classList.add('close');
      sfx('grab');
      if (navigator.vibrate) navigator.vibrate(18);
      return sleep(240);
    }).then(function(){
      // 집었다 → 중간 높이까지 들어올린다
      heldEl.innerHTML = '<img alt="" src="' + esc(p.item.g) + '">';
      heldEl.classList.add('show');
      p.el.classList.add('gone');
      sfx('lift');
      cable.style.height = midH + 'px';
      return sleep(400);
    }).then(function(){
      // 여기서 판정: Math.random() < 0.80 이면 놓친다 (성공은 20%)
      if (Math.random() < 0.80) return slipAway();
      head.classList.add('wobble');
      cable.style.height = '14px';
      return sleep(520);
    }).then(function(){
      if (failed) return;
      head.classList.remove('wobble');
      mode = 'travel';
      travelTarget = DROP_RATIO;
      return sleep(440);
    }).then(function(){
      if (failed) return;
      mode = 'hold';
      cable.style.height = Math.round(GH * 0.46) + 'px';
      return sleep(330);
    }).then(function(){
      if (failed) return;
      head.classList.remove('close');
      heldEl.classList.remove('show');
      heldEl.classList.add('drop');
      sfx('drop');
      return sleep(280);
    }).then(function(){
      if (failed) return;
      heldEl.classList.remove('drop');
      heldEl.innerHTML = '';
      showInChute(p.item);
      return sleep(140);
    }).then(function(){
      if (failed) return;
      openResult(p.item);
      unlock();
    }).catch(function(){
      unlock();
    });
  }
  grabBtn.addEventListener('click', playGrab);

  /* ---------- result ---------- */
  function rankOf(price){
    if (price >= 30000) return { t: '🌈 대박! 이거 뽑았다', bg: 'linear-gradient(90deg,#ffe9ad,#ffd166)', fg: '#7a4b00' };
    if (price >= 15000) return { t: '✨ 좋아! 이거 뽑았다', bg: 'linear-gradient(90deg,#e9e0ff,#d3c2ff)', fg: '#4c2a86' };
    return { t: '🍀 이거 뽑았다', bg: 'linear-gradient(90deg,#ddf6e9,#c7eedd)', fg: '#1d6b4b' };
  }

  function bigCardHTML(it){
    var disc = it.disc ? '<span class="disc">' + it.disc + '%</span>' : '';
    var orig = it.o ? '<s class="po">' + fmt(it.o) + '원</s>' : '';
    return '' +
      '<div class="ph"><img alt="' + esc(it.n) + '" src="' + esc(it.g) + '"></div>' +
      '<div class="meta">' +
        '<div class="chips"><span class="chip kind">' + esc(it.kl) + '</span></div>' +
        '<h2 class="name">' + esc(it.n) + '</h2>' +
        '<div class="price-line">' + disc + '<b>' + fmt(it.p) + '원</b>' + orig + '</div>' +
      '</div>' +
      '<a class="cta" style="background:' + it.cc + '" href="' + esc(it.u) + '" data-pi="' + it.i + '" target="_blank" rel="noopener sponsored">' + esc(it.cta) + ' →</a>';
  }

  function smallCardHTML(it){
    return '' +
      '<a class="mini" href="' + esc(it.u) + '" data-pi="' + it.i + '" target="_blank" rel="noopener sponsored">' +
        '<div class="thumb"><img alt="' + esc(it.n) + '" src="' + esc(it.g) + '" loading="lazy"></div>' +
        '<div class="mini-body">' +
          '<div class="mini-name">' + esc(it.n) + '</div>' +
          '<div class="mini-price"><b>' + fmt(it.p) + '원</b>' + (it.disc ? '<span class="disc">' + it.disc + '%</span>' : '') + '</div>' +
        '</div>' +
        '<span class="mini-cta" style="background:' + it.cc + '">보기</span>' +
      '</a>';
  }

  function morePick(it){
    var sameChar = shuffle(ITEMS.filter(function(x){ return x.i !== it.i && x.c === it.c; }));
    var sameKind = shuffle(ITEMS.filter(function(x){ return x.i !== it.i && x.c !== it.c && x.k === it.k; }));
    var rest = shuffle(ITEMS.filter(function(x){ return x.i !== it.i && x.c !== it.c && x.k !== it.k; }));
    var bag = [sameChar[0], sameChar[1], sameKind[0], sameKind[1]].concat(rest);
    var out = [], seen = {};
    for (var i = 0; i < bag.length && out.length < 2; i++){
      var x = bag[i];
      if (!x || seen[x.i]) continue;
      seen[x.i] = 1;
      out.push(x);
    }
    return out;
  }

  function burst(){
    var layer = document.getElementById('confetti');
    var emo = ['🎉', '✨', '🌸', '⭐', '🍀', '💛'];
    layer.innerHTML = '';
    for (var i = 0; i < 18; i++){
      var s = document.createElement('span');
      s.textContent = emo[i % emo.length];
      s.style.left = (Math.random() * 100).toFixed(1) + '%';
      s.style.animationDelay = (Math.random() * 0.3).toFixed(2) + 's';
      s.style.fontSize = (12 + Math.random() * 14).toFixed(0) + 'px';
      s.style.setProperty('--dx', (Math.random() * 90 - 45).toFixed(0) + 'px');
      layer.appendChild(s);
    }
    setTimeout(function(){ layer.innerHTML = ''; }, 2400);
  }

  function openResult(it){
    current = it;
    var quote = nextWinQuote();
    var th = themeOf(quote.c);
    winBadge.textContent = quote.t;
    winBadge.style.background = 'linear-gradient(90deg,' + th.bg + ' 0%,' + th.bg2 + ' 100%)';
    winBadge.style.color = th.ink;
    winBadge.style.borderColor = th.bd || th.main;
    winBadge.style.boxShadow = '0 3px 0 ' + th.bg2 + ', 0 6px 14px -9px ' + th.main + 'cc';
    mainCard.innerHTML = bigCardHTML(it);
    moreBox.innerHTML = morePick(it).map(smallCardHTML).join('');
    overlay.hidden = false;
    requestAnimationFrame(function(){ overlay.classList.add('show'); });
    burst();
    sfx('win');
    if (navigator.vibrate) navigator.vibrate([20, 40, 60]);
  }

  function closeOverlay(){
    overlay.classList.remove('show');
    setTimeout(function(){ overlay.hidden = true; }, 240);
  }

  function reset(){
    closeOverlay();
    var won = chute.querySelectorAll('.won');
    for (var i = 0; i < won.length; i++) won[i].remove();
    cable.style.height = '14px';
    head.classList.remove('close', 'wobble');
    heldEl.className = 'held';
    heldEl.innerHTML = '';
    current = null;
    busy = false;
    grabBtn.disabled = false;
    grabBtn.textContent = '👇 뽑기!';
    shuffleBtn.disabled = false;
    sweepX = 0.4; dir = 1; mode = 'sweep'; edgeHold = 0;
    layout(shuffle(ITEMS.slice()).slice(0, FLOOR_SLOTS.length));
  }
  againBtn.addEventListener('click', reset);

  function share(){
    if (!current) return;
    var shareUrl = location.origin + location.pathname;
    // 링크는 url 필드로만 한 번 넘긴다. text 안에 URL을 또 넣으면 공유 시트가 링크를 2개로 보낸다.
    var shareText = '나 치이카와 굿즈뽑기에서 "' + current.n + '" 뽑았어! 이거 사줘!! 🐹🎁\n' + fmt(current.p) + '원짜리 굿즈, 5초면 뽑을 수 있어';
    if (navigator.share){
      navigator.share({ title: '치이카와 굿즈뽑기', text: shareText, url: shareUrl }).catch(function(){});
      return;
    }
    var copyText = shareText + ' 👉 ' + shareUrl;
    if (navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(copyText).then(function(){
        toast('결과가 복사됐어요. 붙여넣기 하세요 📋');
      }).catch(function(){ toast('결과를 길게 눌러 복사해 주세요 📋'); });
    } else {
      toast('결과를 길게 눌러 복사해 주세요 📋');
    }
  }
  shareBtn.addEventListener('click', share);

  window.addEventListener('resize', function(){
    if (busy) return;
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(layout, 260);
  });

  layout();
  requestAnimationFrame(frame);
})();
</script>

<script>
(function(){
  try {
    try {
      var qp = new URLSearchParams(location.search);
      if (qp.get("me") === "1") {
        localStorage.setItem("sc_ignore_me", "1");
        var t = document.createElement("div");
        t.textContent = "✅ 내 기기 방문·클릭 집계 제외 완료!";
        t.style.cssText = "position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#03c75a;color:#fff;padding:10px 16px;border-radius:12px;font-size:13px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
        document.body.appendChild(t);
        setTimeout(function(){ t.remove(); }, 3500);
      } else if (qp.get("me") === "0") {
        localStorage.removeItem("sc_ignore_me");
      }
      if (localStorage.getItem("sc_ignore_me") === "1") return;
    } catch (e) {}
    var NS = "sweet-cucumber-shoping-v1";
    var BASE = "https://abacus.jasoncameron.dev/hit/" + NS + "/";
    var kst = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
    function ping(k) { fetch(BASE + k, { mode: "no-cors", keepalive: true }).catch(function(){}); }
    if (!sessionStorage.getItem("sc_pv_chiikawa_game_" + kst)) {
      sessionStorage.setItem("sc_pv_chiikawa_game_" + kst, "1");
      ping("total_views");
      ping("views_chiikawa_game");
      ping("day_" + kst);
      ping("day_" + kst + "_chiikawa_game");
    }
    if (!localStorage.getItem("sc_uv_v1")) {
      localStorage.setItem("sc_uv_v1", "1");
      ping("unique_visitors");
    }
    var _lastHit = 0;
    function _hit(e) {
      var a = e.target && e.target.closest ? e.target.closest("a") : null;
      if (a && a.href && (a.href.indexOf("naver.me") !== -1 || a.href.indexOf("coupa.ng") !== -1 || a.href.indexOf("link.coupang.com") !== -1)) {
        var now = Date.now();
        if (now - _lastHit < 700) return;
        _lastHit = now;
        ping("product_clicks");
        ping("clicks_" + kst);
        ping("clicks_page_chiikawa_game");
        var pi2 = a.getAttribute("data-pi");
        if (pi2 !== null && pi2 !== "") {
          ping("prod_" + pi2);
          var pn2 = Number(pi2);
          if (isFinite(pn2)) ping("grp_" + Math.floor(pn2 / 32));
        }
      }
    }
    document.addEventListener("click", _hit, true);
  } catch (e) {}
})();
</script>
</body>
</html>
"""


def build():
    items = build_items()
    data_js = json.dumps(items, ensure_ascii=False, separators=(',', ':'))
    html = TEMPLATE.replace('__ITEMS__', data_js).replace('__COUNT__', f'{len(items)}개')
    open(OUT_PATH, 'w', encoding='utf-8').write(html)
    print(f"Generated chiikawa-game.html with {len(items)} items ({len(html):,} bytes)")


if __name__ == '__main__':
    build()
