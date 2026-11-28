# 첫 릴스 기획서 — "공부할 때 AI에게 좋은 질문을 만드는 법"

- 진행자: 가상의 한국인 성인 1명 (실존 인물·레퍼런스 인물 아님)
- 형식: 세로 9:16 · 8~10초 · 고정 카메라 · 한 컷 · 한국어 대사
- 영상 모델: Higgsfield **MAGI-2만** 사용 · 완성본 1편
- 레퍼런스: 첨부된 레퍼런스 없음. 첨부하더라도 첫 문장 구조, 화면 구도, 말의 속도만 참고하고 대사는 새로 씀

---

## 1. 대사 + 화면 행동

| 시간 | 대사 | 화면 행동 |
|---|---|---|
| 0.0–0.5초 | (숨 고르기) | 카메라를 정면으로 보고 살짝 미소. 손은 화면 밖 아래쪽 |
| 0.5–4.0초 | **"공부할 때 AI한테 이렇게 물으면, 답이 내 수준에 딱 맞게 나와요."** | 계속 카메라를 봄. 고개를 아주 조금 끄덕임 |
| 4.0–5.0초 | **"고1인데 이차함수가 헷갈려,** | **유일한 손짓**: 오른손을 가슴 높이까지 올려 검지를 한 번 세움 |
| 5.0–8.5초 | **예시 하나로 설명하고 문제 하나 내줘' — 이렇게요."** | 손을 천천히 내려 화면 밖으로. 마지막에 카메라를 보고 미소 유지 |
| 8.5–9.5초 | (정지) | 표정 유지, 컷 끝 |

- 분량: 약 59음절 → 보통 속도(초당 6.5~7음절)로 8.5~9초
- 두 번째 문장에 들어 있는 바로 써먹는 공식: **내 수준 + 헷갈리는 부분 + 원하는 형식(예시·문제)**
- 자막용 줄바꿈: ① 공부할 때 AI한테 이렇게 물으면 / 답이 내 수준에 딱 맞게 나와요 ② "고1인데 이차함수가 헷갈려, / 예시 하나로 설명하고 문제 하나 내줘"

---

## 2. 시작 사진 (Start Frame) 설정

| 항목 | 고정값 |
|---|---|
| 인물 | 20대 후반 한국인 여성, 가상 인물, 자연스러운 피부결, 옅은 메이크업 |
| 머리 | 어깨에 닿는 검은 생머리, 한쪽만 귀 뒤로 넘김, 앞머리 없음 |
| 옷 | 오트밀색 무지 라운드넥 니트, 로고·글자·액세서리 없음 (손·귀 주변 변형 줄이려고 장신구 없음) |
| 구도 | 가슴 위(바스트 숏), 눈높이 카메라, 정면 응시, 화면 중앙, 머리 위 여백 약간 |
| 방 | 차분한 공부방: 베이지 벽, 뒤로 흐릿한 원목 책장, 화분 하나. 물건 적게, 글자 보이는 물건 없음 |
| 빛 | 왼쪽 앞 창가에서 오는 부드러운 확산광이 얼굴에, 배경은 한 단계 어둡게. 강한 그림자 없음 |
| 비율 | 9:16 세로, 사진 같은 질감 |

**이미지 프롬프트 (영문, 이미지 생성기에 그대로 붙여넣기)**

```
Vertical 9:16 photorealistic portrait of a fictional Korean woman in her late 20s,
chest-up framing, eye-level camera, looking directly into the lens with a calm, friendly
slight smile, mouth closed. Shoulder-length straight black hair, one side tucked behind
the ear, no bangs. Plain oatmeal crewneck knit sweater, no logos, no text, no jewelry.
Hands out of frame. Calm, tidy study room: beige wall, softly blurred wooden bookshelf and
one small plant behind her, no readable text anywhere. Soft diffused window light from the
front-left gently lighting her face, background one stop darker, no harsh shadows.
Natural skin texture, light makeup, 50mm lens look, shallow depth of field.
```

> 이 시작 사진 한 장의 얼굴·머리·옷이 영상 전체의 기준. 영상 프롬프트에서 외모를 다시 바꾸는 표현은 쓰지 않음.

---

## 3. MAGI-2 영상 설정 (Higgsfield 웹에 넣을 값)

| 항목 | 값 |
|---|---|
| 모델 | **MAGI-2** (다른 모델로 자동 전환되지 않았는지 확인) |
| 모드 | Image to Video (시작 사진 1장 업로드) |
| 비율 | 9:16 |
| 길이 | 8~10초 사이 선택지 중 대사가 다 들어가는 길이 (10초 선택지가 있으면 10초) |
| 카메라 | Static / 고정 (줌·팬·핸드헬드 없음) |
| 컷 | 한 컷, 장면 전환 없음 |
| 생성 개수 | **1개** (배치/변형 여러 개 옵션 끄기) |
| 오디오 | 대사(음성) 생성 옵션 켜기 — **아래 주의 참고** |

**영상 프롬프트**

```
Single continuous static shot, locked-off camera at eye level, chest-up framing, 9:16.
The same woman from the start image keeps her exact face, hair and oatmeal sweater
throughout. She looks into the camera and speaks Korean at a natural, friendly pace with
accurate lip sync:
"공부할 때 AI한테 이렇게 물으면, 답이 내 수준에 딱 맞게 나와요.
 '고1인데 이차함수가 헷갈려, 예시 하나로 설명하고 문제 하나 내줘' — 이렇게요."
At the start of the second sentence she makes ONE small gesture: raises her right hand to
chest height and lifts her index finger once, then lowers the hand out of frame.
No other hand movement. Calm study room background stays the same. Soft light on her face.
No camera movement, no cuts, no text, no subtitles, no music.
```

**네거티브(입력란이 있으면)**: `camera movement, zoom, cut, extra people, extra fingers, deformed hands, face change, outfit change, text, subtitles, logo, music`

> ⚠️ 주의: 생성 전에 MAGI-2 화면에 **음성/대사(오디오) 생성 옵션**이 있는지 먼저 확인할 것.
> 오디오 옵션이 없으면 MAGI-2만으로는 한국어 대사와 입 모양 맞춤을 만들 수 없음. 그 경우 크레딧을 쓰기 전에 멈추고 다음 방법을 정하기
> (예: 무음으로 말하는 영상을 만든 뒤 따로 녹음 — 단, 입 모양은 맞지 않음).

---

## 4. 크레딧 · 승인

- 생성 버튼 옆에 표시되는 크레딧을 확인하고 적어 둠:
  - 시작 사진 1장: ____ 크레딧 (사용한 이미지 도구: ______)
  - MAGI-2 9:16 · __초 · 1편: ____ 크레딧
  - 합계 / 남은 잔액: ____ / ____
- 승인 후 **한 편만** 생성. 결과가 마음에 들지 않아도 다시 생성하기 전에 크레딧을 다시 확인하고 승인받기.

---

## 5. 완성본 검수 (끝까지 재생, 소리 켜고 2회 + 0.5배속 1회)

- [ ] 대사 두 문장이 빠지거나 바뀐 단어 없이 끝까지 다 나옴 (특히 "고1", "이차함수", "문제 하나 내줘")
- [ ] 마지막 단어가 영상 끝에서 잘리지 않음
- [ ] 입 모양이 음절과 맞음 (ㅁ·ㅂ·ㅍ에서 입술이 닫히는지: "물으면", "문제", "맞게")
- [ ] 얼굴이 처음부터 끝까지 시작 사진과 같은 사람 (눈·코·턱선 변화 없음)
- [ ] 머리 모양·니트 색과 형태 유지, 로고·글자 생기지 않음
- [ ] 손짓은 한 번뿐, 손가락 개수 정상(5개), 녹거나 늘어나는 부분 없음
- [ ] 카메라가 움직이지 않고 컷이 끊기지 않음
- [ ] 배경에 사람·물건이 새로 생기거나 사라지지 않음
- [ ] 길이 8~10초, 9:16

통과 못 한 항목은 시간(초)과 함께 기록 → 재생성 여부는 크레딧 확인 후 결정.
