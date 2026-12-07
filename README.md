# QUIZBANK-Word

[Quiz-Bank](https://github.com/swpark3179/Quiz-Bank) 문제에 나오는 영어 단어로 만든 웹 단어장입니다.

**바로 쓰기:** https://sapock.github.io/QUIZBANK-Word/

- **사전**: 단어·뜻 검색, 과목/품사 필터, 많이 나온 순·ABC 순 정렬, 발음 듣기, 과목별 출현 수, 문제 속 예문과 상세 설명
- **플래시카드**: 아직 외우지 않은 단어를 섞어서 보여 줍니다. `스페이스` 뜻 보기, `→` 알아요, `←` 다시 볼래요
- 외운 단어는 브라우저(localStorage)에 저장됩니다.

## 파일

| 파일 | 설명 |
|------|------|
| `index.html` | 단어장 앱 (의존성 없는 단일 페이지) |
| `words.json` | 단어 데이터: 1,294개 단어, 상세 설명 965개, 과목 4개, 문제 1,064개 기준 출현 수 |
| `scripts/build_words.py` | Quiz-Bank 체크아웃에서 `words.json` 을 다시 만드는 스크립트 |

## 실행

`words.json` 을 `fetch` 로 읽으므로 로컬 서버로 엽니다.

```bash
python3 -m http.server 8000
# http://localhost:8000
```

## 배포 (GitHub Pages)

`main` 에 푸시하면 `.github/workflows/pages.yml` 이 `index.html` 과 `words.json` 만 GitHub Pages 로 배포합니다.
처음 한 번만 저장소 **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 바꿔 주세요.
수동으로 다시 배포하려면 **Actions → Deploy to GitHub Pages → Run workflow** 를 누릅니다.

## 데이터 갱신

Quiz-Bank 의 `assets/quiz-data/vocab/index.json` 과 `vocab/{id}.md`, 그리고 `config.json` 에 등록된 문제 파일을 읽습니다.

```bash
git clone --depth 1 https://github.com/swpark3179/Quiz-Bank.git ../Quiz-Bank
python3 scripts/build_words.py ../Quiz-Bank words.json
```

`words.json` 의 단어 필드: `w` 표제어, `p` 품사, `i` 발음 기호, `m` 한 줄 뜻, `f` 변화형, `d` 상세 설명(Markdown), `n` 과목별 출현 문제 수.
