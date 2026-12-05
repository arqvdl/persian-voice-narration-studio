#!/usr/bin/env python3
"""Generate couplets 2..7 of the poem, one POST each, same params as the test."""
import json, subprocess, sys, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
lines = open('poem.txt', encoding='utf-8').read().strip().split('\n')
couplets = [lines[i:i+2] for i in range(0, len(lines), 2)]
for idx in range(1, len(couplets)):
    out = f'part{idx+1}.wav'
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print(f'skip {out} (exists)', flush=True)
        continue
    req = {"model": "omnivoice", "voice": "demo0001",
           "input": "\n".join(couplets[idx]), "language": "fa",
           "response_format": "wav"}
    json.dump(req, open(f'req{idx+1}.json', 'w'), ensure_ascii=False)
    print(f'generating couplet {idx+1} ...', flush=True)
    r = subprocess.run(['curl', '-s', '-m', '1800', '-X', 'POST',
                        'http://127.0.0.1:3900/v1/audio/speech',
                        '-H', 'Content-Type: application/json',
                        '--data-binary', f'@req{idx+1}.json',
                        '-o', out, '-w', '%{http_code} %{time_total}'],
                       capture_output=True, text=True)
    print(f'couplet {idx+1}: HTTP/time={r.stdout} size={os.path.getsize(out) if os.path.exists(out) else 0}', flush=True)
    if r.stdout[:3] != '200':
        print('STDERR:', r.stderr[:300], flush=True)
print('ALL DONE', flush=True)
