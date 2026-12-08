import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

rows = []
for fn in ['raw23_p1.tsv', 'raw23_p2.tsv', 'raw23_p3.tsv', 'raw23_p4.tsv', 'raw23_p5.tsv']:
    with open(os.path.join(BASE, fn), encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line.strip():
                continue
            parts = line.split('|')
            assert len(parts) == 7, (fn, len(parts), line[:60])
            n, s, disc, sale, u, g, ts = parts  # name|store|할인가|정가|url|image|created
            rows.append([n, s, int(sale), int(disc), u, g])

print('candidate rows:', len(rows))
print('unique urls:', len({r[4] for r in rows}))
print('unique names:', len({r[0] for r in rows}))
bad = [(r[0][:40], r[2], r[3]) for r in rows if not (r[3] <= r[2])]
print('p>o rows:', bad)

data = json.load(open(P, encoding='utf-8'))
print('before:', len(data))
have_u = {x['u'] for x in data}
have_n = {x['n'] for x in data}

start = max(x['i'] for x in data) + 1
added = 0
skipped = []
for n, s, sale, disc, u, g in rows:
    p, o = disc, sale
    if u in have_u or n in have_n:
        skipped.append((n[:40], 'url' if u in have_u else 'name'))
        continue
    data.append({
        'i': start + added,
        'n': n,
        's': s,
        'p': '{:,}'.format(int(p)),
        'o': '' if int(o) == int(p) else '{:,}'.format(int(o)),
        'd': '2026.12.09',
        'u': u,
        'g': g,
    })
    have_u.add(u); have_n.add(n)
    added += 1

json.dump(data, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added:', added, 'total:', len(data))
print('skipped:', skipped)
print('dup urls:', len(data) - len({x['u'] for x in data}))
print('dup names:', len(data) - len({x['n'] for x in data}))
print('bad u:', sum(1 for x in data if not str(x['u']).startswith('https://naver.me/')))
print('empty g:', sum(1 for x in data if not x['g']))
print('p>o in all:', sum(1 for x in data if x['o'] and int(x['o'].replace(',','')) < int(x['p'].replace(',',''))))
