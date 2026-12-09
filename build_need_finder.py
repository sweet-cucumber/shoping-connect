# -*- coding: utf-8 -*-
"""data/painpoints.json(+data/pain_taxonomy.py) + data/products.json → need-finder.html

3단계 드릴다운: 1) 큰 결핍  2) 구체적 상황  3) 세부 해결 방식 → 꿀템 최대 10개 처방.
결핍별 '나랑 비슷한 결핍을 겪는 사람들' 숫자는 abacus need_{id} 카운터를 그대로 읽는다.
데이터가 없으면 products.json 만으로 최소 처방을 만든다(빌드가 죽지 않게).
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
PP = os.path.join(DATA, "painpoints.json")
PRODUCTS = os.path.join(DATA, "products.json")
OUT = os.path.join(BASE, "need-finder.html")
KST = timezone(timedelta(hours=9))

sys.path.insert(0, DATA)

# 처방전 '복약 지도' 한 줄 — 세부 처방(leaf)마다 실제 쓰임새를 짧게 적어 둔다.
# (처방이 바뀌면 여기만 고치면 된다. 없는 처방은 처방 노트(why)로 대신한다.)
RX_TIPS = {
    "cold_room_seal": "틈새 폭을 재서 5mm 여유 있게 붙이기",
    "cold_room_heat": "문 닫고 10분, 사람 쪽으로 풍향 두기",
    "cold_room_floor": "잠들기 30분 전에 미리 켜 두기",
    "cold_work_feet": "발밑 30cm 안쪽, 오래 직접 대지는 않기",
    "cold_work_hand": "핫팩은 천에 싸서 손목 안쪽에",
    "cold_work_desk": "허리보다 배에 두면 오래 앉아도 덜 시려요",
    "cold_car_hand": "운전 전 5분 예열, 장갑은 손끝 여유 있게",
    "cold_car_neck": "목과 귀를 한 번에 감싸는 넥워머가 편해요",
    "cold_car_wait": "시동 직후 손난로를 품에 넣어 두기",
    "cold_sleep_bed": "잠들 땐 끄고, 취침 전 30분만 켜기",
    "cold_sleep_wear": "얇은 내의 + 잠옷 두 겹이 더 따뜻해요",
    "cold_sleep_feet": "발목까지 덮는 수면양말이 가장 따뜻해요",
    "food_meal_quick": "데우기만 하면 되니 냉동실 앞칸에 두기",
    "food_meal_soup": "끓인 뒤 3분 더 두면 국물이 깊어져요",
    "food_meal_cook": "기름 두르지 말고 중불 예열부터",
    "food_snack_choco": "한 조각씩 소분해 두면 과식이 줄어요",
    "food_snack_nut": "하루 한 줌(20g)씩 미리 소분해 두기",
    "food_snack_night": "먹고 2시간은 눕지 않기",
    "food_drink_coffee": "원두는 개봉 후 소분해 냉동 보관",
    "food_drink_tea": "85도 물에 2분 우리내기",
    "food_drink_cup": "뜨거운 물은 3분 예열 후 담기",
    "clean_bath_spray": "뿌린 뒤 5분 두고 물로 헹구면 끝",
    "clean_bath_sink": "기름때는 뜨거운 물에 한 번 불려 두기",
    "clean_bath_hand": "손등까지 30초, 물은 미지근하게",
    "clean_floor_vacuum": "바닥 → 책상 순서로 매일 같은 동선",
    "clean_floor_hair": "흡입구는 바닥에 붙여 천천히 한 번 더",
    "clean_floor_mop": "마른 걸레로 물기 한 번 더 잡기",
    "clean_laundry_dry": "수건은 펴서, 옷은 간격 두고 걸기",
    "clean_laundry_iron": "스팀은 옷 안쪽에서, 걸이에 걸고 다리기",
    "clean_laundry_smell": "세탁조는 월 1회 통세척까지가 한 세트",
    "ache_neck_massage": "아픈 곳 주변부터 10분, 세게 누르지 않기",
    "ache_neck_pillow": "베개 높이는 어깨 넓이만큼이 기준",
    "ache_neck_heat": "10분 데우고 10분 쉬기, 잠들 땐 떼기",
    "ache_wrist_brace": "손목이 중립일 때 조이고 잘 땐 풀기",
    "ache_wrist_stretch": "하루 3번, 30초씩 천천히 늘리기",
    "ache_wrist_massage": "손끝 → 팔꿈치 방향으로 가볍게",
    "ache_leg_calf": "발목 → 무릎 방향으로 10분",
    "ache_leg_foot": "발바닥 아치를 굴리듯 30초씩",
    "ache_leg_roll": "아픈 부위는 피하고 주변만 굴리기",
    "dry_air_big": "물은 매일 갈고 2~3일에 한 번 통세척",
    "dry_air_small": "책상에서 팔 하나 거리, 물때 방지가 핵심",
    "dry_air_clean": "자동세척이라도 주 1회 물통은 비우기",
    "dry_skin_lip": "입술은 세로로, 하루 3~4번 얇게",
    "dry_skin_hand": "손 씻고 물기 남은 상태에서 바로 바르기",
    "dry_skin_face": "세안 후 3분 안에 보습 단계까지",
    "dry_static_hair": "드라이 후 식은 머리에 소량만",
    "dry_static_air": "필터는 2주에 한 번 털어 주기",
    "sleep_cant_light": "빛은 문틈까지 막아야 체감이 와요",
    "sleep_cant_mind": "전등은 낮추고 캔들·무드등만 켜 두기",
    "sleep_cant_pose": "베개 높이부터 맞추면 자세가 따라와요",
    "sleep_wake_noise": "잠들 때만 착용, 알람은 따로",
    "sleep_wake_body": "허리 아래를 받치는 두께부터 조절",
    "sleep_wake_air": "취침 1시간 전부터 습도 50% 맞추기",
    "sleep_morning_deep": "같은 시간에 불 끄기, 30분 전부터 낮추기",
    "sleep_morning_bedding": "침구는 2주에 한 번 세탁이 기본",
    "sleep_morning_routine": "불 끄기 30분 전, 조명부터 낮추기",
    "messy_desk_tray": "자주 쓰는 것만 손 닿는 앞줄에",
    "messy_desk_monitor": "모니터 아래 공간부터 비우면 넓어져요",
    "messy_room_box": "라벨 붙이고 세로로 세워 수납",
    "messy_room_shelf": "높은 칸엔 가벼운 것, 낮은 칸엔 무거운 것",
    "messy_room_closet": "계절 것부터 압축해 위칸으로",
    "messy_small_wall": "무타공은 벽 재질 확인이 먼저",
    "messy_small_multi": "바퀴 달린 걸로 하나만, 이동이 답",
    "messy_small_hide": "눈에 안 보이는 자리부터 정해 두기",
    "noise_neighbor_mat": "가구 다리 밑까지 함께 깔기",
    "noise_neighbor_step": "실내화는 바닥 소리를 줄이는 두께로",
    "noise_neighbor_ear": "귀마개는 말랑할 때 접어 넣기",
    "noise_focus_anc": "노이즈캔슬링은 저음에서 먼저 체감",
    "noise_focus_plug": "작게 말아 천천히 넣고 30초 기다리기",
    "noise_focus_room": "문틈과 창틈을 먼저 막기",
    "noise_night_ear": "잠들 때만 착용, 아침엔 꼭 빼기",
    "noise_night_curtain": "커튼은 창보다 좌우로 20cm 넓게",
    "noise_night_rug": "발소리 나는 자리만 부분으로",
    "gift_house_scent": "향은 약하게, 거실엔 1~2개만",
    "gift_house_cup": "포장 상태로 한 번 열어 확인하기",
    "gift_house_living": "집에 놓을 땐 크기부터 확인",
    "gift_food_sweet": "유통기한 짧으니 받는 날 기준으로",
    "gift_food_health": "개봉 후엔 밀폐 용기에",
    "gift_food_drink": "원두·티백은 개봉일 표시해 두기",
    "gift_budget_1": "예산 안에서 개수로 무게감 주기",
    "gift_budget_3": "3만원대는 포장이 절반이에요",
    "gift_budget_premium": "특별한 건 하나로, 대신 포장에 힘주기",
    "car_smell_diffuser": "송풍구에 꽂고 1주일에 한 번 강도 조절",
    "car_smell_new": "먼저 환기, 그다음 방향제를 약하게",
    "car_smell_clean": "먼저 흡입, 마지막에 세정 코팅",
    "car_dirty_dust": "공기구멍·시트 틈 위주로 천천히",
    "car_dirty_glass": "안쪽은 김서림 방지, 바깥은 유막 제거",
    "car_drive_mount": "시야 가리지 않는 송풍구·대시보드 끝에",
    "car_drive_care": "세차 후 유리 → 타이어 순서로 마무리",
}


def attach_tips(data):
    """처방전 복약 지도 문구를 세부 처방마다 붙인다(없으면 처방 노트로 대신)."""
    for cat in data.get("categories") or []:
        for g in cat.get("groups") or []:
            for lf in g.get("leaves") or []:
                lf["tip"] = RX_TIPS.get(lf.get("id"), "") or (cat.get("why") or "")
    return data


def fallback_data(products):
    """painpoints.json 이 없을 때 사전에서 바로 최소 트리를 만든다."""
    from pain_taxonomy import TAXONOMY

    def rate(row):
        try:
            p = int(str(row.get("p", "0")).replace(",", "") or 0)
            o = int(str(row.get("o", "0")).replace(",", "") or 0)
            if o > p > 0:
                return round((1 - p / o) * 100)
        except Exception:
            pass
        return 0

    cats = []
    for cat in TAXONOMY:
        groups = []
        for g in cat["groups"]:
            leaves = []
            for lf in g["leaves"]:
                picks = []
                for row in products:
                    t = row.get("n") or ""
                    if not t or not row.get("u") or not row.get("g"):
                        continue
                    if not any(k in t for k in lf["kw"]):
                        continue
                    picks.append(dict(i=row.get("i"), n=row.get("n"), s=row.get("s") or "",
                                      p=row.get("p"), o=row.get("o") or "", rate=rate(row),
                                      g=row.get("g"), u=row.get("u"),
                                      clicks=int(row.get("clicks") or 0)))
                if len(picks) >= 2:
                    leaves.append(dict(id=lf["id"], emoji=lf.get("emoji") or "•",
                                       title=lf["title"], count=len(picks[:10]), widened=False,
                                       items=picks[:10]))
            if leaves:
                groups.append(dict(id=g["id"], emoji=g.get("emoji") or "•", title=g["title"],
                                   count=len(leaves), leaves=leaves))
        if groups:
            cats.append(dict(id=cat["id"], emoji=cat["emoji"], title=cat["title"], sub=cat["sub"],
                             why=cat["why"], score=0.0, people_key=f"need_{cat['id']}",
                             groups=groups, leaves=sum(len(g["leaves"]) for g in groups)))
    now = datetime.now(KST)
    return dict(schema=3, generated_at=now.strftime("%Y-%m-%d %H:%M:%S"),
                generated_label=now.strftime("%m월 %d일 %H:%M").replace(" 0", " "),
                live=False, total_items=sum(len(l["items"]) for c in cats
                                            for g in c["groups"] for l in g["leaves"]),
                categories=cats)


def load():
    products = json.load(open(PRODUCTS, encoding="utf-8"))
    try:
        data = json.load(open(PP, encoding="utf-8"))
        if not data.get("categories"):
            raise ValueError("empty")
    except Exception:
        data = fallback_data(products)
    return data, len(products)


# ---------------------------------------------------------------------------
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
<meta name="theme-color" content="#FAF9F6" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="default" />
<meta name="apple-mobile-web-app-title" content="Buying sense" />
<script defer src="./pwa.js"></script>
<title>결핍 처방전 | 지금 제일 불편한 것 고르면 꿀템 처방</title>
<meta name="description" content="외풍 때문에 추울 때, 밥 차리기 귀찮을 때, 청소가 싫을 때. 지금 제일 불편한 것을 3단계로 좁혀서 딱 맞는 꿀템을 처방합니다. 매일 아침 자동 갱신." />
<meta property="og:title" content="🩺 결핍 처방전 | Buying sense" />
<meta property="og:description" content="큰 결핍 → 상황 → 해결 방식, 3단계로 좁혀 딱 맞는 꿀템을 처방합니다." />
<meta property="og:type" content="website" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&family=Nanum+Pen+Script&display=swap" rel="stylesheet" />
<link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css" />
<style>
  :root{
    --paper:#FBF7EC; --paper-2:#FFFDF7; --ink:#1E2320; --muted:#6C6A62; --line:#DED5C2;
    --green:#0E7C66; --green-dark:#0A5F4E; --green-soft:#E4F2EC;
    --stamp:#C9403A; --mustard:#E8A83B;
    --shadow:0 18px 40px -22px rgba(30,35,32,.45);
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{
    margin:0; color:var(--ink); background:
      radial-gradient(circle at 12% 6%, #FFF8E6 0, transparent 45%),
      radial-gradient(circle at 88% 0%, #EAF4EF 0, transparent 40%),
      var(--paper);
    font-family:'Pretendard Variable',Pretendard,'Noto Sans KR', -apple-system, BlinkMacSystemFont, system-ui, sans-serif;
    -webkit-font-smoothing:antialiased;
    padding-bottom:calc(28px + env(safe-area-inset-bottom));
  }
  a{color:inherit;text-decoration:none}
  .wrap{max-width:980px;margin:0 auto;padding:0 16px}
  /* 상단 바 */
  .topbar{position:sticky;top:0;z-index:40;backdrop-filter:blur(10px);
    background:rgba(251,247,236,.9);border-bottom:1px solid var(--line)}
  .topbar-in{display:flex;align-items:center;justify-content:space-between;gap:10px;
    max-width:980px;margin:0 auto;padding:10px 16px}
  .brand{display:flex;align-items:center;gap:9px;font-weight:900;letter-spacing:-.02em;font-size:15px}
  .brand img{width:30px;height:30px;border-radius:9px;object-fit:cover;border:1px solid var(--line)}
  .brand span small{display:block;font-size:10.5px;font-weight:600;color:var(--muted);letter-spacing:0}
  .btn-store{flex:0 0 auto;background:var(--green);color:#fff;font-size:12px;font-weight:800;
    padding:9px 13px;border-radius:11px;border:1px solid var(--green-dark);white-space:nowrap}
  /* 히어로 */
  .hero{padding:24px 0 4px}
  .kicker{display:inline-flex;align-items:center;gap:7px;font-size:11.5px;font-weight:800;
    letter-spacing:.04em;color:var(--green-dark);background:var(--green-soft);
    border:1px solid #C9E3D8;border-radius:999px;padding:6px 11px}
  .dot{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 0 0 rgba(14,124,102,.5);
    animation:pulse 2.2s infinite}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(14,124,102,.45)}70%{box-shadow:0 0 0 9px rgba(14,124,102,0)}100%{box-shadow:0 0 0 0 rgba(14,124,102,0)}}
  h1{margin:13px 0 0;font-size:clamp(25px,6.8vw,38px);line-height:1.18;letter-spacing:-.035em;font-weight:900}
  h1 em{font-style:normal;position:relative;white-space:nowrap}
  h1 em::after{content:"";position:absolute;left:-2px;right:-2px;bottom:2px;height:9px;
    background:linear-gradient(90deg,rgba(232,168,59,.55),rgba(232,168,59,.22));z-index:-1;border-radius:3px}
  .lede{margin:10px 0 0;color:#4B4A44;font-size:14px;line-height:1.62;max-width:36em}
  /* 진행 표시 */
  .progress-wrap{position:sticky;top:52px;z-index:30;background:linear-gradient(180deg,rgba(251,247,236,.97),rgba(251,247,236,.86));
    padding:10px 0 8px;margin-top:16px;border-bottom:1px solid rgba(222,213,194,.7)}
  .progress{display:flex;align-items:center;gap:10px;max-width:980px;margin:0 auto;padding:0 16px}
  .steps{display:flex;align-items:center;gap:6px;flex:1;min-width:0}
  .seg{height:5px;border-radius:3px;background:#E7DFCD;flex:1;overflow:hidden}
  .seg i{display:block;height:100%;width:0;background:var(--green);border-radius:3px;transition:width .3s}
  .seg.on i{width:100%}
  .stepno{font-size:11.5px;font-weight:900;color:var(--green-dark);letter-spacing:.06em;white-space:nowrap}
  .crumb{font-size:11px;color:var(--muted);font-weight:700;overflow:hidden;text-overflow:ellipsis;
    white-space:nowrap;max-width:52%}
  /* 선택 카드 */
  .qhead{display:flex;align-items:baseline;gap:8px;margin:20px 0 10px}
  .qhead .q{font-size:11px;font-weight:900;letter-spacing:.14em;color:var(--stamp)}
  .qhead h2{margin:0;font-size:16px;letter-spacing:-.02em;font-weight:900}
  .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  @media(min-width:620px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
  @media(min-width:900px){.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
  .pick{position:relative;text-align:left;cursor:pointer;background:var(--paper-2);
    border:1.5px solid var(--line);border-radius:16px;padding:14px 13px 14px;min-height:86px;
    display:flex;flex-direction:column;gap:6px;font-family:inherit;color:inherit;
    transition:transform .16s,border-color .16s,box-shadow .16s;overflow:hidden}
  .pick:hover{transform:translateY(-2px);border-color:#B9CDBF;box-shadow:0 10px 20px -16px rgba(30,35,32,.5)}
  .pick:active{transform:translateY(0)}
  .pick .emo{font-size:24px;line-height:1}
  .pick .tt{font-size:13.5px;font-weight:900;letter-spacing:-.02em;line-height:1.32}
  .pick .ss{font-size:11px;color:var(--muted);line-height:1.4;font-weight:500}
  .pick .people{margin-top:auto;align-self:flex-start;display:inline-flex;align-items:center;gap:5px;
    padding:5px 10px 5px 8px;border-radius:999px;background:#F2F8F4;border:1px solid #D5E7DD;
    color:#2F5C4B;font-size:11.5px;font-weight:600;line-height:1.25;letter-spacing:-.01em;
    white-space:nowrap;font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1;
    transition:background .16s,border-color .16s}
  .pick .people .em{font-size:11.5px;line-height:1;opacity:.9;transform:translateY(-.5px)}
  .pick .people .lb{letter-spacing:-.005em}
  .pick .people .dot{color:#A3BFB2;font-weight:400;margin:0 -1px;font-size:12px}
  .pick .people b{font-weight:700;color:var(--green-dark);letter-spacing:-.015em}
  .pick:hover .people{background:var(--green-soft);border-color:#C4DCCF}
  .pick .people.zero{color:#8C897E;background:#F6F3EA;border-color:#E6E0D1}
  .pick .people.zero .dot{color:#B3AE9F}
  .pick .people.zero b{color:#77746A}
  @media(max-width:520px){
    .pick .people{font-size:10.5px;padding:4px 8px 4px 7px;gap:4px}
    .pick .people .em{font-size:10px}
    .pick .people .dot{font-size:11px;margin:0 -2px}
  }
  @media(max-width:380px){
    .pick .people{font-size:10px;padding:3.5px 7px 3.5px 6px;gap:3px}
    .pick .people .em{font-size:9.5px}
  }
  .pick .n{font-size:10px;font-weight:800;color:#A7A294;letter-spacing:.02em}
  .arrow{position:absolute;right:11px;bottom:11px;color:#BEB6A2;font-size:13px}
  /* 처방전(Rx) — 진짜 처방전 용지 */
  .rx{margin:24px 0 0;position:relative;background:#FFFCF3;
    background-image:repeating-linear-gradient(180deg,rgba(43,48,42,.038) 0 1px,transparent 1px 32px);
    border:1px solid #E2D8BF;border-radius:3px;padding:0 0 15px;overflow:hidden;color:#22261F;
    box-shadow:0 1px 0 #fff inset,0 22px 46px -28px rgba(30,35,32,.6)}
  .rx::before{content:"";position:absolute;left:33px;top:0;bottom:0;width:1px;background:rgba(201,64,58,.26)}
  .rx::after{content:"";position:absolute;inset:6px;border:1px solid rgba(226,216,191,.85);
    border-radius:2px;pointer-events:none}
  .rx-top{position:relative;display:flex;align-items:flex-start;justify-content:space-between;gap:10px;
    padding:17px 16px 12px 44px;border-bottom:1px solid #E2D8BF}
  .rx-clinic{display:flex;align-items:center;gap:9px;min-width:0}
  .rx-mark{flex:0 0 auto;font-family:'Noto Sans KR',sans-serif;font-weight:900;font-size:27px;line-height:.9;
    color:var(--green-dark);letter-spacing:-.02em;position:relative}
  .rx-mark i{font-style:normal;font-size:12px;vertical-align:7px;margin-left:-1px;letter-spacing:0}
  .rx-clinic b{display:block;font-size:12.5px;font-weight:900;letter-spacing:-.02em;line-height:1.25}
  .rx-clinic small{display:block;font-size:8px;letter-spacing:.13em;color:#9A9078;font-weight:800;margin-top:3px}
  .rx-stamp{flex:0 0 auto;transform:rotate(-9deg);color:var(--stamp);
    border:2.5px solid var(--stamp);border-radius:4px;padding:5px 9px 4px;text-align:center;line-height:1.05;
    box-shadow:inset 0 0 0 2px rgba(201,64,58,.13);opacity:.94;mix-blend-mode:multiply}
  .rx-stamp b{display:block;font-size:12.5px;font-weight:900;letter-spacing:.07em}
  .rx-stamp span{display:block;font-size:7.5px;font-weight:900;letter-spacing:.05em;margin-top:2px}
  .rx-titlebar{padding:13px 16px 11px 44px}
  .rx-titlebar h3{margin:0;font-size:clamp(19px,5.4vw,24px);font-weight:900;letter-spacing:.1em}
  .rx-titlebar h3 small{font-size:9px;letter-spacing:.18em;color:#9A9078;margin-left:7px;font-weight:900}
  .rx-titlebar .meta{margin-top:5px;font-size:9.5px;line-height:1.5;color:#8A8271;font-weight:800;
    letter-spacing:.03em;display:flex;gap:7px;flex-wrap:wrap;align-items:center}
  .rx-titlebar .meta i{font-style:normal;color:#C6BCA2}
  .rx-form{margin:0 16px 0 44px;width:calc(100% - 60px);border-collapse:collapse;
    border-top:1.5px solid #2B302A;border-bottom:1.5px solid #2B302A}
  .rx-form th,.rx-form td{padding:7px 7px 7px 0;border-bottom:1px solid #E6DEC9;text-align:left;vertical-align:top}
  .rx-form tr:last-child th,.rx-form tr:last-child td{border-bottom:0}
  .rx-form th{width:54px;font-size:9.5px;font-weight:900;letter-spacing:.05em;color:#7E7563;white-space:nowrap}
  .rx-form td{font-size:12.5px;font-weight:700;line-height:1.45;letter-spacing:-.01em}
  .rx-form td.dx{font-size:14px;font-weight:900;letter-spacing:-.02em;line-height:1.35}
  .rx-form td.sym{font-size:12.5px;font-weight:800}
  .rx-form td .sub{display:block;font-size:10px;color:#8A8271;font-weight:600;margin-top:2px;letter-spacing:0}
  .rx-guide{margin:11px 16px 2px 44px;background:#FFFAE9;border:1px dashed #DCCC9E;
    border-left:3px solid var(--green);border-radius:2px;padding:9px 11px 10px}
  .rx-guide b{display:block;font-size:9px;letter-spacing:.15em;color:#A08535;font-weight:900;margin-bottom:2px}
  .rx-guide p{margin:0;font-family:'Nanum Pen Script',cursive;font-size:17.5px;
    line-height:1.4;color:#4A4130}
  .rx-people{margin:9px 16px 0 44px;display:inline-flex;align-items:center;gap:5px;background:#F1F7F3;
    border:1px solid #D3E6DB;color:#2F6350;border-radius:999px;padding:4px 10px 4px 8px;
    font-size:11px;font-weight:700;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
  .rx-people .em{font-size:11px;line-height:1;opacity:.9}
  .rx-people .dot{color:#A3BFB2;font-weight:400;margin:0 -1px;font-size:12px}
  .rx-people b{font-weight:800;color:var(--green-dark)}
  .rx-items{margin:10px 16px 0 44px}
  .rx-items-head{display:flex;align-items:baseline;justify-content:space-between;gap:8px;
    font-size:9px;letter-spacing:.14em;font-weight:900;color:#8A8271;
    border-bottom:1px solid #C9BFA6;padding-bottom:5px}
  .rx-item{display:flex;gap:10px;padding:12px 0 11px;border-bottom:1px dashed #DDD3BA}
  .rx-item:last-child{border-bottom:0}
  .it-no{flex:0 0 26px;text-align:center;padding-top:1px}
  .it-no b{display:block;font-size:15px;font-weight:900;letter-spacing:-.03em;color:#2B302A;
    font-variant-numeric:tabular-nums;line-height:1.1}
  .it-no small{display:block;font-size:7px;letter-spacing:.05em;color:#A29879;font-weight:900;margin-top:3px}
  .rx-item .thumb{flex:0 0 58px;width:58px;height:58px;border-radius:3px;overflow:hidden;background:#F3EEDF;
    border:1px solid #E2D8BF;display:flex;align-items:center;justify-content:center;font-size:19px}
  .rx-item .thumb img{width:100%;height:100%;object-fit:cover;display:block}
  .it-body{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
  .it-label{font-size:8px;font-weight:900;letter-spacing:.1em;color:#A29879}
  .it-name{font-size:12.2px;font-weight:700;line-height:1.4;letter-spacing:-.01em;
    display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .it-use{font-family:'Nanum Pen Script',cursive;font-size:15px;color:#6E6247;line-height:1.3}
  .it-use::before{content:"용법 · ";font-family:'Pretendard Variable',Pretendard,'Noto Sans KR',sans-serif;
    font-size:8.5px;font-weight:900;color:#B0A383;letter-spacing:.06em}
  .it-price{display:flex;align-items:center;gap:5px;flex-wrap:wrap;font-size:10px;color:#8A8271}
  .it-price b{font-size:13.5px;font-weight:900;color:#22261F;letter-spacing:-.02em}
  .it-price s{color:#B3AB96;font-size:10px}
  .it-price .off{background:#FBE7E4;color:var(--stamp);font-weight:900;font-size:9px;padding:1px 5px;border-radius:3px}
  .it-price .pop{color:#8A8271;font-weight:700;font-size:9px}
  .it-go{margin-top:3px;align-self:flex-start;display:inline-flex;align-items:center;gap:4px;
    background:#232823;color:#FFFCF3;font-size:10.5px;font-weight:800;padding:6px 10px;border-radius:3px;
    border:1px solid #11150F;letter-spacing:-.01em;transition:background .15s}
  .it-go:hover{background:#3C4239}
  .rx-foot{margin:13px 16px 0 44px;border-top:1.5px solid #2B302A;padding-top:9px}
  .rx-signline{display:flex;align-items:flex-end;justify-content:space-between;gap:10px}
  .rx-signline .clinic{font-size:9.5px;font-weight:800;color:#7E7563;letter-spacing:.01em;line-height:1.5}
  .rx-signline .sign{font-family:'Nanum Pen Script',cursive;font-size:19px;color:#2F5C4B;text-align:right;line-height:1}
  .rx-signline .sign small{display:block;font-family:'Pretendard Variable',Pretendard,'Noto Sans KR',sans-serif;
    font-size:8px;font-weight:900;color:#A29879;letter-spacing:.12em;margin-top:3px}
  .rx-again{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;margin-top:11px;
    background:#fff;border:1.5px solid #2B302A;color:#22261F;border-radius:3px;
    padding:11px 14px;font-family:inherit;font-size:12.5px;font-weight:900;letter-spacing:-.01em;cursor:pointer;
    transition:background .15s,color .15s}
  .rx-again:hover{background:#232823;color:#FFFCF3}
  .rx-again span{font-size:13px;line-height:1}
  /* 진단 중 로딩 — 처방전이 나오기 전 5초 대기 화면 */
  .rxload{margin:22px 0 0;position:relative;overflow:hidden;text-align:center;
    background:#FFFCF3;border:1px solid #E2D8BF;border-radius:3px;padding:26px 18px 22px;
    box-shadow:0 1px 0 #fff inset,0 22px 46px -28px rgba(30,35,32,.6)}
  .rxload::after{content:"";position:absolute;inset:6px;border:1px solid rgba(226,216,191,.85);
    border-radius:2px;pointer-events:none}
  .rxload-icon{display:inline-block;font-size:36px;line-height:1;transform-origin:50% 60%;
    animation:rxbeat 1.3s ease-in-out infinite}
  @keyframes rxbeat{0%,100%{transform:scale(1) rotate(-5deg);opacity:.9}
    50%{transform:scale(1.14) rotate(5deg);opacity:1}}
  .rxload-title{margin:12px 0 0;font-size:clamp(15px,4.4vw,18px);font-weight:900;
    letter-spacing:-.02em;line-height:1.4}
  .rxload-sub{margin:7px 0 0;font-size:11.5px;font-weight:600;color:#8A8271;line-height:1.55}
  .rxload-steps{margin:18px auto 0;max-width:330px;display:grid;gap:7px;text-align:left}
  .rxload-step{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:700;
    color:#B4AC99;letter-spacing:-.01em;transition:color .3s,opacity .3s}
  .rxload-step i{flex:0 0 auto;font-style:normal;font-weight:900;font-size:10.5px;color:#C6BCA2;
    transition:color .3s}
  .rxload-step .ck{flex:0 0 auto;margin-left:auto;font-size:11px;font-weight:900;color:var(--green);
    opacity:0;transition:opacity .3s}
  .rxload-step.on{color:#22261F}
  .rxload-step.on i{color:var(--green-dark)}
  .rxload-step.done{color:#7E7563}
  .rxload-step.done i{color:var(--green)}
  .rxload-step.done .ck{opacity:1}
  .rxload-bar{margin:18px auto 0;max-width:360px;height:8px;border-radius:999px;overflow:hidden;
    background:#EFE7D5;border:1px solid #E2D8BF}
  .rxload-bar > i{display:block;height:100%;width:0;border-radius:999px;
    background:linear-gradient(90deg,#0E7C66,#35B394)}
  .rxload-pct{margin-top:9px;display:flex;align-items:baseline;justify-content:center;gap:8px;
    font-size:10.5px;font-weight:800;letter-spacing:.04em;color:#8A8271;text-transform:none}
  .rxload-pct b{font-size:15px;font-weight:900;color:var(--green-dark);letter-spacing:-.02em;
    font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1}
  @media(max-width:520px){
    .rxload{padding:22px 14px 19px}
    .rxload-steps{max-width:none;padding:0 2px}
    .rxload-step{font-size:11.5px}
    .rxload-icon{font-size:31px}
    .rx::before{left:26px}
    .rx-top{padding:15px 13px 11px 34px}
    .rx-titlebar{padding:12px 13px 10px 34px}
    .rx-form,.rx-guide,.rx-items,.rx-foot,.rx-people{margin-left:34px;margin-right:13px}
    .rx-form{width:calc(100% - 47px)}
    .rx-mark{font-size:23px}
    .rx-clinic b{font-size:11.5px}
    .rx-clinic small{font-size:7px;letter-spacing:.1em}
    .rx-stamp{padding:4px 7px 3px}
    .rx-stamp b{font-size:11px}
    .rx-form th{width:48px;font-size:9px}
    .rx-form td{font-size:11.8px}
    .rx-form td.dx{font-size:12.8px}
    .rx-item{gap:8px}
    .rx-item .thumb{flex:0 0 50px;width:50px;height:50px}
    .it-no{flex:0 0 22px}
    .it-no b{font-size:13px}
  }
  /* 버튼 */
  .nav{display:flex;gap:8px;margin-top:18px;flex-wrap:wrap}
  .btn{background:var(--paper-2);border:1.5px solid var(--line);border-radius:11px;padding:10px 14px;
    font-size:12px;font-weight:800;color:#4B4A44;cursor:pointer;font-family:inherit}
  .btn:hover{border-color:#B9CDBF;background:#fff}
  .btn.primary{background:var(--green);color:#fff;border-color:var(--green-dark)}
  .btn.primary:hover{background:var(--green-dark)}
  /* 하단 */
  .tail{margin:26px 0 0;display:grid;gap:10px}
  .cta{display:flex;align-items:center;justify-content:space-between;gap:12px;background:#1E2320;color:#fff;
    border-radius:16px;padding:16px 18px}
  .cta .t{font-size:11px;font-weight:800;color:#9EE0CB;letter-spacing:.08em}
  .cta .d{font-size:14px;font-weight:900;margin-top:3px;letter-spacing:-.02em}
  .small{display:flex;gap:8px;flex-wrap:wrap;font-size:11px;color:var(--muted);font-weight:600}
  .small a{background:var(--paper-2);border:1px solid var(--line);border-radius:9px;padding:7px 10px}
  .disclaimer{margin:16px 0 0;font-size:10.5px;line-height:1.7;color:#8A877C}
  .disclaimer b{color:#5F5D55}
  .empty{padding:26px 18px;text-align:center;color:var(--muted);font-size:13px}
  .fade{animation:fade .3s ease-out both}
  @keyframes fade{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  @media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>

<div class="topbar">
  <div class="topbar-in">
    <a class="brand" href="./index.html">
      <img src="./logo.png" alt="Buying sense" />
      <span>Buying sense<small>결핍 처방전</small></span>
    </a>
    <a class="btn-store" href="./store.html">전체 상품관 →</a>
  </div>
</div>

<div class="progress-wrap" id="progressWrap" hidden>
  <div class="progress">
    <span class="stepno" id="stepNo">1 / 3</span>
    <div class="steps" aria-hidden="true">
      <span class="seg" id="seg1"><i></i></span>
      <span class="seg" id="seg2"><i></i></span>
      <span class="seg" id="seg3"><i></i></span>
    </div>
    <span class="crumb" id="crumb"></span>
  </div>
</div>

<main class="wrap">
  <section class="hero" id="hero">
    <span class="kicker"><i class="dot"></i>오늘의 추천 · __UPDATED__ KST</span>
    <h1>지금 제일 불편한 거,<br /><em>3단계로 좁혀</em> 처방해 드립니다</h1>
    <p class="lede">
      큰 결핍에서 시작해 <b>상황 → 해결 방식</b>까지 세 번만 고르면,
      그 자리에 딱 맞는 꿀템을 많게는 10개까지 넉넉하게 골라 드립니다.
    </p>
  </section>

  <section id="stage" aria-live="polite"></section>

  <div class="tail">
    <a class="cta" href="./store.html">
      <div>
        <div class="t">MORE GOODS</div>
        <div class="d">처방템 말고 더 둘러보기 — 전체 __PRODUCT_COUNT__개 상품관</div>
      </div>
      <span aria-hidden="true">→</span>
    </a>
    <div class="small">
      <a href="./index.html">← 홈</a>
      <a href="./gift-picker.html">🎁 선물 자판기</a>
      <a href="./living-test.html">🏠 자취력 테스트</a>
      <a href="./hot-deals.html">🔥 반값 특가</a>
    </div>
    <p class="disclaimer">
      <b>※</b> 본 사이트는 <b>네이버 쇼핑커넥트</b> 및 <b>쿠팡 파트너스</b> 활동의 일환으로,
      링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
      가격·재고·상세 스펙은 판매처 사정에 따라 변동될 수 있으니 최종 구매 전 상세페이지를 확인해 주세요.
      처방은 상품 데이터를 바탕으로 자동 구성되며, 의학적 조언이 아닙니다.
    </p>
  </div>
</main>

<script>
window.__PP = __PP_JSON__;
</script>
<script>
(function () {
  "use strict";
  var PP = window.__PP || { categories: [] };
  var cats = PP.categories || [];
  var stage = document.getElementById("stage");
  var stepNo = document.getElementById("stepNo");
  var crumb = document.getElementById("crumb");
  var progressWrap = document.getElementById("progressWrap");
  var segs = [document.getElementById("seg1"), document.getElementById("seg2"), document.getElementById("seg3")];
  var state = { l1: null, l2: null, l3: null };
  var counts = {};

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function won(v) {
    if (v == null || v === "") return "";
    return String(v).replace(/[^0-9]/g, "").replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "원";
  }
  function catById(id) { return cats.filter(function (c) { return c.id === id; })[0]; }
  function groupById(c, id) { return (c.groups || []).filter(function (g) { return g.id === id; })[0]; }
  function leafById(g, id) { return (g.leaves || []).filter(function (l) { return l.id === id; })[0]; }

  function peopleLine(id, extra) {
    var c = catById(id);
    var n = c && c.signals ? c.signals : 0;
    return '<span class="people' + (extra ? " " + extra : "") + '">' +
      '<span class="em" aria-hidden="true">👥</span>' +
      '<span class="lb">나랑 비슷한 결핍</span>' +
      '<span class="dot" aria-hidden="true">·</span>' +
      '<b>' + n + '건</b></span>';
  }

  function renderProgress(step) {
    progressWrap.hidden = step < 1;
    stepNo.textContent = step + " / 3";
    segs.forEach(function (s, i) { s.classList.toggle("on", i < step); });
    var parts = [];
    if (state.l1 && step > 1) parts.push(catById(state.l1).title);
    if (state.l2 && step > 2) parts.push(groupById(catById(state.l1), state.l2).title);
    crumb.textContent = parts.join(" › ");
  }

  // ---------- 1단계 ----------
  function renderStep1() {
    clearRxTimers();
    state = { l1: null, l2: null, l3: null };
    document.getElementById("hero").hidden = false;
    renderProgress(1);
    stage.innerHTML =
      '<div class="qhead"><span class="q">STEP 1</span><h2>지금 제일 불편한 건 뭐예요?</h2></div>' +
      '<div class="grid" id="g1"></div>';
    document.getElementById("g1").innerHTML = cats.map(function (c) {
      return '<button class="pick" type="button" data-l1="' + esc(c.id) + '">' +
        '<span class="emo" aria-hidden="true">' + (c.emoji || "🩺") + '</span>' +
        '<span class="tt">' + esc(c.title) + '</span>' +
        '<span class="ss">' + esc(c.sub || "") + '</span>' +
        peopleLine(c.id) +
        '<span class="arrow" aria-hidden="true">›</span>' +
        '</button>';
    }).join("");
  }

  // ---------- 2단계 ----------
  function renderStep2() {
    clearRxTimers();
    var c = catById(state.l1);
    document.getElementById("hero").hidden = true;
    renderProgress(2);
    stage.innerHTML =
      '<div class="qhead"><span class="q">STEP 2</span><h2>' + esc(c.title) + ' — 어떤 상황이에요?</h2></div>' +
      '<div class="grid" id="g2"></div>' +
      '<div class="nav"><button class="btn" type="button" id="back1">← 이전 단계</button></div>';
    document.getElementById("g2").innerHTML = c.groups.map(function (g) {
      return '<button class="pick" type="button" data-l2="' + esc(g.id) + '">' +
        '<span class="emo" aria-hidden="true">' + (g.emoji || "•") + '</span>' +
        '<span class="tt">' + esc(g.title) + '</span>' +
        '<span class="arrow" aria-hidden="true">›</span>' +
        '</button>';
    }).join("");
    document.getElementById("back1").onclick = renderStep1;
  }

  // ---------- 3단계 ----------
  function renderStep3() {
    clearRxTimers();
    var c = catById(state.l1);
    var g = groupById(c, state.l2);
    renderProgress(3);
    stage.innerHTML =
      '<div class="qhead"><span class="q">STEP 3</span><h2>' + esc(g.title) + ' — 어떤 쪽이에요?</h2></div>' +
      '<div class="grid" id="g3"></div>' +
      '<div id="rxWrap"></div>' +
      '<div class="nav"><button class="btn" type="button" id="back2">← 이전 단계</button></div>';
    renderLeaves();
    document.getElementById("back2").onclick = renderStep2;
  }

  function renderLeaves() {
    var c = catById(state.l1);
    var g = groupById(c, state.l2);
    var box = document.getElementById("g3");
    box.innerHTML = g.leaves.map(function (lf) {
      var on = state.l3 === lf.id;
      return '<button class="pick" type="button" data-l3="' + esc(lf.id) + '"' +
        (on ? ' style="border-color:var(--green);background:#F3FAF6;box-shadow:0 0 0 3px rgba(14,124,102,.14)"' : '') + '>' +
        '<span class="emo" aria-hidden="true">' + (lf.emoji || "•") + '</span>' +
        '<span class="tt">' + esc(lf.title) + '</span>' +
        (on ? '<span class="arrow" style="color:var(--green)" aria-hidden="true">✓</span>' : '') +
        '</button>';
    }).join("");
  }

  // ---------- 진단 중 로딩 (약 5초) ----------
  var RX_LOAD_MS = 4900;   // 처방전이 뜨기까지 대기 시간(4.9초)
  var RX_STEPS = [
    [0,    "선택하신 증상 확인 중…"],
    [1450, "병명 판독 중…"],
    [3100, "맞춤 처방전 발행 중…"]
  ];
  var rxTimers = [];
  var rxRaf = 0;
  function nowMs() { return (window.performance && performance.now) ? performance.now() : Date.now(); }
  function clearRxTimers() {
    if (rxRaf) { cancelAnimationFrame(rxRaf); rxRaf = 0; }
    rxTimers.forEach(function (t) { clearTimeout(t); clearInterval(t); });
    rxTimers = [];
  }
  function showRxLoading() {
    clearRxTimers();
    var wrap = document.getElementById("rxWrap");
    if (!wrap) return;
    var rows = RX_STEPS.map(function (s, i) {
      return '<div class="rxload-step" data-i="' + i + '">' +
        '<i aria-hidden="true">' + (i + 1) + ')</i>' +
        '<span>' + esc(s[1]) + '</span>' +
        '<span class="ck" aria-hidden="true">✓</span></div>';
    }).join("");
    wrap.innerHTML =
      '<article class="rxload fade" id="rxLoad" role="status" aria-live="polite" aria-busy="true">' +
        '<span class="rxload-icon" aria-hidden="true">🩺</span>' +
        '<h3 class="rxload-title">진단 결과를 분석하는 중입니다…</h3>' +
        '<p class="rxload-sub">3단계로 고르신 증상을 처방 데이터와 대조하고 있어요. 잠깐만요.</p>' +
        '<div class="rxload-steps">' + rows + '</div>' +
        '<div class="rxload-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div>' +
        '<div class="rxload-pct"><b>0%</b><span id="rxLoadNote">증상 확인 중</span></div>' +
      '</article>';

    var boxes = wrap.querySelectorAll(".rxload-step");
    var barFill = wrap.querySelector(".rxload-bar > i");
    var barBox = wrap.querySelector(".rxload-bar");
    var pctEl = wrap.querySelector(".rxload-pct b");
    var noteEl = document.getElementById("rxLoadNote");
    var notes = ["증상 확인 중", "병명 판독 중", "처방전 작성 중"];
    var started = nowMs();
    var curStep = -1, curPct = -1, finished = false;

    function finish() {
      if (finished) return;
      finished = true;
      clearRxTimers();
      renderRx();
    }
    function paint() {
      if (finished) return;
      var t = nowMs() - started;
      var pct = t / RX_LOAD_MS;
      if (pct > 1) pct = 1;
      var p = Math.round(pct * 100);
      if (p !== curPct) {
        curPct = p;
        barFill.style.width = p + "%";
        pctEl.textContent = p + "%";
        barBox.setAttribute("aria-valuenow", String(p));
      }
      var step = 0;
      for (var i = 0; i < RX_STEPS.length; i++) if (t >= RX_STEPS[i][0]) step = i;
      if (step !== curStep) {
        curStep = step;
        for (var j = 0; j < boxes.length; j++) {
          boxes[j].classList.toggle("on", j === step);
          boxes[j].classList.toggle("done", j < step);
        }
        if (noteEl) noteEl.textContent = notes[step];
      }
      rxRaf = requestAnimationFrame(paint);
    }
    rxRaf = requestAnimationFrame(paint);
    rxTimers.push(setTimeout(finish, RX_LOAD_MS));

    var y = wrap.getBoundingClientRect().top + window.pageYOffset - 96;
    window.scrollTo({ top: y, behavior: "smooth" });
  }

  // ---------- 처방전(Rx) ----------
  // 진단명 — 상황(2단계)마다 실제 처방전처럼 읽히는 병명을 붙인다.
  var DX = {
    cold_room: "원룸 한랭 노출", cold_work: "책상 앞 말초 냉증",
    cold_car: "출퇴근 차량 한랭 노출", cold_sleep: "침상 냉기",
    food_meal: "한 끼 결식 위험", food_snack: "입 심심·당 충전 부족", food_drink: "따뜻한 한 잔 갈증",
    clean_bath: "욕실·주방 위생 피로", clean_floor: "바닥 먼지 축적", clean_laundry: "빨래 건조 지연",
    ache_neck: "거북목·승모근 과긴장", ache_wrist: "손목 과사용", ache_leg: "종아리 부종·피로",
    dry_air: "실내 건조", dry_skin: "피부 장벽 건조", dry_static: "정전기·모발 푸석",
    sleep_cant: "수면 개시 곤란", sleep_wake: "야간 각성", sleep_morning: "비회복성 수면",
    messy_desk: "책상 혼잡", messy_room: "수납 부족·물건 적체", messy_small: "원룸 공간 압박",
    noise_neighbor: "층간소음 과민", noise_focus: "집중 방해 소음", noise_night: "야간 소음 각성",
    gift_house: "집들이 선물 선택 마비", gift_food: "먹거리 선물 고민", gift_budget: "예산 한정 선물 선택",
    car_smell: "차량 실내 냄새 불쾌", car_dirty: "차량 실내 오염·유리 김서림", car_drive: "차량 운전 편의 결핍"
  };
  function dxName(c, g) {
    var base = DX[g.id];
    if (!base) {
      base = String(g.title || "").replace(
        /\s*(이|가)?\s*(신경 쓰여요|쓰여요|힘들어요|싫어요|필요해요|좋아요|싶어요|없어요|같아요|당겨요|귀찮아요|고민이에요|불편해요|시려워요|차가워요|얇아요|아파요|붓어요|깨요|와요|막막해요|정해져 있어요|쌓여요|넘쳐요|떠요|들려요|집중이 안 돼요)$/,
        "").trim() || g.title || c.title;
    }
    return base + " 증후군";
  }
  function rxNo(lf) {
    var at = String(PP.generated_at || "");
    var y = at.slice(0, 4) || "0000";
    var md = (at.slice(5, 7) + at.slice(8, 10)) || "0000";
    var idx = 0, catsArr = PP.categories || [];
    for (var i = 0; i < catsArr.length; i++) {
      var gs = catsArr[i].groups || [];
      for (var j = 0; j < gs.length; j++) {
        for (var k = 0; k < gs[j].leaves.length; k++) {
          idx++;
          if (gs[j].leaves[k].id === lf.id) {
            return "RX-" + y + "-" + md + "-" + String(idx).padStart(3, "0");
          }
        }
      }
    }
    return "RX-" + y + "-" + md;
  }
  function itemHtml(it, n, tip) {
    var img = it.g ? '<img src="' + esc(it.g) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.display=\'none\'" />' : "";
    var off = it.rate ? '<span class="off">' + it.rate + '% ↓</span>' : "";
    var orig = (it.o && it.rate) ? '<s>' + won(it.o) + '</s>' : "";
    var pop = (it.clicks && it.clicks > 0) ? '<span class="pop">방문자 클릭 ' + it.clicks + '</span>' : "";
    var u = String(it.u || "");
    var isCoupang = u.indexOf("coupang") > -1 || u.indexOf("coupa.ng") > -1;
    var no = String(n + 1).padStart(2, "0");
    return '<div class="rx-item">' +
      '<div class="it-no"><b>' + no + '</b></div>' +
      '<div class="thumb">' + (img || "🧴") + '</div>' +
      '<div class="it-body">' +
        '<div class="it-label">처방 품목 ' + no + '</div>' +
        '<div class="it-name">' + esc(it.n) + '</div>' +
        (tip ? '<div class="it-use">' + esc(tip) + '</div>' : '') +
        '<div class="it-price"><b>' + won(it.p) + '</b>' + orig + off + pop + '</div>' +
        '<a class="it-go" href="' + esc(it.u) + '" target="_blank" rel="noopener sponsored nofollow" ' +
           'data-idx="' + esc(it.i) + '">' + (isCoupang ? "쿠팡에서 바로 보기" : "제휴링크로 바로 보기") + ' ↗</a>' +
      '</div></div>';
  }

  function renderRx() {
    var c = catById(state.l1);
    var g = groupById(c, state.l2);
    var lf = leafById(g, state.l3);
    var wrap = document.getElementById("rxWrap");
    if (!lf) { wrap.innerHTML = ""; return; }
    var at = String(PP.generated_at || "");
    var dateDot = at.slice(0, 10).replace(/-/g, ".") || "—";
    var issued = at ? at.slice(0, 16) + " KST" : (PP.generated_label || "");
    var no = rxNo(lf);
    var tip = lf.tip || c.why || "";
    var items = lf.items || [];
    var lastNo = items.length ? (items.length < 10 ? "0" : "") + items.length : "—";
    var range = items.length ? (items.length === 1 ? "01" : "01 – " + lastNo) : "—";
    wrap.innerHTML =
      '<article class="rx fade" aria-label="결핍 처방전">' +
        '<div class="rx-top">' +
          '<div class="rx-clinic">' +
            '<span class="rx-mark" aria-hidden="true">R<i>x</i></span>' +
            '<div><b>Buying sense 결핍 클리닉</b>' +
              '<small>BUYING SENSE DEFICIENCY CLINIC</small></div>' +
          '</div>' +
          '<div class="rx-stamp" aria-label="처방 완료"><b>처방 완료</b><span>' + esc(dateDot) + '</span></div>' +
        '</div>' +
        '<div class="rx-titlebar">' +
          '<h3>결핍 처방전<small>PRESCRIPTION</small></h3>' +
          '<div class="meta"><span>' + esc(no) + '</span><i>·</i><span>발행 ' + esc(issued) + '</span></div>' +
        '</div>' +
        '<table class="rx-form"><tbody>' +
          '<tr><th>병명</th><td class="dx">' + esc(dxName(c, g)) + '</td></tr>' +
          '<tr><th>주요 증상</th><td class="sym">' + esc(lf.title) +
            '<span class="sub">' + esc(c.title) + ' › ' + esc(g.title) + '</span></td></tr>' +
          '<tr><th>처방 품목</th><td>' + items.length + '품목' +
            '<span class="sub">' + (items.length ? '처방 품목 ' + range : '맞는 상품을 찾는 중') +
            ' · 복약 지도 참조</span></td></tr>' +
          '<tr><th>발행처</th><td>Buying sense 결핍 클리닉' +
            '<span class="sub">담당 · Dr. Buying sense (자동 처방 시스템)</span></td></tr>' +
        '</tbody></table>' +
        (tip ? '<div class="rx-guide"><b>복약 지도 · 사용 안내</b><p>' + esc(tip) + '</p></div>' : '') +
        peopleLine(c.id, "rx-people") +
        '<div class="rx-items">' +
          '<div class="rx-items-head"><span>처방 결과 · 처방 품목</span><span>' +
            range + '</span></div>' +
          (items.length
            ? items.map(function (it, i) { return itemHtml(it, i, tip); }).join("")
            : '<div class="empty" style="padding:18px 4px">이 처방은 아직 맞는 상품을 찾지 못했어요.</div>') +
        '</div>' +
        '<div class="rx-foot">' +
          '<div class="rx-signline">' +
            '<span class="clinic">위 처방은 상품 데이터를 바탕으로 자동 구성되었으며,<br />의학적 진단·조언이 아닙니다.</span>' +
            '<span class="sign">Buying sense<small>CLINICIAN SIGN</small></span>' +
          '</div>' +
          '<button class="rx-again" type="button" id="rxAgain">' +
            '<span aria-hidden="true">🔄</span>다른 처방전 받기</button>' +
        '</div>' +
      '</article>';
    var again = document.getElementById("rxAgain");
    if (again) {
      again.onclick = function () {
        renderStep1();
        window.scrollTo({ top: 0, behavior: "smooth" });
      };
    }
    var y = wrap.getBoundingClientRect().top + window.pageYOffset - 96;
    window.scrollTo({ top: y, behavior: "smooth" });
  }

  // ---------- 이벤트 ----------
  stage.addEventListener("click", function (e) {
    var b1 = e.target.closest("[data-l1]");
    if (b1) {
      state.l1 = b1.getAttribute("data-l1");
      state.l2 = null; state.l3 = null;
      hit(state.l1);
      renderStep2();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    var b2 = e.target.closest("[data-l2]");
    if (b2) {
      state.l2 = b2.getAttribute("data-l2");
      state.l3 = null;
      renderStep3();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    var b3 = e.target.closest("[data-l3]");
    if (b3) {
      state.l3 = b3.getAttribute("data-l3");
      renderLeaves();
      showRxLoading();
    }
  });

  // ---------- 사람 수 집계 (abacus need_{id}) ----------
  var IS_ME = false;
  try {
    // ?me=1 로 처음 들어온 경우엔 아래 집계 스크립트가 플래그를 세팅하기 전이므로
    // 쿼리도 함께 본다(본인 클릭이 사람 수에 섞이지 않게).
    IS_ME = localStorage.getItem("sc_ignore_me") === "1" ||
            new URLSearchParams(location.search).get("me") === "1";
  } catch (e) {}
  var NS = "sweet-cucumber-shoping-v1";
  var GET = "https://abacus.jasoncameron.dev/get/" + NS + "/";
  var HIT = "https://abacus.jasoncameron.dev/hit/" + NS + "/";

  function hit(id) {
    if (IS_ME) return;
    fetch(HIT + "need_" + id, { mode: "no-cors", keepalive: true }).catch(function () {});
  }
  function loadCounts() {
    // 화면 숫자는 수집 데이터 건수(c.signals)를 쓴다.
    // 방문자 선택은 abacus need_{id} 에 조용히 쌓이기만 하고, 표시에는 쓰지 않는다.
  }

  if (!cats.length) {
    stage.innerHTML = '<div class="empty">처방 데이터를 준비 중입니다. 잠시 뒤 새로고침해 주세요.</div>';
    return;
  }
  renderStep1();
  loadCounts();
})();
</script>

<!-- 방문·클릭 집계 (store.html 과 같은 abacus 네임스페이스, ?me=1 본인 제외) -->
<script>
(function () {
  try {
    try {
      var qp = new URLSearchParams(location.search);
      if (qp.get("me") === "1") {
        localStorage.setItem("sc_ignore_me", "1");
        var t = document.createElement("div");
        t.textContent = "✅ 내 기기 방문·클릭 집계 제외 완료!";
        t.style.cssText = "position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#03c75a;color:#fff;padding:10px 16px;border-radius:12px;font-size:13px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
        document.body.appendChild(t);
        setTimeout(function () { t.remove(); }, 3500);
      } else if (qp.get("me") === "0") {
        localStorage.removeItem("sc_ignore_me");
      }
      if (localStorage.getItem("sc_ignore_me") === "1") return;
    } catch (e) {}
    var NS = "sweet-cucumber-shoping-v1";
    var BASE = "https://abacus.jasoncameron.dev/hit/" + NS + "/";
    var kst = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
    function ping(k) {
      fetch(BASE + k, { mode: "no-cors", keepalive: true }).catch(function () {});
    }
    if (!sessionStorage.getItem("sc_pv_need_finder_" + kst)) {
      sessionStorage.setItem("sc_pv_need_finder_" + kst, "1");
      ping("total_views");
      ping("views_need_finder");
      ping("day_" + kst);
      ping("day_" + kst + "_need_finder");
    }
    if (!localStorage.getItem("sc_uv_v1")) {
      localStorage.setItem("sc_uv_v1", "1");
      ping("unique_visitors");
    }
    var last = 0;
    // 상품 링크 클릭은 click 이벤트로만 집계한다(pointerdown 사용 안 함).
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest("a[data-idx]") : null;
      if (!a) return;
      var now = Date.now();
      if (now - last < 700) return;
      last = now;
      var idx = Number(a.getAttribute("data-idx"));
      ping("product_clicks");
      ping("clicks_" + kst);
      ping("clicks_page_need_finder");
      if (!isNaN(idx) && idx >= 0) {
        ping("prod_" + idx);
        ping("grp_" + Math.floor(idx / 32));
      }
    }, true);
  } catch (e) {}
})();
</script>
</body>
</html>
"""


def main():
    data, product_count = load()
    attach_tips(data)
    cats = data["categories"]
    updated = data.get("generated_label") or datetime.now(KST).strftime("%m월 %d일 %H:%M")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = (TEMPLATE
            .replace("__PP_JSON__", payload)
            .replace("__UPDATED__", updated)
            .replace("__PRODUCT_COUNT__", f"{product_count:,}"))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)

    groups = sum(len(c["groups"]) for c in cats)
    leaves = sum(len(g["leaves"]) for c in cats for g in c["groups"])
    items = sum(len(l["items"]) for c in cats for g in c["groups"] for l in g["leaves"])
    print(f"need-finder.html: {len(html):,} chars · {len(cats)} 결핍 · {groups} 상황 · "
          f"{leaves} 세부 · {items} 상품")
    for c in cats:
        for g in c["groups"]:
            if len(g["leaves"]) < 2:
                print("[warn] 세부 단계 2개 미만:", c["title"], ">", g["title"])


if __name__ == "__main__":
    main()
