#!/usr/bin/env python3
"""PWA 메타 태그를 각 페이지 HTML과 해당 빌더 템플릿에 삽입한다(멱등)."""
import re
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# 파일 → (theme-color, status-bar-style)
LIGHT = ("#FAF9F6", "default")
DARK_BLUE = ("#0B101B", "black-translucent")

PAGES = {
    "store.html": LIGHT,
    "chiikawa.html": LIGHT,
    "need-finder.html": LIGHT,
    "hot-deals.html": LIGHT,
    "heating-calc.html": LIGHT,
    "chiikawa-game.html": None,   # 이미 theme-color(#ffe3ee) 있음 → 추가하지 않음
    "gift-picker.html": None,
    "living-test.html": None,
    "lol-pick.html": DARK_BLUE,
    "lol-test.html": DARK_BLUE,
}

BUILDERS = {
    "build_chiikawa.py": LIGHT,
    "build_need_finder.py": LIGHT,
    "build_hot.py": LIGHT,
    "build_chiikawa_game.py": None,
    "build_gift.py": None,
    "build_living.py": None,
    "build_lol.py": DARK_BLUE,
    "build_test.py": DARK_BLUE,
}

MARK = '<link rel="manifest" href="./manifest.json" />'


def block(theme, ind):
    lines = [
        "<!-- PWA: 홈 화면 앱 설치 -->",
        MARK,
        '<link rel="apple-touch-icon" href="./apple-touch-icon.png" sizes="180x180" />',
        '<link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png" />',
        '<link rel="icon" type="image/png" sizes="512x512" href="./icon-512.png" />',
    ]
    if theme:
        theme_color, status = theme
        lines += [
            '<meta name="theme-color" content="%s" />' % theme_color,
            '<meta name="apple-mobile-web-app-capable" content="yes" />',
            '<meta name="mobile-web-app-capable" content="yes" />',
            '<meta name="apple-mobile-web-app-status-bar-style" content="%s" />' % status,
        ]
    else:
        lines += [
            '<meta name="apple-mobile-web-app-capable" content="yes" />',
            '<meta name="mobile-web-app-capable" content="yes" />',
            '<meta name="apple-mobile-web-app-status-bar-style" content="default" />',
        ]
    lines += [
        '<meta name="apple-mobile-web-app-title" content="Buying sense" />',
        '<script defer src="./pwa.js"></script>',
    ]
    return "".join(ind + l + "\n" for l in lines)


def patch(path, theme):
    p = os.path.join(BASE, path)
    src = open(p, encoding="utf-8").read()
    if MARK in src:
        print("skip (already)", path)
        return
    lines = src.split("\n")
    for i, line in enumerate(lines):
        if 'name="viewport"' in line:
            ind = line[: len(line) - len(line.lstrip())]
            # viewport 메타가 여러 줄로 쪼개진 경우 대비: 같은 줄에서 /> 로 끝나지 않으면 다음 줄까지
            if "/>" not in line:
                for j in range(i + 1, min(i + 4, len(lines))):
                    if "/>" in lines[j]:
                        i = j
                        break
            lines.insert(i + 1, block(theme, ind).rstrip("\n"))
            break
    else:
        raise SystemExit("viewport meta not found: " + path)
    open(p, "w", encoding="utf-8").write("\n".join(lines))
    print("patched", path)


for f, th in PAGES.items():
    patch(f, th)
for f, th in BUILDERS.items():
    patch(f, th)
