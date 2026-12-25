# Writing DNA — App Store 출시 체크리스트

## 현재 상태 (2026-12-25)
- Expo SDK 58 프로젝트: `work/writing-dna-app/`
- iOS 번들 확인: `npx expo export --platform ios` → 성공 (1.8MB)
- 아이콘 1024×1024, 스플래시, 스크린샷 3장(1290×2796) 준비 완료
- 번들 ID: `com.sweetcucumber.writingdna` (원하면 바꿀 수 있음)
- 앱 이름: `Writing DNA` · 버전 1.0.0 (build 1)

## 아직 안 된 것 (돈/계정 필요)
1. **Apple Developer Program 가입 — 연 $99 (한국 ₩129,000)**
   - https://developer.apple.com/programs/enroll/ (개인)
   - 신분증·결제수단 필요, 보통 1~2일 안에 승인
2. Expo 계정 로그인 (`eas login`) 후 EAS 빌드
   - `npm i -g eas-cli`
   - `eas build -p ios --profile production`
   - `eas submit -p ios --latest`
   - Mac 없이 클라우드 빌드 가능 (EAS 무료 티어로 월 몇 회)
3. App Store Connect 앱 등록 + 스크린샷·설명·개인정보 입력
4. **심사용 데모**: 심사관은 제미나이 키가 없으므로 키 없이도 분석·뼈대 생성이 동작하는지 확인
   - 심사 노트에 "무료 Gemini API 키를 넣으면 완성 글이 나옵니다. 키 없이도 분석과 뼈대 글쓰기가 됩니다"라고 적기

## App Store Connect 메타데이터 초안
- 앱 이름: `Writing DNA` (30자 이내)
- 부제(30자): `내 말투로 대신 써 주는 글쓰기`
- 카테고리: 생산성 · 가격: 무료 (앱 내 구입 없음)
- 키워드: `글쓰기,문체,블로그,스레드,글쓰기앱,AI,자소서,일기`
- 설명:
  > 내가 쓴 글 한 편을 붙여넣으면 문체 유형, 문장 길이, 종결어미, 이모지 습관, 해시태그 버릇을 분석해 ‘Writing DNA’ 카드로 보여 줍니다. 주제만 적으면 그 말투 그대로 블로그 글과 스레드 글을 써 줍니다. 분석은 전부 기기 안에서만 하고, 글 생성은 본인이 가진 무료 Gemini API 키로만 전송됩니다.
- 개인정보 처리방침 URL: https://sweet-cucumber.github.io/shoping-connect/writing-dna/privacy.html
- App Privacy: **Data Not Collected** (개발자 서버 없음 · 분석은 기기 내 · 키/글은 기기 저장 · 글 생성 시 사용자 본인 키로 Google API에 직접 전송)
- 연령 등급: 4+
- 스크린샷(6.7"): `store-shot-1.png` · `store-shot-2.png` · `store-shot-3.png`

## 심사 대응 메모
- 4.2(최소 기능): 네이티브 UI, 문체 분석, 카드/지문 그래픽, 클립보드·공유·글꼴 설정 → 웹뷰 아님
- 사용자 입력 글을 AI에 보내는 점은 앱 안에 고지(키는 기기에만 저장, 서버 없음)
- 감정·성격 진단 주장 금지 — "창작용 문체 분석"으로만 표현
