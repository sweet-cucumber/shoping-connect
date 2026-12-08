import json, os
from collections import OrderedDict

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

ROWS = [
 ("무타공마켓 슬림베젤 라운드 전신거울 400 스탠드 벽걸이 대형 인테리어 현관 거울", "무타공마켓", 34000, 32900, 12, "https://shop-phinf.pstatic.net/20230416_225/1681632154282AtBRf_JPEG/29568880090091900_1452222987.jpg", "https://naver.me/G6ReLMzO", "2026-12-09", "ON"),
 ("[저스틴퍼니처]레나 수납형 전신거울 화장대", "justin store", 209000, 139000, 5, "https://shop-phinf.pstatic.net/20210723_218/1627025149314wEEQO_JPEG/34489859445588655_1436028407.jpg", "https://naver.me/5OlriIIU", "2026-12-09", "ON"),
 ("스칸디무드 스텔라 아치형 전신거울 골드, 700x1800mm", "스칸디무드", 150000, 99900, 5, "https://shop-phinf.pstatic.net/20210825_124/1629880751640FW0Hi_JPEG/31016597347688146_1587176626.jpg", "https://naver.me/F3EqdijE", "2026-12-09", "ON"),
 ("노르웨이숲 대형 와이드 인테리어 전신거울 스탠드 벽걸이 원목, 700x1700mm", "노르웨이숲", 130000, 39000, 5, "https://shop-phinf.pstatic.net/20260916_221/1789541792511RbQ2b_PNG/99690242306763352_1073648176.png", "https://naver.me/FHOfKGJT", "2026-12-09", "ON"),
]

data = json.load(open(P, encoding='utf-8'))
print('before:', len(data))
have_u = {x['u'] for x in data}
have_n = {x['n'] for x in data}
start = max(x['i'] for x in data) + 1
added = []
for (n, s, sale, disc, comm, img, u, d, on) in ROWS:
    if on != 'ON':
        print('OFF skip:', n[:40]); continue
    if u in have_u or n in have_n:
        print('dup skip:', n[:40]); continue
    if not u.startswith('https://naver.me/'):
        print('BAD URL', u); continue
    if 'shop-phinf' not in img:
        print('BAD IMG', img); continue
    p = disc
    o = sale
    data.append(OrderedDict([
        ('i', start + len(added)),
        ('n', n.strip()),
        ('s', s),
        ('p', '{:,}'.format(p)),
        ('o', '' if o <= p else '{:,}'.format(o)),
        ('d', d.replace('-', '.')),
        ('u', u),
        ('g', img),
    ]))
    have_u.add(u); have_n.add(n)
    added.append((n, comm, p))

json.dump(data, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added:', len(added), 'total:', len(data))
print('dup urls:', len(data) - len({x['u'] for x in data}))
print('dup names:', len(data) - len({x['n'] for x in data}))
for n, c, p in added:
    print(' +', n[:50], '|', c, '%', p)
