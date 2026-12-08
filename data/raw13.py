import json, os
from collections import OrderedDict

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, 'products.json')

# n, s, 판매가, 할인가, 수수료%, 이미지, naver.me, 링크발급일, 상태
ROWS = [
 ("큐데스크 메탈 모니터 받침대 철제 키보드 수납 정리 선반 높이8cm", "큐데스크", 34900, 21900, 5, "https://shop-phinf.pstatic.net/20200815_293/1597460388778YluYz_JPEG/34820223098264663_545847361.jpg", "https://naver.me/x4lgy6vM", "2026-12-09", "ON"),
 ("레토 서랍형 듀얼 모니터 받침대 스탠드 2단 LMS-DT08", "레토", 21900, 19900, 8, "https://shop-phinf.pstatic.net/20261119_102/17950563997628USUS_JPEG/1092863863799494_606714743.jpg", "https://naver.me/FWTzNGcA", "2026-12-09", "ON"),
 ("오아 아이브릭 미니 블루투스 스피커 무선 휴대용 캠핑 야외 감성 탁상용", "오아스토어", 24800, 24800, 8, "https://shop-phinf.pstatic.net/20200212_105/1581468305123f3GEm_JPEG/18829847740045267_2014649055.jpg", "https://naver.me/FgEQcIeT", "2026-12-09", "ON"),
 ("앤커 사운드코어 셀렉트4 Go 블루투스스피커 A31X1", "앤커 공식스토어", 29900, 25900, 5, "https://shop-phinf.pstatic.net/20260807_70/17860689866370ylK7_JPEG/9917640584080210_986807563.jpg", "https://naver.me/5K6Kp3mp", "2026-12-09", "ON"),
 ("브리츠 휴대용 캠핑용 자전거 TWS 블루투스 스피커 BZ-TK1 블랙", "브리츠 Britz", 49900, 29890, 5, "https://shop-phinf.pstatic.net/20250327_214/1743055047275yBkMk_JPEG/77409460080388295_1949357466.jpg", "https://naver.me/GRD6k4rn", "2026-12-09", "ON"),
 ("미니 다육식물 화분 3set 미니선인장 십이지곤 용신목 백도선 작은선인장", "펫플랜트", 14500, 12000, 5, "https://shop-phinf.pstatic.net/20210810_17/1628581182354wPV6p_JPEG/29717009963743488_892343264.jpg", "https://naver.me/539qHK6L", "2026-12-09", "ON"),
 ("방울손잡이 다육화분 3종세트 용신목 백도선 황금사 미니다육식물", "펫플랜트", 59000, 39000, 5, "https://shop-phinf.pstatic.net/20221004_212/1664864628865bWNb8_JPEG/66000474579952880_477229501.jpg", "https://naver.me/5ulEZYZR", "2026-12-09", "ON"),
 ("식물행성 원숭이꼬리선인장 투명화분 - 행잉플랜트 공중 걸이식물", "식물행성", 28900, 28900, 5, "https://shop-phinf.pstatic.net/20260212_264/177086260696631XpP_JPEG/80902100121880501_711381398.jpg", "https://naver.me/xnO7u0BT", "2026-12-09", "ON"),
 ("꽃기린 다육이 종류 화분 선인장 키우기", "피플랜트", 5200, 4900, 5, "https://shop-phinf.pstatic.net/20240202_160/17068658708920ojKz_JPEG/108001766611069848_1740086073.jpg", "https://naver.me/GIIgXJ3P", "2026-12-09", "ON"),
 ("멜킨 어썸 미니 휴대용 마사지건 무선 전동 초경량 저소음 안마기 어깨 승모근 전신 경추", "멜킨스포츠", 48500, 39600, 5, "https://shop-phinf.pstatic.net/20260904_129/1788484099116Qe5Ps_PNG/105738973323035554_1590280064.png", "https://naver.me/Gi03vGJx", "2026-12-09", "ON"),
 ("트라택 마사지건 액티브건 팟 휴대용 초소형 근육 무선마사지", "트라택 공식스토어", 120000, 99000, 38, "https://shop-phinf.pstatic.net/20260507_9/1778135902313OhIDU_JPEG/8136355421055634_342031529.jpg", "https://naver.me/xUZV6WCV", "2026-12-09", "ON"),
 ("테라바디 테라건 미니 3세대 진동 마사지건", "테라바디", 289000, 289000, 5, "https://shop-phinf.pstatic.net/20260401_174/1775041883562BHGmi_JPEG/109174806543260254_1680471309.jpg", "https://naver.me/F4W7mAZW", "2026-12-09", "ON"),
 ("신윤복 변색 술잔 유리잔 2p 세트 맥주잔 하이볼 변온 소맥 집들이선물 인생술잔", "인생술잔", 30000, 29900, 12, "https://shop-phinf.pstatic.net/20260225_59/1771999835639rsEmd_JPEG/40659270510719358_1653170.jpg", "https://naver.me/xbKeyUzW", "2026-12-09", "ON"),
 ("휴휴주막 양주 잔 위스키 글라스 칵테일 하이볼 잔 크리스마스 선물세트 한정판", "탱이하우스", 40000, 32900, 5, "https://shop-phinf.pstatic.net/20251205_260/1764896149688iBA0m_PNG/99029014788423294_567617674.png", "https://naver.me/5LQCXMEA", "2026-12-09", "ON"),
 ("다이아 언더락잔 크리스탈 하이볼잔 온더락잔 2잔 선물세트", "웬즈데이오프", 55000, 19900, 23, "https://shop-phinf.pstatic.net/20251106_231/1762408017801y0EVz_JPEG/12174204934701220_2043479522.jpg", "https://naver.me/GVVRx9lb", "2026-12-09", "ON"),
 ("멜킨 무게조절 덤벨 프레스 24kg 세트 15단계 조립식 아령", "멜킨스포츠", 140000, 89000, 5, "https://shop-phinf.pstatic.net/20260721_255/1784615772086DW1Si_JPEG/69800737883089439_565121148.jpg", "https://naver.me/xk9Yb81r", "2026-12-09", "ON"),
 ("스포틀러 무게조절 덤벨 바벨 세트 조립식 아령 20kg, 1개", "스포틀러", 58000, 31900, 5, "https://shop-phinf.pstatic.net/20250721_117/1753079201191NyC5J_JPEG/87211980332145007_1188104961.jpg", "https://naver.me/5NeEc8Lz", "2026-12-09", "ON"),
 ("아리프 선인장 미용 아령 여자 홈트 덤벨 2kg, 2개, 코튼 라일락", "아리프 스포츠", 21100, 15000, 10, "https://shop-phinf.pstatic.net/20220127_130/1643248613216nYKeV_JPEG/105584_12.jpg", "https://naver.me/5Olriwm6", "2026-12-09", "ON"),
 ("데스커 모니터받침대(수납형) 1000mm, 화이트", "데스커", 62000, 54000, 5, "https://shop-phinf.pstatic.net/20250829_244/1756431709756OTHF5_JPEG/102247_1.jpg", "https://naver.me/5ECoVYJh", "2026-12-09", "ON"),
 ("900D 대용량 헬스 캠핑 백팩 운동 대형 밀리터리 군인 군용 군대 전술 공군 로카 가방", "티오코리아", 25900, 17900, 5, "https://shop-phinf.pstatic.net/20230614_160/1686723803957K4Vfy_JPEG/2504776873870934_2039769314.jpg", "https://naver.me/5K6KpFNt", "2026-12-09", "ON"),
 ("초경량 남자여행용백팩 노트북 운동 학생백팩 대용량 캐리어 대학생가방출장 해외여행배낭 책가방", "TAEGANA", 52900, 37900, 5, "https://shop-phinf.pstatic.net/20240415_168/1713157325520s3MP9_JPEG/114293224221926261_1627615066.jpg", "https://naver.me/GLheNFgG", "2026-12-09", "ON"),
 ("[브랜든] 세이프 백팩 도난방지 가방", "Branden", 127000, 89000, 5, "https://shop-phinf.pstatic.net/20251129_16/1764426422826HuSMC_JPEG/82430089624401779_1991942126.jpg", "https://naver.me/xWI4kqfC", "2026-12-09", "ON"),
 ("도블레 시그니처 캠핑 가위", "도블레", 25000, 12900, 5, "https://shop-phinf.pstatic.net/20250714_11/17524805836054pmkT_JPEG/86613431404603569_640881971.jpg", "https://naver.me/GzdoRc4H", "2026-12-09", "ON"),
 ("이지클린 주방가위 분리형 올스텐 가위", "miso lab 공식몰", 19800, 16900, 18, "https://shop-phinf.pstatic.net/20240304_173/170952123165385q66_JPEG/110657065474233306_453540942.jpg", "https://naver.me/x6JHKSmk", "2026-12-09", "ON"),
 ("리본제이 무디타 올스텐 일체형 다용도 주방가위 21cm 1개+1개 / 고기 캠핑가위", "리본제이", 40900, 19900, 5, "https://shop-phinf.pstatic.net/20231026_187/16982808216946Nf3f_JPEG/13872479503496110_1489204538.jpg", "https://naver.me/F7FB6KWD", "2026-12-09", "ON"),
 ("뭉클 블랑쉬 니치 향수 비누향 30ml", "뭉클", 19200, 11900, 18, "https://shop-phinf.pstatic.net/20250728_199/175370268404462lRl_JPEG/19888511485808097_808677033.jpg", "https://naver.me/54KAR8m9", "2026-12-09", "ON"),
 ("플레르드뽀 도플 퍼퓸 듀프 니치향수 머스크향 명품향수 춘몽", "춘몽", 20000, 15000, 28, "https://shop-phinf.pstatic.net/20261130_119/1796030461569h5Yq0_JPEG/130163429702934208_1380628227.jpg", "https://naver.me/5T0r5d3b", "2026-12-09", "ON"),
 ("오브제 퍼퓸 네이키드 머스크, 50ml, 1개", "OBgE 오브제", 55000, 40300, 5, "https://shop-phinf.pstatic.net/20260902_178/1788335221677FvFNB_PNG/122468138339523150_1427081856.png", "https://naver.me/GEd0zlqt", "2026-12-09", "ON"),
 ("오아 슈퍼건 안마기 RPM 초경량 마사지건 미니 휴대용 핸디 핸드 마사지건 진동 마사지기", "오아스토어", 39800, 39800, 8, "https://shop-phinf.pstatic.net/20211124_191/16377306383785zWJC_JPEG/38866483917392957_936058039.jpg", "https://naver.me/FwGofPz9", "2026-12-09", "ON"),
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
print('bad u:', sum(1 for x in data if not x['u'].startswith('https://naver.me/')))
print('bad g:', sum(1 for x in data if 'shop-phinf' not in x['g']))
print('bad p:', sum(1 for x in data if not x['p'].replace(',', '').isdigit()))
print('bad d:', [x['d'] for x in data if len(x['d'].split('.')) != 3])
for n, c, p in added:
    print(' +', n[:50], '|', c, '%', p)
