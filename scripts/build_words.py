"""Quiz-Bank 의 vocab/index.json·상세 설명(.md)과 문제 파일을 묶어 words.json 을 만든다.

사용법: python3 scripts/build_words.py <Quiz-Bank 체크아웃 경로> words.json
과목별 출현 수는 문제 본문·보기(정답 앞)에서 센다. 코드 블록·인라인 코드는 빼고,
같은 문제의 한글판(*-kor.md)은 원본이 있으면 중복으로 세지 않는다.
"""
import json, re, os, sys
root = sys.argv[1]; out = sys.argv[2]
qd = os.path.join(root, 'assets/quiz-data')
cfg = json.load(open(os.path.join(qd, 'config.json')))
idx = json.load(open(os.path.join(qd, 'vocab/index.json')))
surf = {}
for w in idx:
    for s in [w['word']] + w.get('forms', []):
        s = re.sub(r'\s+', ' ', s.strip().lower())
        if s: surf.setdefault(s, w['id'])
alts = sorted(surf, key=len, reverse=True)
pat = re.compile(r'(?<![a-z0-9-])(' + '|'.join(re.escape(a) for a in alts) + r')(?:e?s)?(?![a-z0-9-])')
subs = []; freq = {w['id']: {} for w in idx}; total = 0
for c in sorted(cfg, key=lambda c: c.get('order', 0)):
    subs.append({'id': c['id'], 'name': c['name']})
    for f in c['files']:
        p = os.path.join(qd, c['id'], f['id'] + '.md')
        if not os.path.exists(p): continue
        if f['id'].endswith('-kor') and any(g['id']==f['id'][:-4] for g in c['files']): continue
        txt = open(p, encoding='utf-8').read()
        for q in re.split(r'^## 문제', txt, flags=re.M)[1:]:
            q = q.split('**정답')[0]
            q = re.sub(r'```.*?```', ' ', q, flags=re.S); q = re.sub(r'`[^`]*`', ' ', q)
            q = re.sub(r'\s+', ' ', q.lower()); total += 1
            for wid in {surf[m.group(1)] for m in pat.finditer(q)}:
                freq[wid][c['id']] = freq[wid].get(c['id'], 0) + 1
words = []
for w in idx:
    p = os.path.join(qd, 'vocab', w['id'] + '.md')
    md = open(p, encoding='utf-8').read().strip() if os.path.exists(p) else ''
    words.append({'id': w['id'], 'w': w['word'], 'p': w.get('pos', ''), 'i': w.get('ipa', ''), 'm': w['meaning'],
                  'f': w.get('forms', []), 'd': md, 'n': freq[w['id']]})
json.dump({'subjects': subs, 'questions': total, 'words': words}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(total, len(words), sum(1 for w in words if w['n']), sum(1 for w in words if w['d']))
