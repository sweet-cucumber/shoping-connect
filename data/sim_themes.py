import json, re, collections

S = '/workspace/work/selectnote/'
src = open(S+'build_lol.py', encoding='utf-8').read()
def block(name):
    i = src.index(name + ' = ')
    j = src.index('\n}', i)
    return src[i:j+2]

ns = {}
exec(block('THEME_KEYWORDS'), ns)
CUR_TK = ns['THEME_KEYWORDS']
i = src.index('CONCEPT_RULES = [')
j = src.index('\n]', i)+2
exec(src[i:j], ns)
CUR_CR = ns['CONCEPT_RULES']

NEW_TK = {
 "workout": ["덤벨","아령","요가","폼롤러","푸쉬업","케틀벨","튜빙","루프밴드","홈트","헬스","프로틴","악력기","스트레칭","짐볼"],
 "music": ["스피커","이어폰","헤드셋","사운드바","오디오","턴테이블","앰프"],
 "desk": ["모니터받침","모니터 받침","데스크매트","키보드","마우스","독서대","모니터암","책상","데스크"],
 "tools": ["가위","드라이버","공구","보풀제거","니퍼","펜치","줄자","커터칼"],
 "fragrance": ["향수","퍼퓸","바디미스트","섬유향수","룸스프레이","디퓨저"],
 "bag": ["백팩","에코백","파우치","캐리어","크로스백","토트백","보부상","가방","배낭","힙색"],
 "dessert": ["젤리","구미","마시멜로","마카롱","초콜릿","쿠키"],
 "light": ["무드등","오로라","조명","선셋","프로젝터","무드라이트"],
 "stress": ["마사지건","안마기","마사지기","악력기","펀치","스트레스","마사지"],
}
NEW_CR_PRE = [
 ("drinkware", ["술잔","소주잔","맥주잔","하이볼","와인잔","위스키","오프너","디캔터","칵테일","와인 한 잔","술에 미친"]),
]
NEW_CR_ADD = [
 ("music", ["음악","연주","선율","노래","리듬","멜로디","현의"]),
 ("desk", ["책상","데스크","모니터"]),
 ("tools", ["가위","공구","정밀","오차","만드는","수선"]),
 ("fragrance", ["잔향","향수","퍼퓸","향기로운"]),
 ("bag", ["배낭","백팩","가방","파우치","보부상","캐리어","에코백"]),
 ("dessert", ["젤리","디저트","구미","마시멜로","달콤한"]),
 ("light", ["화사","몽환","무드등","오로라","조명","밤하늘"]),
 ("bulk", ["4에만"]),
]

TK = dict(CUR_TK); TK.update(NEW_TK)
CR = NEW_CR_PRE + [r for r in CUR_CR] + NEW_CR_ADD
# 워크아웃 규칙에서 오탐 키워드 제거
CR = [(t, ([k for k in kws if k not in ('체력','우유')] if t == 'workout' else kws)) for t, kws in CR]

products = json.load(open(S+'data/products.json', encoding='utf-8'))

def buckets(TK):
    b = {t: [] for t in TK}
    for pi, p in enumerate(products):
        for t, kws in TK.items():
            if any(k in p['n'] for k in kws):
                b[t].append(pi)
    return b

Bcur, Bnew = buckets(CUR_TK), buckets(TK)

def order(title, CR):
    out = []
    for t, kws in CR:
        hay = title if t != 'plant' else title
        if any(k in hay for k in kws) and t not in out:
            out.append(t)
    return out

champs = json.load(open(S+'data/champions_ko.json', encoding='utf-8'))['data'].values()
custom = json.load(open(S+'data/custom_champs.json', encoding='utf-8'))
CUSTOM_SHOPS = {}
i2 = src.index('CUSTOM_SHOPS = {')
j2 = src.index('\n}', i2)+2
exec(src[i2:j2], ns)
CUSTOM_SHOPS = ns['CUSTOM_SHOPS']
i3 = src.index('SHOP_PATTERNS = {')
j3 = src.index('\n}', i3)+2
exec(src[i3:j3], ns)
SP = ns['SHOP_PATTERNS']

def title_for(idx, c):
    name = c['name']; primary = c.get('tags', ['Fighter'])[0]
    if name in custom:
        return custom[name]
    if name in CUSTOM_SHOPS:
        return CUSTOM_SHOPS[name][0]
    pats = SP.get(primary, SP['Fighter'])
    return pats[idx % len(pats)][0].format(name=name)

rows = []
for idx, c in enumerate(sorted(champs, key=lambda x: x['name'])):
    name = c['name']; title = title_for(idx, c)
    oc, on = order(title, CUR_CR), order(title, CR)
    def first(od, B):
        for t in od:
            if B.get(t): return t
        return None
    rows.append((name, title, first(oc, Bcur), first(on, Bnew), on))

filled_before = sum(1 for r in rows if r[2])
filled_after = sum(1 for r in rows if r[3])
print('bucket sizes NEW:', {t: len(Bnew[t]) for t in sorted(Bnew)})
print('filled before', filled_before, 'after', filled_after, 'of', len(rows))
print('\n--- EMPTY now, THEMED after (new fills) ---')
for n, t, a, b, on in rows:
    if a is None and b:
        print(f'{n:12s} -> {b:10s} | {t} | {on}')
print('\n--- CHANGED theme among already-filled ---')
for n, t, a, b, on in rows:
    if a and b and a != b:
        print(f'{n:12s} {a} -> {b} | {t}')
print('\n--- still empty ---')
print(', '.join(n for n,t,a,b,on in rows if b is None))
