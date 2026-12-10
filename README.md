# QUIZBANK-Word

[Quiz-Bank](https://github.com/swpark3179/Quiz-Bank) 문제에 나오는 영어 단어로 만든 웹 단어장입니다.

**바로 쓰기:** https://sapock.github.io/QUIZBANK-Word/

- **사전**: 단어·뜻 검색, 과목/시험 영역/품사 필터, 정렬(선택한 과목·영역에서 많이 나온 순 / 전체 시험에서 많이 나온 순 / ABC 순), 발음 듣기, 과목별 출현 수, 문제 속 예문과 상세 설명
- **이 단어가 나온 문제**: 단어 카드에서 그 단어가 나온 문제를 골라 직접 풀고 정답·해설을 봅니다. 문제 속 해당 단어는 형광펜으로 표시됩니다. 과목 필터를 고르면 그 과목 문제만 나옵니다.
- **발음 듣기**: [Free Dictionary API](https://dictionaryapi.dev/) 의 실제 녹음을 먼저 재생하고, 녹음이 없는 단어(구·약어 등)는 기기의 영어 음성(TTS)으로 읽습니다. 기기에 영어 음성이 없으면 화면에 안내가 뜹니다.
- **시험 영역**: 과목을 고르면 영역 선택이 나옵니다. CCAR-F·CCDV-F 는 해설의 `출제 영역: Dn`·`레슨 n.m` 태그로 D1~D8 영역을 나누고, 태그가 없는 문제는 파일(챕터) 단위로 묶습니다.
- **플래시카드**: 아직 외우지 않은 단어를 섞어서 보여 줍니다(선택한 과목·영역 기준). 카드를 누르면 뜻이 나오고, 휴대폰에서는 버튼이 카드 오른쪽에 세로로 놓입니다. `스페이스` 뜻 보기·가리기, `→` 알아요, `←` 다시 볼래요
- **중요 표시**: 다시 볼 단어를 사전 목록 각 줄의 `☆`, 단어 카드나 플래시카드의 `☆ 중요` 버튼(단축키 `S`)으로 표시합니다. 목록 줄의 `○` 를 누르면 외웠어요로 표시되어, 카드를 열지 않고 여러 단어를 빠르게 표시할 수 있습니다. 사전에서 `★ 중요만` 이나 단어 카드 아래 `☆ 중요 단어만 보기` 로 걸러 이전/다음으로 넘겨 보고, 플래시카드에서 `★ 중요만` 을 켜면 중요 단어만 돌립니다(외운 단어도 포함).
- 외운 단어와 중요 표시는 그 브라우저(localStorage)에만 저장됩니다. 다른 브라우저·기기로 옮기려면 **백업** 버튼에서 내보내기(복사·파일 저장) 후, 옮길 곳에서 가져오기(붙여 넣기·파일 고르기)로 **합치기** 또는 **바꾸기** 합니다. 단어를 쉼표·줄바꿈으로 나열해 붙여 넣어도 됩니다.

## 파일

| 파일 | 설명 |
|------|------|
| `index.html` | 단어장 앱 (의존성 없는 단일 페이지) |
| `words.json` | 단어 데이터: 1,294개 단어, 상세 설명 965개, 과목 4개, 단어별로 나온 문제 번호 |
| `questions.json` | 문제 1,064개 (본문·보기·정답·해설). 단어 카드를 처음 열 때 불러옵니다 |
| `scripts/build_words.py` | Quiz-Bank 체크아웃에서 `words.json` 을 다시 만드는 스크립트 |

## 실행

`words.json` 을 `fetch` 로 읽으므로 로컬 서버로 엽니다.

```bash
python3 -m http.server 8000
# http://localhost:8000
```

## 배포 (GitHub Pages)

`main` 에 푸시하면 `.github/workflows/pages.yml` 이 `index.html`·`words.json`·`questions.json` 만 GitHub Pages 로 배포합니다.
처음 한 번만 저장소 **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 바꿔 주세요.
수동으로 다시 배포하려면 **Actions → Deploy to GitHub Pages → Run workflow** 를 누릅니다.

## 데이터 갱신

Quiz-Bank 의 `assets/quiz-data/vocab/index.json` 과 `vocab/{id}.md`, 그리고 `config.json` 에 등록된 문제 파일을 읽습니다.

```bash
git clone --depth 1 https://github.com/swpark3179/Quiz-Bank.git ../Quiz-Bank
python3 scripts/build_words.py ../Quiz-Bank .   # words.json·questions.json 을 만든다
```

`words.json` 의 단어 필드: `w` 표제어, `p` 품사, `i` 발음 기호, `m` 한 줄 뜻, `f` 변화형, `d` 상세 설명(Markdown), `n` 과목별 출현 문제 수, `a` 시험 영역(`areas` 번호)별 출현 문제 수, `q` 나온 문제의 `questions.json` 번호.
