import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

p1 = json.load(open(os.path.join(BASE, 'new35_p1.json'), encoding='utf-8'))
p2 = json.load(open(os.path.join(BASE, 'new35_p2.json'), encoding='utf-8'))
p3 = json.load(open(os.path.join(BASE, 'new35_p3.json'), encoding='utf-8'))
p4 = [["아이깨끗해 X 헬로키티 대용량 핸드워시 1.8L 리필 2개+공용기","라이온코리아 브랜드스토어",19700,33900,"https://naver.me/FpwqWJTh","https://shop-phinf.pstatic.net/20261128_159/17958304279769qTrC_JPEG/129963396110415616_415927355.jpg"],
["밀본 염색약 80g 헤어 순한 저자극 패션 염색 헤어 트렌드컬러 셀프 냄새없는 염모제","도레미용",4940,4990,"https://naver.me/Gow0LS2q","https://shop-phinf.pstatic.net/20240628_122/1719505424995KgNqO_JPEG/3334415865553077_1016594747.jpg"],
["밀본 염색약 새치커버 뿌리염색 셀프염모제 저자극 순한 밝은 흰머리커버 올디브보떼","봉식스쇼핑몰",4930,4950,"https://naver.me/5o0M7UFJ","https://shop-phinf.pstatic.net/20260323_252/1774252557557QVIVU_JPEG/77903005378124282_2092421250.jpg"],
["오아 듀얼미스트 무선 미니 사무실 탁상용 차량 휴대용 책상 가습기 USB 텀블러 충전식","오아스토어",29800,29800,"https://naver.me/G8f2pFov","https://shop-phinf.pstatic.net/20210302_203/1614643993850iyXpQ_JPEG/15779889577880537_527070725.jpg"],
["글리너 수동 보풀제거기 세탁소 전문가용, 정품보증서 박스 포함 [글리너코리아]","글리너코리아",36800,45000,"https://naver.me/5T0ruPAH","https://shop-phinf.pstatic.net/20240716_111/1721113200582rrgfL_JPEG/51900480398017797_1293286687.jpg"]]

rows = p4 + p3 + p2 + p1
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
        'd': '2026.12.08',
        'u': u,
        'g': g,
    })
    have_u.add(u); have_n.add(n)
    added += 1

json.dump(data, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added:', added, 'total:', len(data))
print('dup urls:', len(data) - len({x['u'] for x in data}))
print('empty u:', sum(1 for x in data if not x['u']), 'empty g:', sum(1 for x in data if not x['g']))
