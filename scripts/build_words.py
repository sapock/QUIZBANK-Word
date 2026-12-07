"""Quiz-Bank 의 vocab/index.json·상세 설명(.md)과 문제 파일을 묶어 words.json·questions.json 을 만든다.

사용법: python3 scripts/build_words.py <Quiz-Bank 체크아웃 경로> [출력 폴더, 기본 .]
문제는 Quiz-Bank 앱 파서(lib/parser/quizParser.ts)와 같은 규칙으로 읽는다.
단어 출현은 문제 본문·보기에서 센다. 코드 블록·인라인 코드와 snake_case 이름 속 단어는 빼고,
같은 문제의 한글판(*-kor.md)은 원본이 있으면 중복으로 세지 않는다.
"""
import json, os, re, sys

root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else '.'
qd = os.path.join(root, 'assets/quiz-data')
cfg = json.load(open(os.path.join(qd, 'config.json'), encoding='utf-8'))
idx = json.load(open(os.path.join(qd, 'vocab/index.json'), encoding='utf-8'))

SYM = {c: i for i, c in enumerate('①②③④⑤⑥⑦⑧')}


def sym_index(s):
    s = re.sub(r'[.)]$', '', s).strip()
    if s in SYM: return SYM[s]
    if s.isdigit(): return int(s) - 1
    if re.fullmatch(r'[A-Za-z]', s): return ord(s.upper()) - 65
    return -1


def strip_bold(t):
    return re.sub(r'\*\*(.+?)\*\*', r'\1', t).strip()


def parse(md):
    """quizParser.ts 와 같은 규칙: ## 문제 N / ### 본문 / 보기 표(볼드=정답) / **정답** / **해설:**"""
    qs = []
    for block in re.split(r'(?=^## 문제\s+\d+)', md, flags=re.M):
        if not block.strip(): continue
        state, num, q, choices, ans, body, expl = 'header', 0, '', [], -1, [], []
        body_closed = in_fence = False
        for line in block.split('\n'):
            t = line.strip()
            fence = t.startswith('```') or t.startswith('~~~')
            was = in_fence
            if fence: in_fence = not in_fence
            fenced = fence or was
            if not fenced and t == '---': break
            if state == 'header':
                m = re.match(r'## 문제\s+(\d+)', t)
                if m: num, state = int(m.group(1)), 'question'
            elif state == 'question':
                if re.match(r'#{2,4}', t): q, state = strip_bold(re.sub(r'^#{2,4}\s*', '', t)), 'choices'
            elif state == 'choices':
                if not body_closed and (fenced or not t.startswith('|')) and (fenced or not re.match(r'\*\*정답[:：]', t)):
                    body.append(line); continue
                if fenced: continue
                body_closed = True
                if re.fullmatch(r'\|[\s\-|]+\|', t): continue
                if t.startswith('|'):
                    cells = [c.strip() for c in t.split('|') if c.strip()]
                    if cells:
                        lab = strip_bold(cells[0])
                        m = re.match(r'([①-⑧]|\d+[.)]?|[A-Za-z][.)])', lab)
                        if m and sym_index(m.group(1)) >= 0:
                            i = sym_index(m.group(1))
                            choices.append(lab[len(m.group(1)):].strip())
                            if '**' in cells[0]: ans = i
                if re.match(r'\*\*정답[:：]', t):
                    m = re.search(r'([①-⑧]|\d+[.)]?|[A-Za-z][.)]?)', t)
                    if m: ans = sym_index(m.group(1))
                    state = 'explanation'
            elif state == 'explanation':
                if not fenced and (re.match(r'\*\*해설[:：]?\*\*', t) or re.match(r'해설[:：]', t)):
                    inline = re.sub(r'^해설[:：]\s*', '', re.sub(r'^\*\*해설[:：]?\*\*[:：]?\s*', '', t))
                    if inline: expl.append(inline)
                else:
                    expl.append(line)
        if num > 0 and q and choices and ans >= 0:
            qs.append({'n': num, 'q': q, 'b': '\n'.join(body).strip(), 'c': choices, 'a': ans, 'e': '\n'.join(expl).strip()})
    return qs


surf = {}
for w in idx:
    for s in [w['word']] + w.get('forms', []):
        s = re.sub(r'\s+', ' ', s.strip().lower())
        if s: surf.setdefault(s, w['id'])
alts = sorted(surf, key=len, reverse=True)
pat = re.compile(r'(?<![a-z0-9_-])(' + '|'.join(re.escape(a) for a in alts) + r')(?:e?s)?(?![a-z0-9_-])')

subjects, files, questions = [], [], []
refs = {w['id']: [] for w in idx}
for c in sorted(cfg, key=lambda c: c.get('order', 0)):
    subjects.append({'id': c['id'], 'name': c['name']})
    for f in sorted(c['files'], key=lambda f: f.get('order', 0)):
        p = os.path.join(qd, c['id'], f['id'] + '.md')
        if not os.path.exists(p): continue
        if f['id'].endswith('-kor') and any(g['id'] == f['id'][:-4] for g in c['files']): continue
        fi = len(files)
        files.append({'s': c['id'], 'id': f['id'], 'name': f['name']})
        for q in parse(open(p, encoding='utf-8').read()):
            text = ' '.join([q['q'], q['b']] + q['c'])
            text = re.sub(r'```.*?```', ' ', text, flags=re.S)
            text = re.sub(r'\s+', ' ', re.sub(r'`[^`]*`', ' ', text).lower())
            qi = len(questions)
            questions.append([fi, q['n'], q['q'], q['b'], q['c'], q['a'], q['e']])
            for wid in sorted({surf[m.group(1)] for m in pat.finditer(text)}):
                refs[wid].append(qi)

words = []
for w in idx:
    p = os.path.join(qd, 'vocab', w['id'] + '.md')
    md = open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''
    n = {}
    for qi in refs[w['id']]:
        s = files[questions[qi][0]]['s']
        n[s] = n.get(s, 0) + 1
    words.append({'id': w['id'], 'w': w['word'], 'p': w.get('pos', ''), 'i': w.get('ipa', ''), 'm': w['meaning'],
                  'f': w.get('forms', []), 'd': md, 'n': n, 'q': refs[w['id']]})

dump = lambda name, data: json.dump(data, open(os.path.join(out, name), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
dump('words.json', {'subjects': subjects, 'questions': len(questions), 'words': words})
dump('questions.json', {'files': files, 'questions': questions})
print(f'questions {len(questions)}, words {len(words)}, words in questions {sum(1 for w in words if w["q"])}, details {sum(1 for w in words if w["d"])}')
