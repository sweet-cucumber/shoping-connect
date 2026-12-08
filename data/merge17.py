import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

rows = []
with open(os.path.join(BASE, 'raw17.tsv'), encoding='utf-8') as f:
    for line in f:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        n, s, p, o, u, g = line.split('\t')
        rows.append([n, s, int(p), int(o), u, g])

print('new rows:', len(rows))

data = json.load(open(P, encoding='utf-8'))
print('before:', len(data))
have_u = {x['u'] for x in data}
have_n = {x['n'] for x in data}

start = max(x['i'] for x in data) + 1
added = 0
for n, s, p, o, u, g in rows:
    if u in have_u or n in have_n:
        print('dup skip:', n[:40])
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
print('dup urls:', len(data) - len({x['u'] for x in data}))
print('bad u:', sum(1 for x in data if not str(x['u']).startswith('https://naver.me/')))
print('empty g:', sum(1 for x in data if not x['g']))
