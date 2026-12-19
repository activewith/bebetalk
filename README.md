# 베베톡 (BebeTalk)

유아용 소리 놀이. 소리를 내면 풍선이 커지고, 자동차가 달리고, 강아지가 뛴다.
마이크 소리 크기만 재며, 녹음하거나 저장하지 않는다.

주소: https://bebetalk.activewith.net

## 말소리
`tools/make_tts.py`가 index.html에서 읽어 줄 말을 모아 엣지 TTS로 `audio/*.mp3`를 만든다. index.html이 바뀌면 GitHub Actions(말소리 만들기)가 자동으로 돌고, Actions 탭에서 수동 실행도 된다. mp3가 없는 말은 기기 TTS로 읽는다.
