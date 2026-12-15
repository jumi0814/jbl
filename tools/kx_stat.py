import json, os, time, glob, sys, collections
B = '/root/.claude/projects/-home-user-jbl/a0af02c5-0dbc-52ee-b82b-13be879fb1dd/subagents/workflows/'
RUNS = {'A': 'wf_cd560c34-70c', 'B': 'wf_6ad6bc0a-457', 'C': 'wf_42928083-69a'}   # 12-15 세 줄기(args = guide/handoff/wf4q/kx_args_1215<A/B/C>.json)
tot = [0, 0, 0]
for g, rid in RUNS.items():
    D = B + rid; st = {}
    for l in open(D + '/journal.jsonl', encoding='utf-8'):
        j = json.loads(l)
        if j['type'] == 'started': st[j['key']] = [j['label'], None]
        elif j['type'] == 'result': st[j['key']][1] = j.get('result')
    args = json.load(open(f'/home/user/jbl/guide/handoff/wf4q/kx_args_1215{g}.json'))
    lab = {lb: r for lb, r in st.values()}
    bysid = collections.defaultdict(list)
    for u in args['units']:
        name = f"{u['sid']}:{'+'.join(u['keys'])}"; n = len(u.get('chunks') or [1])
        want = [f"{p}:{name}" + (f"#{i + 1}" if n > 1 else '') for p in 'XV' for i in range(n)]
        s = ''.join(('✓' if lab.get(w) else ('…' if w in lab else '·')) for w in want)
        bad = [w for w in want if isinstance(lab.get(w), dict) and not lab[w].get('done')]
        bysid[u['sid']].append((name, s, all(lab.get(w) for w in want), bad)); tot[2] += len(want)
    for sid, L in bysid.items():
        print(g, sid, 'DONE' if all(x[2] for x in L) else '    ', ' | '.join(f"{n.split(':')[1]} {s}" + (' ✗done=false' if b else '') for n, s, d, b in L))
    tot[0] += sum(1 for lb, r in st.values() if r is not None); tot[1] += len(st)
    fs = glob.glob(D + '/agent-*.jsonl')
    print(f'  [{g}] 끝 {sum(1 for lb, r in st.values() if r is not None)} · 시작 {len(st)} · 최근 담당 파일 {round((time.time() - max(os.path.getmtime(x) for x in fs)) / 60, 1) if fs else "-"}분 전')
    if '-v' in sys.argv:
        for lb, r in st.values():
            if r is not None: print('   ==', lb, (r.get('summary') if isinstance(r, dict) else str(r))[:int(sys.argv[sys.argv.index('-v') + 1]) if len(sys.argv) > sys.argv.index('-v') + 1 else 300].replace('\n', ' / '))
print('전체 끝', tot[0], '/ 시작', tot[1], '/', tot[2])
