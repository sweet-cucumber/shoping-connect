import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

rows = []
for k in range(1, 5):
    rows += json.load(open(os.path.join(BASE, 'new7_p%d.json' % k), encoding='utf-8'))
print('rows:', len(rows))

data = json.load(open(P, encoding='utf-8'))
print('before:', len(data))
have_u = {x['u'] for x in data}
have_n = {x['n'] for x in data}

start = max(x['i'] for x in data) + 1
added = 0
for n, s, p, o, img, u, _c, _ts in rows:
    if u in have_u or n in have_n:
        print('dup skip:', n[:40])
        continue
    data.append({
        'i': start + added,
        'n': n.strip(),
        's': s,
        'p': '{:,}'.format(int(p)),
        'o': '' if int(o) == int(p) or int(o) < int(p) else '{:,}'.format(int(o)),
        'd': '2026.12.08',
        'u': u,
        'g': img,
    })
    have_u.add(u); have_n.add(n)
    added += 1

json.dump(data, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added:', added, 'total:', len(data))
print('dup urls:', len(data) - len({x['u'] for x in data}))
print('bad u:', sum(1 for x in data if not x['u'].startswith('https://naver.me/')))
print('bad g:', sum(1 for x in data if 'shop-phinf' not in x['g']))
