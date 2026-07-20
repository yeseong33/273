# frontend — Expo (React Native + Web)

단톡방 스타일 채팅 UI. 같은 화면에서 "나는 누구"를 바꿔가며 여러 참석자를 흉내 낸다.

## 실행

```bash
cd frontend
npm install
npx expo start --web     # 웹 브라우저
# npx expo start         # QR로 iOS/Android (Expo Go)
```

백엔드가 먼저 켜져 있어야 한다(`../backend`). 기본 주소는 `App.tsx`의 `API_BASE`
(`http://localhost:8000`). 실기기로 테스트할 땐 PC의 LAN IP로 바꿀 것.

## 웹 지원

`react-native-web` 으로 같은 코드가 웹에서도 돈다. RN 컴포넌트를 웹으로 변환하는
방식이라 순수 웹만의 기능(SEO 등)은 제한적이다.
