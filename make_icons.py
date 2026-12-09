#!/usr/bin/env python3
"""Buying sense PWA 아이콘 생성 — 'BS' 모노그램 배지.

크림(#FAF9F6) 바탕 가운데 둥근 다크(#1E1E1E) 카드, 그 안에 크림색 'BS'와
네이버 그린(#03C75A) 포인트 점. 아이콘 마스크(안드로이드)와 iOS 둥근 모서리
크롭에서 안전하도록 모든 요소를 가운데 80% 안전영역에 배치한다.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
CREAM = (250, 249, 246, 255)      # #FAF9F6
INK = (30, 30, 30, 255)           # #1E1E1E
INK_SOFT = (40, 40, 43, 255)      # #28282B (카드 살짝 밝게 → 대비 부드럽게)
CREAM_TEXT = (250, 249, 246, 255)
GREEN = (3, 199, 90, 255)         # #03C75A

FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
S = 4  # 슈퍼샘플 배율


def draw_icon(size_px: int) -> Image.Image:
    W = size_px * S
    img = Image.new("RGB", (W, W), CREAM[:3])
    d = ImageDraw.Draw(img)

    # 1) 카드(둥근 사각형) — 1024 기준 704px, 가운데 정렬
    card = int(W * 0.722)
    radius = int(card * 0.265)
    x0 = (W - card) // 2
    y0 = (W - card) // 2
    # 아주 옅은 그림자 (아이콘 자체가 평평해 보이지 않게)
    shadow = Image.new("RGB", (W, W), CREAM[:3])
    sd = ImageDraw.Draw(shadow)
    for i, a in enumerate([8, 6, 4, 2]):
        off = int(W * 0.010) + i * int(W * 0.006)
        sd.rounded_rectangle([x0 - off, y0 + off, x0 + card + off, y0 + card + off],
                             radius=radius + off, fill=(190, 186, 178))
    img = Image.blend(img, shadow, 0.13)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x0 + card, y0 + card], radius=radius, fill=INK_SOFT)

    # 2) 'BS' 텍스트 — 카드 폭의 약 60%에 맞춰 크기 계산 (자간 살짝 좁게)
    target_w = card * 0.610
    fs = int(card * 0.62)
    while fs > 10:
        f = ImageFont.truetype(FONT_PATH, fs)
        track = -int(fs * 0.045)
        w_b = d.textlength("B", font=f)
        w_s = d.textlength("S", font=f)
        total = w_b + track + w_s
        if total <= target_w:
            break
        fs -= 2
    f = ImageFont.truetype(FONT_PATH, fs)
    track = -int(fs * 0.045)
    bbox = f.getbbox("BS")
    cap_h = bbox[3] - bbox[1]

    # 세로: 텍스트 시각 중심(대문자 높이 기준)을 카드 중심보다 살짝 위로
    text_center_y = y0 + card * 0.487
    top_y = text_center_y - cap_h / 2 - bbox[1]

    # 가로: 'BS' + 초록 점까지 포함해 카드 가운데 정렬
    dot_r = card * 0.043
    dot_gap = card * 0.030
    total_w = w_b + track + w_s + dot_gap + dot_r * 2
    start_x = x0 + (card - total_w) / 2

    d.text((start_x, top_y), "B", font=f, fill=CREAM_TEXT)
    sx = start_x + w_b + track
    d.text((sx, top_y), "S", font=f, fill=CREAM_TEXT)

    # 3) 초록 점 — S 오른쪽 아래, 베이스라인에 붙여 마침표처럼
    dot_cx = sx + w_s + dot_gap + dot_r
    dot_cy = top_y + bbox[1] + cap_h - dot_r
    d.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=GREEN)

    return img.resize((size_px, size_px), Image.LANCZOS)


def main():
    for name, size in [("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)]:
        ic = draw_icon(size)
        out = os.path.join(BASE, name)
        ic.save(out, "PNG", optimize=True)
        print(name, ic.size, os.path.getsize(out), "bytes")
    # 미리보기(확인용) — 1024 렌더
    draw_icon(1024).save(os.path.join(BASE, "icon-preview-1024.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
