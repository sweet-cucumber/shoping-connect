from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math

FONT_BOLD = '/workspace/work/fonts/Pretendard-Bold.otf'

def lerp(a, b, t): return int(a + (b - a) * t)

def grad_bg(size, c1, c2):
    img = Image.new('RGB', (size, size), c1)
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * size)
            # add subtle radial highlight
            dx, dy = x / size - 0.5, y / size - 0.5
            r = min(1.0, math.hypot(dx, dy) * 1.6)
            base = (lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t))
            glow = (int(base[0] + 20 * (1 - r)), int(base[1] + 24 * (1 - r)), int(base[2] + 40 * (1 - r)))
            px[x, y] = glow
    return img

def draw_rings(img, cx, cy, scale, rings=17, base_r=0.36):
    size = img.size[0]
    over = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    colors = [(155, 140, 255), (91, 214, 255), (51, 214, 166)]
    for i in range(rings, 0, -1):
        r = size * base_r * scale * (i / rings)
        col = colors[(rings - i) % 3]
        alpha = int(110 + 130 * (i / rings))
        w = max(2, int(size * 0.008 * (1.5 if i % 4 == 0 else 1)))
        # wobbly ring via arc segments
        box = [cx - r, cy - r, cx + r, cy + r]
        start = (i * 37) % 360
        # draw broken arcs like fingerprint
        for k in range(3):
            s = start + k * 120
            e = s + 92
            d.arc(box, s, e, fill=col + (alpha,), width=w)
    # center dot
    r0 = size * 0.045 * scale
    d.ellipse([cx - r0, cy - r0, cx + r0, cy + r0], fill=(155, 140, 255, 255))
    d.ellipse([cx - r0 * 0.55, cy - r0 * 0.55, cx + r0 * 0.55, cy + r0 * 0.55], fill=(11, 16, 32, 255))
    return Image.alpha_composite(img.convert('RGBA'), over)

def make_icon(path, size=1024):
    img = grad_bg(size, (11, 16, 32), (30, 44, 92))
    img = draw_rings(img, size * 0.5, size * 0.46, 1.0)
    # DNA word under
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_BOLD, int(size * 0.125))
    text = 'DNA'
    tw = d.textlength(text, font=f)
    d.text((size * 0.5 - tw / 2, size * 0.76), text, font=f, fill=(238, 242, 255))
    img.convert('RGB').save(path)

def make_splash(path, size=1024):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    img = draw_rings(img, size * 0.5, size * 0.44, 0.9)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_BOLD, int(size * 0.105))
    text = '내 글 DNA'
    tw = d.textlength(text, font=f)
    d.text((size * 0.5 - tw / 2, size * 0.70), text, font=f, fill=(238, 242, 255, 255))
    img.save(path)

if __name__ == '__main__':
    make_icon('/workspace/work/writing-dna-app/assets/icon.png')
    make_splash('/workspace/work/writing-dna-app/assets/splash-icon.png')
    # android adaptive icons (reuse safe crops)
    ic = Image.open('/workspace/work/writing-dna-app/assets/icon.png').resize((1024, 1024))
    ic.save('/workspace/work/writing-dna-app/assets/android-icon-foreground.png')
    Image.new('RGB', (1024, 1024), (11, 16, 32)).save('/workspace/work/writing-dna-app/assets/android-icon-background.png')
    Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)).save('/workspace/work/writing-dna-app/assets/android-icon-monochrome.png')
    Image.open('/workspace/work/writing-dna-app/assets/icon.png').resize((48, 48)).save('/workspace/work/writing-dna-app/assets/favicon.png')
    print('assets done')
