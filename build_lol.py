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

# ---- 컨셉 키트 (챔피언별 컨셉 → 상품 묶음) ----
# 상점 제목의 낱말을 상품명과 대조하는 방식 대신, 챔피언마다 컨셉 키트를 정해
# (data/champ_kits.json) 그 키트 안에서만 3개를 고른다.
# 키트 값은 상품명에 들어 있는 단어(부분 일치) 목록이다.
KITS = {
    "survival": ["전투식량", "비상식량", "비화식", "정수기", "손전등", "후레쉬", "핫팩",
                 "보온대", "랜턴", "담요", "멀티툴", "구급", "응급", "호루라기", "파라코드",
                 "군용", "전술", "로카"],
    "winter": ["온열", "전기매트", "탄소매트", "전기장판", "온풍기", "히터", "난로", "난방",
               "핫팩", "기모", "패딩", "방한", "보온", "온수매트", "발난로", "찜질", "어그",
               "부츠", "넥워머", "목도리", "귀마개", "장갑", "털슬리퍼", "방한화"],
    "sleep": ["이불", "베개", "매트리스", "토퍼", "침구", "수면", "암막", "커튼", "침대",
              "방석", "파자마"],
    "cook": ["에어프라이어", "냄비", "프라이팬", "도마", "식기", "계란찜기", "멀티쿠커",
             "전골", "후라이팬", "그릴", "오븐", "밥솥", "김치냉장고", "찜기", "쿡", "에그팬",
             "토스터", "칼", "웍", "냄비받침"],
    "clean": ["청소기", "세제", "세탁", "탈취", "보풀", "수건", "정리함", "리빙박스", "건조기",
              "다리미", "음식물", "쓰레기통", "키친타올", "물티슈", "휴지", "살균", "빨래", "청소"],
    "camp": ["캠핑", "등산", "침낭", "타프", "텐트", "아이젠", "웨건", "랜턴", "버너", "바베큐",
             "비비큐", "스툴", "백패킹", "폴딩", "릴렉스 체어", "캠핑 체어", "등산양말", "등산화",
             "트레킹", "캠핑의자", "침낭"],
    "workout": ["덤벨", "아령", "케틀벨", "폼롤러", "보호대", "요가", "홈트", "헬스", "철봉",
                "푸쉬업", "밴드", "스트레칭", "복대", "테이핑", "짐볼", "악력기", "턱걸이"],
    "desk": ["모니터", "키보드", "마우스", "거치대", "노트북", "독서대", "데스크", "책상",
             "장패드", "모니터암", "받침대", "태블릿", "의자"],
    "beauty": ["크림", "세럼", "토너", "샴푸", "선크림", "로션", "앰플", "에센스", "마스크팩",
               "클렌징", "핸드크림", "미스트", "트리트먼트", "아이크림", "바디워시", "스킨",
               "뷰티", "면도기", "드라이기", "염색", "쿠션", "립밤", "화장품"],
    "mood": ["디퓨저", "향수", "인형", "크리스마스트리", "캔들", "오로라", "방향제",
             "프로젝터", "오브제", "화병", "액자", "키링"],
    "tech": ["보조배터리", "에어팟", "이어폰", "스피커", "블루투스", "그립톡", "카플레이",
             "케이블", "건전지", "CCTV", "홈캠", "충전기", "모니터", "키보드", "마우스",
             "노트북", "태블릿", "스마트워치", "무선 충전"],
    "food": ["과일", "귤", "감귤", "사과", "한우", "초콜릿", "쿠키", "우유", "계란", "구운란",
             "견과", "라면", "고구마", "유산균", "닭가슴살", "샐러드", "프로틴",
             "마카롱", "모찌", "떡", "식빵", "캔디", "젤리", "두유", "연어", "새우", "장어",
             "미역", "과자", "조미김", "구운김", "통조림", "참치", "스팸", "호박팥차",
             "꿀스틱", "알밤", "약단밤", "군밤"],
    "anju": ["족발", "육회", "곱창", "막창", "부대찌개", "마라탕", "삼겹살", "닭볶음탕",
             "닭꼬치", "술안주", "야식", "갈비탕", "순대국밥", "해장국", "홍게", "게장", "과메기",
             "안주", "전골", "대창", "치킨", "불닭", "훈제", "닭발", "오돌뼈", "곱이", "대패",
             "수육", "육사시미", "짬뽕"],
    "pet": ["고양이", "강아지", "사료", "모래", "트릿", "배변", "펫", "화식", "캣", "반려동물",
            "애견", "스크래쳐", "캣타워", "캣폴"],
    "bath": ["가습기", "제습", "비데", "욕실", "샤워", "목욕", "타월", "수건", "구강", "칫솔",
             "가글", "치약", "면도", "세안", "욕조", "변기", "공기청정기"],
    "storage": ["리빙박스", "수납", "정리함", "선반", "서랍", "트롤리", "바구니", "빨래바구니",
                "옷장", "행거", "정리대", "보관함"],
    "car": ["차량용", "자동차", "카플레이", "방향제", "와이퍼", "코팅", "세정", "광택", "타이어",
            "햇빛가리개", "유막", "안티포그", "세차", "블랙박스", "핸들"],
    "drink": ["술잔", "위스키", "칵테일", "디캔터", "하이볼", "와인", "오프너", "소주잔",
              "맥주잔", "언더락", "글라스"],
    "diy": ["공구", "가위", "보풀", "드라이버", "니퍼", "펜치", "줄자", "커터", "수선", "접착",
            "테이프", "나사", "공작", "공구함", "수공구", "렌치", "스패너", "핸드툴",
            "전동드릴", "글루건", "실리콘건", "타카", "드릴", "못질", "공구세트"],
    "plant": ["화분", "다육", "선인장", "플랜테리어", "꽃다발", "화초", "몬스테라", "행잉",
              "이오난사", "화병", "꽃화분", "반려식물", "식물행성", "원예"],
    "gift": ["선물세트", "파우치", "키링", "인형", "쿠션", "소품", "답례품", "쇼핑백", "스티커",
             "다이어리", "문구", "선물포장", "보자기"],
    "wear": ["후드", "맨투맨", "파자마", "양말", "장갑", "부츠", "슬리퍼", "패딩", "조끼",
             "티셔츠", "바지", "스카프", "넥워머", "모자", "니트", "가디건", "코트", "재킷"],
    "health": ["영양제", "비타민", "오메가", "홍삼", "유산균", "루테인", "콜라겐", "프로틴",
               "칼슘", "마그네슘", "관절", "눈건강", "아연", "철분", "멀티비타민"],
    "music": ["스피커", "이어폰", "사운드바", "턴테이블", "앰프", "헤드셋", "오디오", "에어팟"],
    "wallet": ["지갑", "카드지갑", "명함", "반지갑", "장지갑", "동전", "월렛", "지폐"],
    "mirror": ["거울", "전신거울", "화장대"],
    "light": ["무드등", "랜턴", "조명", "전구", "프로젝터", "수면등", "오로라", "플로어 스탠드",
              "스탠드 조명", "무드라이트"],
    "bundle": ["1+1", "2+1", "3+1", "4개입", "2개입", "3개입", "세트", "묶음", "대용량", "패밀리",
               "기획", "더블", "2개", "3개", "4개", "5개", "10개"],
    "home": ["인테리어", "러그", "커튼", "가습기", "선반", "화병", "액자", "오브제",
             "수납", "조명", "원목"],
    "durable": ["스텐", "올스텐", "티타늄", "주물", "고중량", "철제", "스틸", "내구", "업소용",
                "군용", "산업용", "무쇠", "스테인리스", "튼튼", "법랑"],
    "summer": ["선풍기", "냉감", "쿨러", "아이스", "제습", "선크림", "양산", "햇빛", "쿨링",
               "냉각", "모기"],
    "bag": ["백팩", "가방", "파우치", "캐리어", "크로스백", "토트백", "보부상", "배낭", "힙색",
            "여행용", "에코백", "미니백"],
    "scent": ["향수", "디퓨저", "퍼퓸", "방향제", "캔들", "룸스프레이", "사쉐", "섬유향수",
              "오드퍼퓸", "디퓨져"],
    "dessert": ["초콜릿", "쿠키", "모찌", "마카롱", "젤리", "캔디", "떡", "식빵", "과자", "약과",
                "한과", "양갱", "호떡", "붕어빵"],
    "spa": ["마사지", "안마", "찜질", "폼롤러", "스트레칭", "눈찜질", "온열안대", "마사지건",
            "안마기"],
    "face": ["아이크림", "클렌징", "선크림", "파운데이션", "컨실러", "마스카라", "아이섀도",
             "블러셔", "팩트", "메이크업", "립밤", "립스틱", "쉐이딩", "하이라이터", "틴트",
             "아이라이너", "립글로스", "쿠션"],
}

# 키트별 오탐 방지: 상품명에 이 단어가 있으면 그 키트에서 제외
KIT_EXCLUDE = {
    "beauty": ["크림화이트", "슬리퍼", "방석", "폼롤러", "유칼립", "드라이기"],
    "sleep": ["트리트먼트", "수면등", "침구청소기"],
    "mood": ["트리트먼트", "트레이", "트리머", "캣타워"],
    "desk": ["모니터인형", "백팩", "가방", "캠핑", "구강"],
    "tech": ["모니터인형", "백팩", "가방"],
    "clean": ["세탁가능", "세탁 가능", "가습기", "공기청정", "캔들", "양초"],
    "food": ["김치", "김보람", "김서림", "김장", "샴푸", "트리트먼트", "사료", "강아지", "고양이",
             "계란찜기", "에어프라이어", "에기", "채비", "지그", "프라이팬", "멀티팬", "청결제", "Y존", "토너"],
    "camp": ["안주미", "경량 청소기", "경량백팩", "밀키트", "마라탕", "부대찌개", "국밥", "갈비탕",
             "햄폭탄", "안주", "가위", "식기", "전투식량", "캠핑음식", "구운계란", "훈제계란",
             "라면", "커피", "온풍기", "전기매트", "탄소매트", "가습기", "샐러드", "닭가슴살",
             "텀블러"],
    "diy": ["칼슘", "테이핑", "유칼립", "칼집", "칼굴리", "패치"],
    "face": ["슬리퍼", "방석", "크림화이트", "침대", "소파", "털", "슬립", "헤어"],
    "home": ["방풍비닐", "비닐", "캣타워", "퍼퓸", "향수", "방향제", "지갑", "모니터"],
    "light": ["모니터", "태블릿", "독서대", "거치대", "캣타워"],
    "spa": ["후드", "집업", "패션"],
    "plant": ["꽃게", "꽃차", "꽃쿠키", "포춘쿠키", "식물성", "아령"],
    "bundle": ["화장품", "크림", "세럼", "로션", "샴푸", "향수", "가습기", "청소기", "냉장고",
               "의자", "충전기", "이어폰", "모니터", "에어팟", "드라이기", "커피머신", "선풍기",
               "비타민", "루테인", "오메가", "보호대", "필터", "홍삼", "마스크팩", "덤벨", "아령",
               "케틀벨", "사료", "고양이", "강아지", "만년필", "다이어리", "앰플", "에센스", "토너", "커튼"],
    "storage": ["디퓨저", "지갑", "모니터"],
    "drink": ["새우", "김치냉장고", "가습기", "칵테일새우", "안주"],
    "wallet": ["패치"],
    "bag": ["전기포트", "분유"],
    "anju": ["에어프라이어", "멀티쿠커", "냄비", "훈제박스", "바베큐", "그릴", "전투식량", "안주미"],
    "cook": ["식기세척", "김치냉장고", "약단밤", "밤", "밀키트", "부대찌개", "칼굴리", "칼로리"],
    "health": ["샴푸", "트리트먼트", "사료", "강아지", "고양이", "아이크림", "크림"],
    "scent": ["핸드워시", "바디워시", "샴푸"],
    "summer": ["아이스박스", "스티로폼"],
    "durable": ["스틸시리즈", "모니터", "핫팩", "가습기", "전기포트", "텀블러", "충전", "살균", "청소기", "음식물", "랜턴"],
    "dessert": ["샴푸", "크림", "세럼", "화장품", "고양이", "강아지", "모래", "사료", "모찌네"],
}

# 컨셉이 3개를 못 채울 때 보충할 키트 (앞에서부터)
KIT_FALLBACK = {
    "plant": ["home", "gift"],
    "drink": ["cook", "gift"],
    "mirror": ["home", "gift"],
    "wallet": ["bag", "gift"],
    "music": ["tech", "gift"],
    "survival": ["camp", "home"],
    "car": ["tech", "home"],
    "wear": ["gift", "winter"],
    "durable": ["clean", "cook"],
    "summer": ["cool", "home"],
    "scent": ["mood", "gift"],
    "storage": ["clean", "home"],
    "bath": ["clean", "home"],
    "spa": ["health", "home"],
    "face": ["beauty", "gift"],
    "light": ["mood", "home"],
    "anju": ["food", "cook"],
    "dessert": ["food", "gift"],
    "bundle": ["clean", "food", "home"],
}
DEFAULT_FALLBACK = ["home", "gift", "bundle"]

# 역할별 기본 키트 (champ_kits.json 에 없는 챔피언용)
ROLE_KITS = {
    "Fighter": ["workout"],
    "Mage": ["tech"],
    "Assassin": ["tech"],
    "Marksman": ["desk"],
    "Support": ["beauty"],
    "Tank": ["clean"],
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
# 519칸(173상점×3)을 1,001개 상품으로 채우므로, 사용 횟수가 0인 상품을 최우선으로
# 배정해 상점 간 중복을 억제한다(usage 가중치 100). 키트 순서는 그다음 기준이라,
# 앞 키트에 아직 안 쓴 상품이 남아 있으면 반드시 그 키트에서 고른다.

with open("work/selectnote/data/champ_kits.json", "r", encoding="utf-8") as f:
    CHAMP_KITS = json.load(f)

# 이름이 거의 같은 중복 상품(예: 포항 구룡포 과메기 4종)은 대표 1개만 키트에 넣는다.
import difflib
import re as _re


def _norm_name(s):
    return _re.sub(r"[^0-9A-Za-z가-힣]", "", s)


def _words(s):
    return set(w for w in _re.split(r"[\s,/\[\]()+xX*·]+", s) if len(w) >= 2)


_norms = [_norm_name(p["n"]) for p in products]
_wordsets = [_words(p["n"]) for p in products]
_shadow = set()
_cmp = 0
for _i in range(len(products)):
    if _i in _shadow:
        continue
    for _j in range(_i + 1, len(products)):
        if _j in _shadow:
            continue
        if not (_wordsets[_i] & _wordsets[_j]):
            continue
        _cmp += 1
        a, b = _norms[_i], _norms[_j]
        if not a or not b:
            continue
        if abs(len(a) - len(b)) > max(len(a), len(b)) * 0.55:
            continue
        if difflib.SequenceMatcher(None, a, b).ratio() >= 0.62:
            _shadow.add(_j)


# 상품명 키워드 매칭: 낱말 경계를 지켜 짧은 키워드의 오탐(콤팩트→팩트, 제니퍼룸→니퍼,
# 생활공작소→공작, 유칼립투스→칼)을 막는다.
_HEAD_NOUNS = {
    "이불", "베개", "가위", "장갑", "양말", "수건", "향수", "지갑", "인형", "쿠션", "조명",
    "랜턴", "세트", "박스", "매트", "패드", "커버", "스툴", "체어", "컵", "잔", "팬",
    "냄비", "도마", "식기", "수납", "정리", "거울", "스피커", "이어폰", "키보드", "마우스",
    "모니터", "의자", "책상", "행거", "선반", "바구니", "휴지", "세제", "비누", "칫솔",
    "가글", "면도", "드라이기", "고데기", "우산", "양산", "부츠", "슬리퍼", "조끼",
    "패딩", "니트", "가디건", "코트", "재킷", "후드", "바지", "모자", "스카프",
}
_BOUND = r" \t/[,()\[\]{}+·|*~-]"


def match_kw(name, kw):
    start = 0
    n = len(name)
    while True:
        i = name.find(kw, start)
        if i < 0:
            return False
        prev_ok = i == 0 or name[i - 1] in _BOUND
        j = i + len(kw)
        next_ok = j >= n or name[j] in _BOUND
        if prev_ok or (next_ok and (len(kw) >= 3 or kw in _HEAD_NOUNS)):
            return True
        start = i + 1

FAMILIES = {
    "가습기": ["가습기"], "청소기": ["청소기"], "캔들워머": ["캔들워머", "워머"],
    "데스크매트": ["데스크매트", "장패드", "마우스패드"], "바구니": ["바구니", "햄퍼"], "김치냉장고": ["김치냉장고"],
    "도마": ["도마"], "냉장고": ["냉장고"], "프라이팬": ["프라이팬", "후라이팬", "팬"],
    "냄비": ["냄비", "쿠커"], "무드등": ["무드등"], "랜턴": ["랜턴", "조명"],
    "마사지": ["마사지", "안마"], "향수": ["향수", "퍼퓸"], "디퓨저": ["디퓨저", "디퓨져", "방향제"],
    "이어폰": ["이어폰", "에어팟", "헤드셋"], "스피커": ["스피커"], "키보드": ["키보드"],
    "마우스": ["마우스"], "모니터": ["모니터"], "거치대": ["거치대", "받침대"],
    "지갑": ["지갑", "월렛"], "인형": ["인형"], "화분": ["화분", "다육"],
    "이불": ["이불", "담요"], "베개": ["베개"], "매트리스": ["매트리스", "토퍼"],
    "세제": ["세제"], "수건": ["수건", "타월"], "텀블러": ["텀블러", "보온병", "머그"],
    "보조배터리": ["보조배터리", "파워뱅크"], "충전기": ["충전기"], "케틀벨": ["케틀벨"],
    "덤벨": ["덤벨", "아령"], "폼롤러": ["폼롤러"], "보호대": ["보호대"],
    "초콜릿": ["초콜릿", "초콜렛"], "쿠키": ["쿠키"], "견과": ["견과"],
    "사료": ["사료"], "모래": ["모래"], "트릿": ["트릿"],
    "선크림": ["선크림"], "크림": ["크림"], "세럼": ["세럼", "앰플"], "로션": ["로션"],
    "토너": ["토너"], "샴푸": ["샴푸"], "립밤": ["립밤", "립스틱", "틴트"],
    "아이크림": ["아이크림"], "쿠션": ["쿠션"], "마스크팩": ["마스크팩"],
    "비타민": ["비타민"], "홍삼": ["홍삼"], "유산균": ["유산균"], "오메가": ["오메가"],
    "커피": ["커피"], "라면": ["라면"], "계란": ["계란", "구운란"], "귤": ["귤", "감귤"],
    "한우": ["한우", "소고기"], "새우": ["새우"], "장어": ["장어"], "닭": ["닭"],
    "캔들": ["캔들"], "키링": ["키링"], "파우치": ["파우치"], "양말": ["양말"],
    "장갑": ["장갑"], "가위": ["가위"], "공구": ["공구"], "보풀": ["보풀"],
    "프로젝터": ["프로젝터"], "선풍기": ["선풍기"], "제습기": ["제습기"], "온풍기": ["온풍기"],
    "전기포트": ["전기포트"], "커피머신": ["커피머신"], "식기세척": ["식기세척"],
}


def family_of(name):
    for fam, kws in FAMILIES.items():
        if any(k in name for k in kws):
            return fam
    return None


def price_of(pi):
    try:
        return int(_re.sub(r"[^0-9]", "", str(products[pi]["p"])) or 0)
    except Exception:
        return 0


kit_pools = {}
for _k, _kws in KITS.items():
    _pool = []
    for _pi, _p in enumerate(products):
        if _pi in _shadow:
            continue
        if price_of(_pi) > 900000:
            continue
        _pn = _p["n"]
        if any(x in _pn for x in KIT_EXCLUDE.get(_k, [])):
            continue
        if any(match_kw(_pn, _w) for _w in _kws):
            _pool.append(_pi)
    kit_pools[_k] = _pool

usage = {pi: 0 for pi in range(len(products))}


def kits_for(name, primary_role):
    ks = [k for k in CHAMP_KITS.get(name, []) if k in kit_pools]
    if not ks:
        ks = list(ROLE_KITS.get(primary_role, ["home"]))
    out = list(ks)
    for k in KIT_FALLBACK.get(ks[0], []) + DEFAULT_FALLBACK:
        if k not in out and k in kit_pools:
            out.append(k)
    return out


def pick_for(kits, seed_idx, chosen):
    # 앞 키트부터, 아직 2번 미만 쓰인 상품이 남아 있으면 그 키트에서 고른다.
    # (같은 상품이 3곳 이상 반복되지 않도록 상한 2회)
    fams = set(family_of(products[pi]["n"]) for pi in chosen)
    for k in kits:
        pool = [pi for pi in kit_pools.get(k, []) if pi not in chosen and usage[pi] < 2]
        if not pool:
            continue
        fresh = [pi for pi in pool if family_of(products[pi]["n"]) not in fams or family_of(products[pi]["n"]) is None]
        if fresh:
            pool = fresh
        pool.sort(key=lambda pi: (usage[pi], (pi * 13 + seed_idx) % 97))
        return pool[0]
    best = None
    for rank, k in enumerate(kits):
        pool = [pi for pi in kit_pools.get(k, []) if pi not in chosen]
        if not pool:
            continue
        pool.sort(key=lambda pi: (usage[pi], (pi * 13 + seed_idx) % 97))
        cand = pool[0]
        score = usage[cand] * 100 + rank
        if best is None or score < best[0]:
            best = (score, cand)
    return best[1] if best else None


def get_shop_products(name, primary_role, seed_idx, count=3):
    """champ_kits.json 의 키트 순서대로, 아직 안 쓴 상품부터 3개 배정."""
    kits = kits_for(name, primary_role)
    chosen = []
    for _ in range(count):
        pick = pick_for(kits, seed_idx, chosen)
        if pick is None:
            break
        chosen.append(pick)
        usage[pick] += 1
    return chosen


# 특정 챔피언은 상품을 직접 지정 (이름 부분 일치로 찾는다)
PIN_NAMES = {
    "샤코": ["갸우뚱 오리 키링", "호박팥차", "발가락 수면 양말"],
    "그라가스": ["신윤복 변색 술잔", "휴휴주막 양주 잔", "다이아 언더락잔"],
    "진": ["텀스 스텐 보온도시락 4P", "아이깨끗해 핸드워시", "올챌린지 도톰한 3겹"],
    "아트록스": ["전투식량", "브리타 정수기", "아이엠듀 LED 후레쉬"],
    "나르": ["빌라르 목 어깨 베개 마사지기", "닥터웰 종아리 공기압 마사지기 발 장화 안마기 에어웨이브 DR-5180 (그레이)", "오아 슈퍼건 안마기"],
    "나피리": ["코모도 리빙박스", "아디다스 육각아령 세트", "[1+1이벤트]불스원 그라스 디퓨저"],
    "녹턴": ["나무 무드등 수유등", "아이리버 우주 무드등", "불멍 무드등 벽난로"],
    "누누와 윌럼프": ["글리너 수동 보풀제거기", "빙그레 바나나맛우유 단지 모양 키링", "헤트라스 프리미엄 대용량 디퓨저 500mlx2개"],
    "럼블": ["이지클린 주방가위", "효자 수공구세트", "풀라스 프리미엄 보풀제거기"],
    "렉사이": ["생활탐구 리빙박스", "로티캠프 쉐이드 캠핑 랜턴", "레토 경량 접이식 와이드 롱 캠핑의자"],
    "렝가": ["산로 등산양말", "폴라리스 와이드 비비큐 2단 폴딩 스툴", "아디다스 풀핑거 러닝 장갑"],
    "리 신": ["겨울장갑 방한 기모", "인버브 근육 관절 패치", "멜킨 폼롤러 EVA 91cm"],
    "문도 박사": ["풀리오 종아리 마사지기 V3", "유한양행 소형캡슐 초임계 RTG 오메가3", "닥터파이토 비건 멀티비타민"],
    "모데카이저": ["3단 접이식 토퍼 매트리스", "아이리버 전기방석", "라비노 세탁가능 온수매트 침대용 1인용 캠핑 미니싱글"],
    "벨베스": ["투뿔 숙성한우", "칵테일새우 900g", "대왕 두바이쫀득쿠키"],
    "레오나": ["세인트스코트 자외선차단 암막 우양산", "닥터지 브라이트닝 업 선 플러스", "오아 아이스볼트맥스"],
    "빅토르": ["다얼유 A104 MASTER", "켄도 가정용 수공구세트", "앤커 랩탑 파워뱅크"],
    "세라핀": ["오아 아이브릭 미니 블루투스 스피커", "아이리버 우주 무드등", "빈슨메시프 포그닝 루미페이퍼"],
}


def find_product(q):
    for _pi, _p in enumerate(products):
        if q in _p["n"]:
            return _pi
    return None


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

    if name in PIN_NAMES:
        prod_indices = []
        for q in PIN_NAMES[name]:
            pi = find_product(q)
            if pi is not None and pi not in prod_indices:
                prod_indices.append(pi)
        for pi in prod_indices:
            usage[pi] += 1
    elif name == "갱플랭크":
        citrus = [pi for pi, p in enumerate(products) if "감귤" in p["n"] or "귤" in p["n"]]
        prod_indices = citrus[:3]
        for pi in prod_indices:
            usage[pi] += 1
    else:
        prod_indices = get_shop_products(name, primary, idx, count=3)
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
    본 페이지는 <strong class="text-white">네이버 쇼핑커넥트</strong> 및 <strong class="text-white">쿠팡 파트너스</strong> 활동의 일환으로, 링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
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
    롤 현실상점 · Buying sense 특별 기획전 · 모든 상품 링크는 네이버 쇼핑커넥트·쿠팡 파트너스 제휴 링크로 연결됩니다.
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
                  ${{p.u && (p.u.indexOf('link.coupang.com') !== -1 || p.u.indexOf('coupa.ng') !== -1) ? '쿠팡에서 보기' : '네이버 쇼핑에서 보기'}} ↗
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
      if (a && a.href && (a.href.indexOf("naver.me") !== -1 || a.href.indexOf("coupa.ng") !== -1 || a.href.indexOf("link.coupang.com") !== -1)) {{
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
