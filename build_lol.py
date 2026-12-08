import json

with open("work/selectnote/data/champions_ko.json", "r", encoding="utf-8") as f:
    champ_raw = json.load(f)

with open("work/selectnote/data/products.json", "r", encoding="utf-8") as f:
    products = json.load(f)

try:
    with open("work/selectnote/data/custom_champs.json", "r", encoding="utf-8") as f:
        USER_CUSTOM = json.load(f)
except FileNotFoundError:
    USER_CUSTOM = {}

ver = champ_raw["version"]
champs = list(champ_raw["data"].values())

ROLE_KO = {
    "Fighter": "전사",
    "Mage": "마법사",
    "Assassin": "암살자",
    "Marksman": "원거리",
    "Support": "서포터",
    "Tank": "탱커",
}

# ---- 상품 테마 분류 (키워드 기반, 한 상품이 여러 테마에 속할 수 있음) ----
THEME_KEYWORDS = {
    "sleep": ["이불","베개","매트리스","수면","토퍼","커버","바디필로우","암막","수면등","베개커버","꿀잠"],
    "warm": ["탄소매트","전기매트","전기장판","온풍기","히터","난로","온열","핫팩","기모","패딩","방한","따뜻","보온","온수","가열"],
    "cool": ["선풍기","서큘레이터","쿨","아이스","냉감","제습","얼음","시원"],
    "clean": ["청소기","세제","세탁","탈취","보풀","침구청소","로봇청소","키친타올","물티슈","주방세제","수건","음식물","신발살균"],
    "kitchen": ["프라이팬","냄비","에어프라이어","도마","칼","커피","텀블러","전기포트","계란찜기","자취","요리","김치냉장고"],
    "anju": ["족발","과메기","육회","곱창","닭꼬치","부대찌개","닭볶음탕","삼겹살","마라탕","홍게","순대국밥","갈비탕"],
    "food": ["감귤","귤","사과","한우","연어","장어","게장","새우","낙지","고구마","곰탕","라면","두유","초콜릿","쿠키","유산균","영양제","계란","구운란","우유","프로틴","단백질"],
    "beauty": ["크림","로션","세럼","앰플","토너","에센스","마스크팩","선크림","쿠션","립","컨실러","클렌징","폼","수분","미스트","트리트먼트","샴푸","바디워시","핸드워시","염색"],
    "digital": ["모니터","키보드","마우스","에어팟","보조배터리","파워뱅크","충전","거치대","노트북","카플레이","그립톡","무선","USB","블루투스","IoT"],
    "outdoor": ["캠핑","등산","침낭","타프","아이젠","철봉","폼롤러","보호대","러닝","요가","토삭스","라켓","낚시","에기","지그"],
    "pet": ["고양이","강아지","사료","모래","트릿","배변","펫","화식"],
    "plant": ["화분","반려식물","다육","꽃다발","조화","분갈이","몬스테라","선인장"],
    "drinkware": ["술잔","소주잔","맥주잔","하이볼","와인잔","위스키","오프너","아이스볼 메이커","디캔터"],
    "workout": ["덤벨","아령","요가","폼롤러","푸쉬업","케틀벨","튜빙","루프밴드","홈트","헬스","프로틴","악력기","스트레칭","짐볼"],
    "music": ["스피커","이어폰","헤드셋","사운드바","오디오","턴테이블","앰프"],
    "desk": ["모니터받침","모니터 받침","데스크매트","키보드","마우스","독서대","모니터암","책상","데스크"],
    "tools": ["가위","드라이버","공구","보풀제거","니퍼","펜치","줄자","커터칼"],
    "fragrance": ["향수","퍼퓸","바디미스트","섬유향수","룸스프레이","디퓨저"],
    "bag": ["백팩","에코백","파우치","캐리어","크로스백","토트백","보부상","가방","배낭","힙색"],
    "dessert": ["구미","마시멜로","마카롱","초콜릿","쿠키","젤리빈"],
    "light": ["무드등","오로라","조명","선셋","프로젝터","무드라이트"],
    "stress": ["마사지건","안마기","악력기","펀치","마사지건"],
    "fourpack": ["4개입","4개+","4P세트","4종세트"],
    "mirror": ["전신거울","거울","미러","손거울"],
    "gift": ["선물","인형","치이카와","우사기","크리스마스트리","무드등","디퓨저","향수","액막이","초콜릿","쿠키","립밤","핸드크림","파우치"],
    "living": ["인테리어","무드등","크리스마스트리","수납","선반","책상","모션데스크","의자","러그","인형","슬리퍼","디퓨저","독서대","스탠드","텀블러","가습기"],
    "bulk": ["대용량","리필","1+1","2+1","2개","3개","4개","5개","6개","10개","12개","20개","25개","30개","묶음","패밀리","박스"],
    "mood": ["무드등","오로라","우주","은하수","디퓨저","향수","캔들","우드향","시크","프로젝터","스피커","인테리어"],
    "sturdy": ["스텐","올스텐","티타늄","스틸","고급","프리미엄","프로","PRO","MAX","대형","무선","자동"],
    "wallet": ["지갑","반지갑","장지갑","현금지갑","카드지갑","월렛","지폐"],
    "doll": ["인형","봉제","애착인형","곰돌이","토끼 애착"],
    "cave": ["랜턴","무드등","러그","수납","정리함","침낭","텐트","해먹","빈백","발매트","캠핑의자"],
    "grip": ["악력기","그립","장갑","보호대","손목","폼롤러","마사지볼","도마"],
    "medic": ["비타민","오메가","홍삼","유산균","찜질","보호대","마사지","안마","영양제","단백질"],
    "solo": ["1인용","1인분","혼밥","1인 가구"],
    "stock": ["대용량","한박스","박스","물티슈","세제","화장지","휴지","라면","쌀","생수","롤","고양이 모래"],
    
    
}

CONCEPT_RULES = [
    ("solo", ["혼자 쓰는"]),
    ("stock", ["먹을수록"]),
    ("cave", ["동굴"]),
    ("grip", ["손에 착"]),
    ("mirror", ["관종","시선","플렉스","럭셔리","화려한"]),
    ("drinkware", ["술잔","소주잔","맥주잔","하이볼","와인잔","위스키","오프너","디캔터","칵테일","와인 한 잔","술에 미친"]),
    ("anju", ["술","안주","야식","고기","치킨","맥주","불닭","불막창","숯불","매운","화끈","폭파","터지","오싹","스릴","미식","산해진미","자극적인"]),
    ("sleep", ["잠","꿀잠","꿈","이불","눕","누워","수면","침대","포근","밤새","베개"]),
    ("warm", ["따뜻","추위","겨울","한파","난방","불꽃","온기","용광로","지옥","극과 극"]),
    ("cool", ["시원","얼음","냉","서늘","겨울바람","사계절","계절마다"]),
    ("plant", ["반려식물","식물","화분","숲","나무","자연","꽃"]),
    ("pet", ["고양이","냥","강아지","멍","반려견","반려묘","펫","동물","야옹"]),
    ("outdoor", ["캠핑","낚시","등산","야외","여행","탐험","모험","보부상","떠나","버섯","하늘","스피드","이속","질주","돌격","돌진","노빠꾸","마이웨이"]),
    ("stress", ["주먹","스트레스","타격","패는","지르는","부수"]),
    ("workout", ["운동","헬스","근육","윗몸","벌크업","단백질","프로틴","웰니스","갓생","균형"]),
    ("music", ["음악","연주","선율","노래","리듬","멜로디","현의"]),
    ("desk", ["책상","데스크","모니터","계획"]),
    ("tools", ["가위","공구","정밀","정교","오차","만드는","수선","고쳐","족집게","칼춤","썰어내"]),
    ("fragrance", ["잔향","향수","퍼퓸","향기로운","기분 따라"]),
    ("bag", ["배낭","백팩","가방","파우치","보부상","캐리어","에코백","엮어"]),
    ("dessert", ["젤리","디저트","구미","마시멜로","달콤한"]),
    ("light", ["화사","몽환","무드등","오로라","조명","밤하늘","보석","빛나는","어둠 속"]),
    ("fourpack", ["4에만"]),
    ("digital", ["기계","장비","테크","마법공학","전파","스펙","버튼","초장거리","찌릿","천둥","번개","2in1","무기 5개","자동","업그레이드","낭만","조준","신중","3타","빠르고 정확","비교","쏘는","사방팔방"]),
    ("clean", ["청소","집안일","정리","깔끔","쓸","묵묵","집사","정돈","미니멀","조용","그림자","간편","생략","위시리스트","빨려","쏙 집","뻗어"]),
    ("kitchen", ["요리","주방","밥","음식","배달","커피","식사","한 방","알뜰","손에 착","칼"]),
    ("beauty", ["뷰티","피부","화장","예쁜","향기","거울","관리","촉촉","수분","물 만난","변신","스타일리시","황금빛","챙겨주는","여왕님","발굴"]),
    ("gift", ["선물","집들이","깜짝","파티","축하","장난","놀라","인형","귀엽","소품","알록달록","랜덤","단짝","순애보","한 사람만","같이 쓰는"]),
    ("mood", ["어둠","밤","무드","시크","우주","별","빛","동굴","아지트","무대","방 안","방구석","혼자","외롭","분위기","투트랙"]),
    ("medic", ["사고 싶은 대로"]),
    ("bulk", ["대용량","묶음","가성비","갓성비","특가","1+1","분신","쌍으로","자비 없이","탐욕","많이","쌓이","사고 싶은 대로","내 뜻대로","폭탄 배송","혜택","불어나는"]),
    ("sturdy", ["단단","철갑","묵직","바위","방패","망치","장인","고급","끝판왕","살아남","버텨","버티","존버","견뎌","카리스마"]),
    ("food", ["간식","달달","달콤","과일","먹거리","먹방","배고","디저트","중독","도파민","톡톡","대식가","먹어도","우유","빠꾸","멈출 수 없는"]),
    ("wallet", ["지갑","월렛","영혼까지 수거"]),
    ("doll", ["인형","통통 튀는","애착","곰돌이","귀엽"]),
]
ROLE_THEMES = {
    "Fighter": ["kitchen", "food", "warm"],
    "Mage": ["digital", "living", "beauty"],
    "Assassin": ["digital", "clean", "food"],
    "Marksman": ["digital", "living", "kitchen"],
    "Support": ["beauty", "health", "sleep"],
    "Tank": ["kitchen", "warm", "clean"],
}

CUSTOM_SHOPS = {
    "브랜드": ("브랜드처럼 한겨울 나는 상점", "warm", "불꽃처럼 뜨겁고 포근하게 겨울 버티는 온열·난방 모음"),
    "브라이어": ("브라이어처럼 빠꾸 없이 사는 상점", "food", "고민은 사치, 보자마자 바로 결제 버튼 누르는 도파민 픽"),
    "티모": ("티모처럼 방 안에 숨겨두는 상점", "clean", "버섯 대신 자취방 구석구석 깔아두면 기분 좋아지는 꿀템"),
    "문도 박사": ("문도처럼 아무 데나 들이박고 바르는 상점", "beauty", "라인전 맞고 튼 피부·체력 한 방에 복구하는 관리템"),
    "야스오": ("야스오처럼 과학적으로 지르는 상점", "tech", "0킬 10데스 해도 장비빨과 방 환경은 챌린저급으로"),
    "진": ("진처럼 4번 고민하고 사는 상점", "living", "완벽주의자 감성 채워 주는 깔끔한 리빙·수면 큐레이션"),
    "탐 켄치": ("탐 켄치처럼 배 터지게 먹는 상점", "kitchen", "집밥·야식 퀄리티 2배로 올려 주는 주방·간식 창고"),
    "하이머딩거": ("하이머딩거처럼 효율로 도배한 상점", "tech", "포탑 대신 집 안 자동화해 주는 가성비 테크·가전"),
    "소라카": ("소라카처럼 체력·멘탈 회복하는 상점", "beauty", "바나나 대신 내 컨디션 풀피 채워 주는 힐링·수면템"),
    "오른": ("오른처럼 평생 쓸 걸로 깎아 파는 상점", "kitchen", "한 번 사면 10년 쓰는 묵직한 내구성 위주 엄선템"),
    "애니비아": ("애니비아처럼 냉기 싹 잡는 상점", "warm", "칼바람 부는 원룸 외풍 차단하고 습도 지키는 겨울템"),
    "징크스": ("징크스처럼 신나게 쟁여두는 상점", "tech", "심심할 틈 없이 방 안 분위기 뒤집어 놓는 취향 저격템"),
    "가렌": ("가렌처럼 우직하게 하나만 패는 상점", "clean", "복잡한 거 없이 기본에 제일 충실한 생활 필수품"),
    "아리": ("아리처럼 홀린 듯 장바구니 담는 상점", "beauty", "보는 순간 예뻐서 바로 담게 되는 뷰티·리빙 셀렉션"),
    "블리츠크랭크": ("블리츠처럼 필요한 것만 땡겨오는 상점", "clean", "청소·정리 귀찮은 자취생 손 대신 해 주는 효자템"),
    "유미": ("유미처럼 이불 밖 안 나가는 상점", "living", "침대에 딱 붙어서 하루 종일 뒹굴기 좋은 집콕 세트"),
    "럭스": ("럭스처럼 방 안이 환해지는 상점", "living", "칙칙한 자취방 분위기 화사하게 살려 주는 감성템"),
    "리 신": ("리 신처럼 감각으로 고르는 상점", "beauty", "굳이 설명 길게 안 봐도 딱 보면 각 나오는 베스트 픽"),
}

SHOP_PATTERNS = {
    "Fighter": [
        ("{name}처럼 뚝심 있게 쟁여두는 상점", "kitchen", "맞다이 이기고 집 와서 바로 쓰는 실전 자취템"),
        ("{name}처럼 후회 없이 결제하는 상점", "clean", "고민할 시간에 하나 사서 편해지는 가성비 픽"),
        ("{name}처럼 묵직하게 오래 쓰는 상점", "warm", "내구성 하나로 끝까지 버티는 든든한 생활템"),
    ],
    "Mage": [
        ("{name}처럼 방 안 분위기 바꾸는 상점", "warm", "마법처럼 원룸 온도·공기 싹 갈아엎는 큐레이션"),
        ("{name}처럼 센스 있게 채워두는 상점", "living", "디테일 하나 차이로 삶의 질 올라가는 마법템"),
        ("{name}처럼 차분하게 챙겨두는 상점", "beauty", "마나 회복하듯 집에서 쉬기 좋은 힐링 셀렉션"),
    ],
    "Assassin": [
        ("{name}처럼 필요한 것만 쏙 집어가는 상점", "tech", "군더더기 없이 딱 효율만 챙기는 스마트 아이템"),
        ("{name}처럼 빠르게 생활 퀄리티 올리는 상점", "clean", "은신하듯 조용하게 집안일 끝내는 치트키 모음"),
        ("{name}처럼 눈치 안 보고 지르는 상점", "food", "꽂히면 바로 장바구니 직행하는 취향 저격 상점"),
    ],
    "Marksman": [
        ("{name}처럼 칼같이 가성비 따지는 상점", "tech", "CS 챙기듯 가격·스펙 꼼꼼히 따져 고른 실속템"),
        ("{name}처럼 정확하게 골라 담는 상점", "living", "후반 캐리하려면 집 컨디션부터 챙겨야 하는 법"),
        ("{name}처럼 야무지게 쟁여두는 상점", "kitchen", "원거리에서도 한눈에 들어오는 베스트셀러 모음"),
    ],
    "Support": [
        ("{name}처럼 나부터 챙기고 케어하는 상점", "beauty", "팀원 대신 내 피부·수면·컨디션 서포팅하는 픽"),
        ("{name}처럼 따뜻하게 감싸주는 상점", "warm", "집에 돌아왔을 때 제일 먼저 위로되는 포근한 템"),
        ("{name}처럼 든든하게 채워두는 상점", "living", "와드 박듯 방 안 곳곳에 두면 안심되는 생활템"),
    ],
    "Tank": [
        ("{name}처럼 든든하게 버텨주는 상점", "kitchen", "한 번 들여놓으면 집안이 편해지는 묵직한 구성"),
        ("{name}처럼 빈틈없이 막아주는 상점", "warm", "추위·건조함·먼지 앞라인에서 다 막아주는 방어템"),
        ("{name}처럼 넉넉하게 쟁여두는 상점", "food", "체력 바 꽉 채워 주는 먹거리·생활 대용량 픽"),
    ],
}

# Champion theme colors
SPECIAL_COLORS = {
    "브랜드": "#FF5722", "애니": "#FF4500", "럼블": "#F97316", "오른": "#EA580C", "브라이어": "#E11D48",
    "다리우스": "#DC2626", "스웨인": "#B91C1C", "아트록스": "#EF4444", "블라디미르": "#BE123C", "케인": "#E11D48",
    "애니비아": "#38BDF8", "리산드라": "#0EA5E9", "애쉬": "#60A5FA", "세주아니": "#0284C7", "나미": "#06B6D4", "피즈": "#22D3EE",
    "티모": "#22C55E", "아이번": "#4ADE80", "자이라": "#16A34A", "마오카이": "#15803D", "니달리": "#10B981", "릴리아": "#34D399",
    "가렌": "#F59E0B", "럭스": "#FBBF24", "자르반 4세": "#D97706", "레오나": "#F59E0B", "케일": "#FACC15", "아지르": "#EAB308",
    "아리": "#EC4899", "세라핀": "#F472B6", "소나": "#38BDF8", "소라카": "#C084FC", "유미": "#F472B6", "룰루": "#A855F7",
    "야스오": "#38BDF8", "요네": "#F43F5E", "제드": "#EF4444", "탈론": "#6366F1", "이블린": "#D946EF", "카이사": "#A855F7",
    "징크스": "#EC4899", "바이": "#F43F5E", "제이스": "#3B82F6", "빅토르": "#F59E0B", "하이머딩거": "#EAB308", "에코": "#2DD4BF",
    "진": "#E11D48", "쓰레쉬": "#10B981", "비에고": "#2DD4BF", "칼리스타": "#34D399", "모데카이저": "#14B8A6",
}
ROLE_COLORS = {
    "Fighter": "#F97316",
    "Mage": "#8B5CF6",
    "Assassin": "#EC4899",
    "Marksman": "#06B6D4",
    "Support": "#10B981",
    "Tank": "#3B82F6",
}

# 챔피언마다 3개, 한 상점 안에서 중복 없음.
# 519칸(173상점×3)을 519개 이상의 상품으로 채우므로, 사용 횟수가 0인 상품을
# 최우선으로 배정해 상점 간 중복도 0에 가깝게 만든다(usage 가중치 100).

# 테마별 오탮 방지: 상품명에 이 단어가 있으면 그 테마에서 제외
THEME_EXCLUDE = {
    "plant": ["아령","덤벨","음식물","무드등","초콜릿"],
    "fragrance": ["워시","샴푸","트리트먼트","로션","에센스","세트","미스트 토너"],
    "stress": ["워시","샴푸","크림"],
    "medic": ["크림","로션","세럼","토너","샴푸","아이크림","립"],
    "bulk": ["로션","크림","크림","세럼","토너","샴푸","샴푸","아이크림","화장품","립스틱","앰플"],
    "stock": ["로션","크림","세럼","토너","샴푸","트리트먼트","아이크림","화장품","립스틱","앰플"],
    "food": ["트리트먼트","샴푸","로션","크림","크림","강아지","고양이","고양이","애견"],
    "dessert": ["토너","크림","세럼","앰플","샴푸"],
    "bag": ["마사지","안마","종아리","파우치 쇼핑백"],
    "tools": ["가위눌림"],
    "mirror": ["화장대 거울 커버"],
}

theme_buckets = {t: [] for t in THEME_KEYWORDS}
for _pi, _p in enumerate(products):
    _pname = _p["n"]
    for _t, _kws in THEME_KEYWORDS.items():
        if any(x in _pname for x in THEME_EXCLUDE.get(_t, [])):
            continue
        if any(_k in _pname for _k in _kws):
            theme_buckets[_t].append(_pi)

usage = {pi: 0 for pi in range(len(products))}

def theme_order_for(title, theme_key, primary_role):
    concept = []
    for t, kws in CONCEPT_RULES:
        hay = title if t == "plant" else title.replace("반려식물", "")
        if any(k in hay for k in kws) and t not in concept:
            concept.append(t)
    if "먹을수록" in title:
        concept = ["food", "stock"] + [c for c in concept if c not in ("food", "stock")]
    if "부쉬" in title:
        concept = ["outdoor", "workout"] + [c for c in concept if c not in ("outdoor", "workout")]
    return concept, list(concept)


SHOP_THEMES = []  # (shop_idx, concept_themes, order) 재배치 패스에서 사용


def pick_for(title, theme_key, primary_role, seed_idx, chosen, shop_themes):
    concept, order = theme_order_for(title, theme_key, primary_role)
    fresh = [t for t in order if t not in shop_themes]
    if fresh:
        order = fresh + [t for t in order if t in shop_themes]
    best = None
    for rank, t in enumerate(order):
        pool = [pi for pi in theme_buckets.get(t, []) if pi not in chosen]
        if not pool:
            continue
        pool.sort(key=lambda pi: (usage[pi], (pi * 13 + seed_idx) % 97))
        cand = pool[0]
        score = usage[cand] * 100 + rank * 0.6 + (0 if t in shop_themes else 3)
        if best is None or score < best[0]:
            best = (score, cand, t)
    if best is None:
        return None
    shop_themes.add(best[2])
    return best[1]


def get_shop_products(title, theme_key, primary_role, seed_idx, count=3):
    """챔피언 설명 문구 키워드(컨셉)를 최우선으로, 사용 횟수가 적은 상품부터 3개 배정."""
    chosen = []
    shop_themes = set()
    for _ in range(count):
        pick = pick_for(title, theme_key, primary_role, seed_idx, chosen, shop_themes)
        if pick is None:
            break
        chosen.append(pick)
        usage[pick] += 1

    return chosen

shops = []
for idx, c in enumerate(sorted(champs, key=lambda x: x["name"])):
    name = c["name"]
    tags = c.get("tags", ["Fighter"])
    primary = tags[0]
    color = SPECIAL_COLORS.get(name, ROLE_COLORS.get(primary, "#F59E0B"))

    if name in USER_CUSTOM:
        shop_title = USER_CUSTOM[name]
        pats = SHOP_PATTERNS.get(primary, SHOP_PATTERNS["Fighter"])
        _, theme_key, _ = pats[idx % len(pats)]
        shop_desc = f"{name} 전용 맞춤 큐레이션"
    elif name in CUSTOM_SHOPS:
        shop_title, theme_key, shop_desc = CUSTOM_SHOPS[name]
    else:
        pats = SHOP_PATTERNS.get(primary, SHOP_PATTERNS["Fighter"])
        tpl_title, theme_key, shop_desc = pats[idx % len(pats)]
        shop_title = tpl_title.format(name=name)

    if name == "그라가스":
        dw = [pi for pi in theme_buckets.get("drinkware", [])]
        prod_indices = dw[:3]
        for pi in prod_indices:
            usage[pi] += 1
    elif name == "갱플랭크":
        citrus = [pi for pi, p in enumerate(products) if "감귤" in p["n"] or "귤" in p["n"]]
        prod_indices = citrus[:3]
        for pi in prod_indices:
            usage[pi] += 1
    else:
        prod_indices = get_shop_products(shop_title, theme_key, primary, idx, count=3)
    def clean_hook(st):
        for suf in [" 고르는 템", " 챙기는 템", " 만드는 템", " 버티는 템", " 채우는 템", " 찾는 템", " 템", " 상점"]:
            if st.endswith(suf):
                st = st[:-len(suf)]
        return st.strip()

    def prod_tag(pname):
        if any(k in pname for k in ["전신거울","거울","미러"]): return "거울·인테리어템"
        if any(k in pname for k in ["마사지건","안마기","마사지기","악력기"]): return "안마·릴랙스템"
        if any(k in pname for k in ["스피커","이어폰","헤드셋","사운드바"]): return "사운드템"
        if any(k in pname for k in ["화분","다육","선인장","플랜테리어"]): return "플랜트·다육템"
        if any(k in pname for k in ["가위","드라이버","공구"]): return "공구·수선템"
        if any(k in pname for k in ["백팩","가방","파우치","캐리어","배낭"]): return "가방·여행템"
        if any(k in pname for k in ["술잔","와인잔","위스키","하이볼","오프너","디캔터"]): return "술잔·홈바템"
        if any(k in pname for k in ["덤벨","아령","요가","폼롤러","푸쉬업"]): return "홈트·운동템"
        if any(k in pname for k in ["모니터받침","모니터 받침","키보드","마우스","데스크","독서대"]): return "데스크·거치템"
        if any(k in pname for k in ["에어프라이어","프라이팬","냄비","도마","전기포트","계란찜기","텀블러","김치냉장고"]): return "주방템"
        if any(k in pname for k in ["청소기","음식물","보풀제거기","세제","세탁","탈취","신발살균","키친타올","물티슈","주방세제","수건"]): return "정리·청소템"
        if any(k in pname for k in ["크림","로션","세럼","앰플","토너","에센스","마스크팩","선크림","쿠션","립","컨실러","클렌징","폼","미스트","트리트먼트","샴푸","바디워시","핸드워시","염색","드라이기"]): return "케어·뷰티템"
        if any(k in pname for k in ["족발","과메기","육회","곱창","닭꼬치","부대찌개","닭볶음탕","마라탕","홍게","순대국밥","갈비탕"]): return "야식·안주"
        if any(k in pname for k in ["감귤","귤","사과","한우","연어","장어","게장","새우","낙지","고구마","곰탕","계란","구운란","라면","두유","초콜릿","쿠키","커피","삼겹살"]): return "먹거리"
        if any(k in pname for k in ["탄소매트","전기매트","전기장판","온풍기","히터","난로","온열","핫팩","차렵이불","이불","베개","매트리스","슬리퍼","바디필로우","커튼"]): return "보온·꿀잠템"
        if any(k in pname for k in ["가습기","공기청정","제습","디퓨저","향수","퍼퓸","무드등","크리스마스트리","인형","치이카와","우사기","액막이"]): return "분위기·감성템"
        if any(k in pname for k in ["모니터","키보드","마우스","에어팟","보조배터리","파워뱅크","충전","거치대","노트북","카플레이","그립톡"]): return "장비·테크템"
        if any(k in pname for k in ["고양이","강아지","사료","모래","트릿","배변","펫","화식"]): return "반려템"
        if any(k in pname for k in ["캠핑","등산","침낭","타프","아이젠","철봉","폼롤러","보호대","러닝","요가","토삭스","라켓","낚시","에기","지그"]): return "아웃도어·운동템"
        return "실속 생활템"

    hook = clean_hook(shop_title)
    role_ko = ROLE_KO.get(primary, "챔피언")
    shop_w = []
    for slot_i, pi in enumerate(prod_indices):
        if name == "갱플랭크":
            gangplank_w = [
                "CC기 맞았을 때 W 한 번 누르면 모든 상태이상 싹 풀리는 근본 제주 감귤.",
                "바다 위에서 괴혈병 걸릴 틈 없이 비타민C 풀충전하는 타이벡 조생 감귤.",
                "화약통 터뜨리기 전에 당도부터 채워 넣는 갱플랭크 전용 노지 감귤."
            ]
            shop_w.append(gangplank_w[slot_i % len(gangplank_w)])
            continue
        ptag = prod_tag(products[pi]["n"])
        if slot_i == 0:
            shop_w.append(f"{hook} 스타일답게 제일 먼저 장바구니에 넣는 핵심 {ptag}.")
        elif slot_i == 1:
            shop_w.append(f"{name}({role_ko}) 특유의 텐션으로 한 번 꽂히면 바로 쓰는 {ptag}.")
        else:
            shop_w.append(f"협곡 밖 현실에서도 {name} 컨셉 제대로 살려 주는 마무리 {ptag}.")

    shops.append({
        "id": c["id"],
        "name": name,
        "title": c["title"],
        "roles": [ROLE_KO.get(t, t) for t in tags],
        "color": color,
        "img": f"https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/{c['id']}.png",
        "shop_title": shop_title,
        "shop_desc": shop_desc,
        "prods": prod_indices,
        "w": shop_w,
    })

def make_prod_drip(name, idx=0):
    pools = [
        (["에어프라이어","프라이팬","냄비","도마","전기포트","계란찜기","텀블러","김치냉장고"], [
            "배달비 아껴서 스킨 하나 더 사는 실속 자취생의 주방 치트키.",
            "집밥 해 먹는 퀄리티가 티어 2단계는 올라가는 주방 필수템.",
            "요리 귀찮을 때도 이거 하나면 10분 만에 한 끼 뚝딱 완성.",
        ]),
        (["청소기","음식물","보풀제거기","세제","세탁","탈취","신발살균","키친타올","물티슈","주방세제","수건"], [
            "귀찮은 집안일 Q 한 방에 싹 밀어 버리고 겜 한 판 더 돌리는 효율템.",
            "한 번 들여놓으면 자취방 먼지·냄새 스트레스 반으로 줄어듦.",
            "혼자 살수록 청소는 장비빨. 손 안 대고 깔끔해지는 게 최고임.",
        ]),
        (["크림","로션","세럼","앰플","토너","에센스","마스크팩","선크림","쿠션","립","컨실러","클렌징","폼","미스트","트리트먼트"], [
            "밤새 랭크 돌려도 피부·머릿결만큼은 1티어 유지시켜 주는 케어템.",
            "건조한 겨울철 컨디션 무너지기 전에 발라 둬야 후회 안 함.",
            "올영 세일 기다릴 필요 없이 가성비로 쟁여 쓰기 좋은 찐 관리템.",
        ]),
        (["족발","과메기","육회","곱창","닭꼬치","부대찌개","닭볶음탕","마라탕","홍게","순대국밥","갈비탕"], [
            "소환사 협곡 1패 하고 맘 달랠 때 이만한 술안주가 없음.",
            "새벽 솔랭 끝나고 야식으로 뜯으면 넥서스 터진 기억도 잊힘.",
            "배달 앱 켜기 전에 쟁여 두면 야식비 반으로 줄어드는 찐 안주.",
        ]),
        (["감귤","귤","사과","한우","연어","장어","게장","새우","낙지","고구마","곰탕","계란","구운란","라면","두유","초콜릿","쿠키","커피","삼겹살"], [
            "큐 잡히는 30초 사이에 후딱 까먹기 딱 좋은 실속 먹거리.",
            "집에 쟁여 두면 밤새 겜하다가 배고플 때 든든하게 꺼내 먹음.",
            "배달 최소주문금액 채우느라 돈 날릴 바에 이게 백 배 이득.",
        ]),
        (["탄소매트","전기매트","전기장판","온풍기","히터","난로","온열","핫팩","차렵이불","이불","베개","매트리스","슬리퍼","바디필로우","커튼"], [
            "한파에 손 시리면 카이팅 안 됨. 방 온도부터 1티어로 올려야 함.",
            "이불 밖은 위험한 겨울, 전기세 걱정 덜고 따뜻하게 버티는 생존템.",
            "자취방 외풍 막아 주고 다음 날 컨디션 풀피로 채워 주는 꿀잠 픽.",
        ]),
        (["가습기","공기청정","제습","디퓨저","향수","퍼퓸","무드등","크리스마스트리","인형","치이카와","우사기","액막이"], [
            "칙칙한 원룸 공기랑 분위기 한 번에 180도 바꿔 놓는 감성템.",
            "방 안에 하나만 둬도 자취방 퀄리티가 티어 2단계는 올라감.",
            "집들이 선물이나 나한테 주는 소소한 보상으로 딱 좋은 취향 저격템.",
        ]),
        (["모니터","키보드","마우스","에어팟","보조배터리","파워뱅크","충전","거치대","노트북","카플레이","그립톡"], [
            "장비빨 세우는 소환사 필수 픽. 한 번 써 보면 역체감 바로 옴.",
            "책상 위 세팅 깔끔하게 잡아야 연승 각도 제대로 나옴.",
            "선 꼬이고 배터리 닳는 스트레스 싹 없애 주는 데스크·외출 치트키.",
        ]),
        (["샴푸","탈모","바디워시","핸드워시","트리트먼트","염색","드라이기","제모","면도","코털"], [
            "밤새고 떡진 머리·푸석한 컨디션 한 방에 정리해 주는 그루밍 픽.",
            "매일 쓰는 생필품은 검증된 걸로 대용량 쟁여 두는 게 제일 남는 장사.",
            "깔끔하게 관리하고 나가면 어디 가든 기본 이상은 먹고 들어감.",
        ]),
        (["크림","로션","세럼","앰플","토너","에센스","마스크팩","선크림","쿠션","립","컨실러","클렌징","폼","미스트"], [
            "밤새 랭크 돌려도 피부만큼은 1티어 유지시켜 주는 데일리 케어템.",
            "건조한 겨울철 피부 장벽 무너지기 전에 발라 둬야 후회 안 함.",
            "올영 세일 기다릴 필요 없이 가성비로 쟁여 쓰기 좋은 찐 관리템.",
        ]),
        (["고양이","강아지","사료","모래","트릿","배변","펫","화식"], [
            "우리 집 주인님 심기 불편하시면 겜 집중 안 됨. 무조건 대령해야 함.",
            "집사 지갑은 얇아져도 털뭉치 컨디션은 풀피로 지켜 주는 필수템.",
            "재구매율 높은 반려템이라 쟁여 두면 한동안 걱정 끝.",
        ]),
        (["캠핑","등산","침낭","타프","아이젠","철봉","폼롤러","보호대","러닝","요가","토삭스","라켓","낚시","에기","지그"], [
            "컴퓨터 앞만 지키다 몸 굳기 전에 밖으로 나가고 싶게 만드는 템.",
            "장비 하나 바꿨을 뿐인데 운동·아웃도어 퀄리티가 확 달라짐.",
            "가성비 좋게 튼튼해서 초보부터 고인물까지 무난하게 쓰기 좋음.",
        ]),
    ]
    for kws, lines in pools:
        if any(k in name for k in kws):
            return lines[idx % len(lines)]
    fallback = [
        "막상 없으면 아쉽고, 하나 들여놓으면 매일 손 가는 실속템.",
        "가성비랑 실사용 후기 보고 골라 둔 후회 없는 생활 픽.",
        "자취방에 하나쯤 구비해 두면 삶의 질 은근히 올라가는 아이템.",
    ]
    return fallback[idx % len(fallback)]


prod_slim = [
    {
        "n": p["n"],
        "s": p["s"],
        "p": p["p"],
        "o": p.get("o", ""),
        "u": p["u"],
        "g": p["g"],
        "w": make_prod_drip(p["n"], idx),
    }
    for idx, p in enumerate(products)
]

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>롤 현실상점 | 전 챔피언 {len(shops)}명 맞춤 상점</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    body {{ font-family: 'Noto Sans KR', sans-serif; background: #0B101B; color: #F4F6FA; -webkit-font-smoothing: antialiased; }}
    .no-scrollbar::-webkit-scrollbar {{ display: none; }}
    .no-scrollbar {{ -ms-overflow-style: none; scrollbar-width: none; }}
  </style>
</head>
<body class="min-h-screen flex flex-col">

  <div class="bg-[#060911] text-slate-300 text-xs py-2 px-4 text-center border-b border-slate-800">
    본 페이지는 <strong class="text-white">네이버 쇼핑커넥트</strong> 활동의 일환으로, 링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
  </div>

  <header class="sticky top-0 z-30 bg-[#0B101B]/95 backdrop-blur border-b border-slate-800">
    <div class="max-w-6xl mx-auto px-4 py-3.5 flex flex-wrap items-center justify-between gap-3">
      <a href="#top" onclick="closeShop(); return false;" class="flex items-center gap-2.5">
        <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-400 to-amber-600 text-slate-950 font-black flex items-center justify-center shadow text-lg">
          ⚔️
        </div>
        <div>
          <div class="flex items-center gap-2">
            <span class="text-lg font-extrabold tracking-tight text-white">롤 현실상점</span>
            <span class="text-[11px] font-bold px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-300 border border-amber-400/30">{len(shops)}개 챔프 상점</span>
          </div>
          <p class="text-[11px] text-slate-400">챔피언을 고르면 전용 상점이 열립니다</p>
        </div>
      </a>

      <div class="flex items-center gap-2">
        <button id="gachaBtn" class="px-3.5 py-2 rounded-xl bg-amber-400 hover:bg-amber-300 text-slate-950 text-xs font-extrabold transition cursor-pointer">
          🎲 랜덤 상점 들어가기
        </button>
        <a href="./index.html" class="px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700">
          Buying sense →
        </a>
      </div>
    </div>
  </header>

  <main class="max-w-6xl mx-auto w-full px-4 py-6 space-y-5 flex-1">

    <!-- 선택된 챔피언 상점 모달 -->
    <div id="shopModal" class="hidden fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-3 sm:p-6 overflow-y-auto" onclick="if(event.target===this) closeShop()">
      <section id="shopView" class="w-full max-w-4xl max-h-[90vh] overflow-y-auto rounded-2xl p-5 sm:p-6 shadow-2xl space-y-5 border"></section>
    </div>

    <!-- 검색 & 포지션 필터 -->
    <section class="space-y-3">
      <input
        id="searchInput"
        type="search"
        placeholder="챔피언 이름 또는 상점명 검색 (예: 브랜드, 브라이어, 티모)"
        class="w-full px-4 py-3 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white placeholder:text-slate-400 focus:outline-none focus:border-amber-400"
      />
      <div id="roleTabs" class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-1"></div>
      <div id="countText" class="text-xs text-slate-400"></div>
    </section>

    <!-- 챔피언 상점 그리드 -->
    <section id="grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"></section>
  </main>

  <footer class="max-w-6xl mx-auto w-full px-4 py-6 text-center text-[11px] text-slate-500 border-t border-slate-800/80">
    롤 현실상점 · Buying sense 특별 기획전 · 모든 상품 링크는 네이버 쇼핑커넥트 제휴 링크로 연결됩니다.
  </footer>

<footer class="max-w-6xl mx-auto px-4 py-6 text-center text-[11px] text-slate-500 border-t border-slate-800/70 mt-8">본 페이지는 Riot Games가 공식 제작하거나 보증하는 서비스가 아니며, League of Legends 및 관련 캐릭터·이미지의 모든 권리는 Riot Games, Inc.에 있습니다.</footer>
  <script>
    const PRODUCTS = {json.dumps(prod_slim, ensure_ascii=False)};
    const SHOPS = {json.dumps(shops, ensure_ascii=False)};
    const ROLES = ["전체", "전사", "마법사", "암살자", "원거리", "서포터", "탱커"];
    let activeRole = "전체";
    let query = "";

    function openShop(champId) {{
      const s = SHOPS.find(x => x.id === champId);
      if (!s) return;
      if (location.hash !== "#champ=" + encodeURIComponent(s.id)) {{
        history.replaceState(null, "", "#champ=" + encodeURIComponent(s.id));
      }}
      const modal = document.getElementById("shopModal");
      const box = document.getElementById("shopView");
      modal.classList.remove("hidden");
      document.body.style.overflow = "hidden";
      box.style.background = `linear-gradient(160deg, ${{s.color}}22 0%, #0f172a 90%)`;
      box.style.borderColor = s.color + "88";
      box.innerHTML = `
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
          <div class="flex items-center gap-3.5">
            <img src="${{s.img}}" alt="${{s.name}}" style="border-color:${{s.color}}" class="w-16 h-16 rounded-2xl border-2 object-cover shrink-0" />
            <div>
              <div class="flex items-center gap-2 flex-wrap">
                <span class="text-xs font-bold" style="color:${{s.color}}">${{s.name}} · ${{s.title}}</span>
                ${{s.roles.map(r => `<span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">${{r}}</span>`).join("")}}
              </div>
              <h1 class="text-xl sm:text-2xl font-extrabold text-white mt-0.5">${{s.shop_title}}</h1>
              
            </div>
          </div>
          <button onclick="closeShop()" class="self-start sm:self-center shrink-0 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-bold text-slate-200 border border-slate-700 cursor-pointer">
            닫기 ✕
          </button>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          ${{s.prods.length === 0 ? `<div class="col-span-full text-center py-10 text-sm text-slate-400 bg-slate-950/50 rounded-xl border border-slate-800">이 챔피언 문구에 딱 맞는 상품을 새로 찾는 중입니다 🔍</div>` : s.prods.map((pi, idx) => {{
            const p = PRODUCTS[pi];
            const curN = Number(String(p.p || '').replace(/[^0-9]/g, ''));
            const origN = Number(String(p.o || '').replace(/[^0-9]/g, ''));
            const discPct = (origN > curN && curN > 0) ? Math.round((1 - curN / origN) * 100) : 0;
            const hotBadge = discPct >= 50 ? `<span class="inline-block ml-1.5 px-1.5 py-0.5 rounded bg-red-600 text-white text-[10px] font-extrabold align-middle">🔥 ${{discPct}}%</span>` : '';
            return `
              <div class="bg-slate-950/75 border border-slate-800 rounded-xl p-3.5 flex flex-col justify-between gap-3">
                <div class="flex gap-3">
                  <img src="${{p.g}}" alt="${{p.n}}" loading="lazy" class="w-16 h-16 rounded-lg object-cover shrink-0 bg-slate-800" />
                  <div class="min-w-0 flex-1">
                    <div class="text-[11px] text-slate-400 truncate">${{p.s}}</div>
                    <div class="text-xs font-bold text-white line-clamp-2 leading-snug mt-0.5">${{p.n}}</div>
                    <div class="text-sm font-extrabold text-[#03C75A] mt-1">${{p.p}}원${{hotBadge}}</div>
                  </div>
                </div>
                <p class="text-[11px] text-slate-300 bg-slate-900/90 border border-slate-800 rounded-lg px-2.5 py-2 leading-relaxed">💬 ${{s.name}} 픽: ${{(s.w && s.w[idx]) || p.w}}</p>
                <a href="${{p.u}}" target="_blank" rel="noopener" class="block text-center py-2 rounded-lg bg-[#03C75A] hover:bg-[#02B150] text-white text-xs font-extrabold transition">
                  네이버 쇼핑에서 보기 ↗
                </a>
              </div>
            `;
          }}).join("")}}
        </div>
      `;
    }}

    function closeShop() {{
      document.getElementById("shopModal").classList.add("hidden");
      document.body.style.overflow = "";
      if (location.hash) history.replaceState(null, "", location.pathname + location.search);
    }}

    function renderTabs() {{
      const el = document.getElementById("roleTabs");
      el.innerHTML = ROLES.map(r => {{
        const cnt = r === "전체" ? SHOPS.length : SHOPS.filter(x => x.roles.includes(r)).length;
        const on = activeRole === r;
        return `<button data-role="${{r}}" class="role-btn shrink-0 px-3.5 py-1.5 rounded-full text-xs font-bold border transition cursor-pointer ${{
          on ? "bg-amber-400 text-slate-950 border-amber-400" : "bg-slate-900 text-slate-300 border-slate-700 hover:border-slate-500"
        }}">${{r}} (${{cnt}})</button>`;
      }}).join("");
    }}

    function renderGrid() {{
      const q = query.trim().toLowerCase();
      const filtered = SHOPS.filter(s => {{
        const roleOk = activeRole === "전체" || s.roles.includes(activeRole);
        if (!roleOk) return false;
        if (!q) return true;
        return (s.name + " " + s.title + " " + s.shop_title + " " + s.shop_desc).toLowerCase().includes(q);
      }});

      document.getElementById("countText").textContent = `상점 ${{filtered.length}}곳`;
      document.getElementById("grid").innerHTML = filtered.map(s => `
        <article onclick="openShop('${{s.id}}')" style="border-color:${{s.color}}44; background:linear-gradient(155deg, ${{s.color}}18 0%, #0f172a 60%)" class="border rounded-2xl p-4 flex flex-col justify-between gap-3 cursor-pointer hover:brightness-110 transition">
          <div>
            <div class="flex items-center gap-3 mb-2">
              <img src="${{s.img}}" alt="${{s.name}}" loading="lazy" style="border-color:${{s.color}}" class="w-12 h-12 rounded-xl border-2 object-cover shrink-0" />
              <div class="min-w-0">
                <div class="flex items-center gap-1.5 flex-wrap">
                  <span class="text-xs font-bold" style="color:${{s.color}}">${{s.name}}</span>
                  ${{s.roles.map(r => `<span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-800/90 text-slate-200 font-semibold">${{r}}</span>`).join("")}}
                </div>
                <h2 class="text-sm font-extrabold text-white leading-snug mt-0.5">${{s.shop_title}}</h2>
              </div>
            </div>
            
          </div>
          <div style="background:${{s.color}}26; color:${{s.color}}; border-color:${{s.color}}55" class="text-center py-2 rounded-xl border text-xs font-extrabold">
            상점 들어가기 →
          </div>
        </article>
      `).join("");
    }}

    document.getElementById("roleTabs").addEventListener("click", e => {{
      const btn = e.target.closest(".role-btn");
      if (!btn) return;
      activeRole = btn.dataset.role;
      renderTabs();
      renderGrid();
    }});

    document.getElementById("searchInput").addEventListener("input", e => {{
      query = e.target.value;
      renderGrid();
    }});

    document.getElementById("gachaBtn").addEventListener("click", () => {{
      const s = SHOPS[Math.floor(Math.random() * SHOPS.length)];
      openShop(s.id);
    }});

    renderTabs();
    renderGrid();

    if (location.hash.startsWith("#champ=")) {{
      const cid = decodeURIComponent(location.hash.slice(7));
      openShop(cid);
    }}
  </script>
<script>
(function(){{
  try {{
    try {{
      var qp = new URLSearchParams(location.search);
      if (qp.get("me") === "1") {{
        localStorage.setItem("sc_ignore_me", "1");
        var t = document.createElement("div");
        t.textContent = "✅ 내 기기 방문·클릭 집계 제외 완료!";
        t.style.cssText = "position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#03c75a;color:#fff;padding:10px 16px;border-radius:12px;font-size:13px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
        document.body.appendChild(t);
        setTimeout(function(){{ t.remove(); }}, 3500);
      }} else if (qp.get("me") === "0") {{
        localStorage.removeItem("sc_ignore_me");
      }}
      if (localStorage.getItem("sc_ignore_me") === "1") return;
    }} catch (e) {{}}
    var NS = "sweet-cucumber-shoping-v1";
    var BASE = "https://abacus.jasoncameron.dev/hit/" + NS + "/";
    var kst = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
    function ping(k) {{
      fetch(BASE + k, {{ mode: "no-cors", keepalive: true }}).catch(function(){{}});
    }}
    if (!sessionStorage.getItem("sc_pv_lol_pick_" + kst)) {{
      sessionStorage.setItem("sc_pv_lol_pick_" + kst, "1");
      ping("total_views");
      ping("views_lol_pick");
      ping("day_" + kst);
      ping("day_" + kst + "_lol_pick");
    }}
    if (!localStorage.getItem("sc_uv_v1")) {{
      localStorage.setItem("sc_uv_v1", "1");
      ping("unique_visitors");
    }}
    var _lastNaverHit = 0;
    function _hitNaver(e) {{
      var a = e.target && e.target.closest ? e.target.closest("a") : null;
      if (a && a.href && a.href.indexOf("naver.me") !== -1) {{
        var now = Date.now();
        if (now - _lastNaverHit < 700) return;
        _lastNaverHit = now;
        ping("product_clicks");
        ping("clicks_" + kst);
      }}
    }}
    document.addEventListener("pointerdown", _hitNaver, true);
    document.addEventListener("click", _hitNaver, true);
  }} catch (e) {{}}
}})();
</script>
</body>
</html>
"""

with open("work/selectnote/lol-pick.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Generated themed lol-pick.html without previews!")
