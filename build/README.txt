라이프리스트 만들기
실행: python3 build/build.py          (페이지, 사이트맵)
      node build/og.js                (공유 이미지와 앱 아이콘, 제목을 바꿨을 때만. Playwright 필요)

고칠 곳
- 항목 120개: build/content/items1~3.txt   한 줄 형식: 종류|비용(만 원)|주제|함께할 사람|언제까지|제목|난이도
  제목이 = 이면 base.json의 예전 제목을 씁니다. w 이유, h 순서, c 주의, a 지났다면, n 이어지는 항목, s 출처
- 자세한 항목 24개: details.txt   글 15편: guides1~2.txt   시기 소개: stages.txt   출처: src.txt
- 여러 삶의 길: paths.txt   묶음: packs.txt   시기별 질문: stagefaq.txt   안내 페이지: build/pages.py
- 화면과 기능: build/static/   확인 날짜: build.py 위쪽 DATE, DATEK

주의
- 바깥의 HTML과 assets의 css, js를 직접 고치면 다음에 만들 때 사라집니다.
- 항목의 순서를 바꾸거나 중간에 끼워 넣지 마세요. 이용자가 담은 목록이 순서 번호(teen-fading-0)로 저장되어 있습니다. 새 항목은 f+ 또는 p+로 그 시기의 맨 뒤에 넣으세요.
- 글꼴은 assets/fonts에 있습니다 (Pretendard, SIL Open Font License).
