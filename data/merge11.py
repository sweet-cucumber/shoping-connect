import json, os
from collections import OrderedDict

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

rows = []
for fn in ['raw11_p1.tsv', 'raw11_p2.tsv', 'raw11_p3.tsv', 'raw11_p4.tsv', 'raw11_p5.tsv']:
    for line in open(os.path.join(BASE, fn), encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip():
            continue
        f = line.split('\t')
        assert len(f) == 9, (fn, len(f), line[:60])
        rows.append((fn, f))
print('rows:', len(rows))

data = json.load(open(P, encoding='utf-8'))
print('before:', len(data))
have_u = {x['u'] for x in data}
have_n = {x['n'] for x in data}

start = max(x['i'] for x in data) + 1
added = []
for fn, f in rows:
    n, s, sale, disc, comm, img, u, d, on = f
    if on != 'ON':
        print('OFF skip:', n[:40]); continue
    sale_i, disc_i = int(sale), int(disc)
    p = disc_i
    o = sale_i
    if u in have_u or n in have_n:
        print('dup skip:', n[:40])
        continue
    if not u.startswith('https://naver.me/'):
        print('BAD URL', u); continue
    if 'shop-phinf' not in img:
        print('BAD IMG', img); continue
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
print('bad u:', sum(1 for x in data if not x['u'].startswith('https://naver.me/')))
print('bad g:', sum(1 for x in data if 'shop-phinf' not in x['g']))
print('bad p:', sum(1 for x in data if not x['p'].replace(',', '').isdigit()))
print('bad d:', [x['d'] for x in data if len(x['d'].split('.')) != 3])
for n, c, p in added:
    print(' +', n[:46], '|', c, '%', p)
