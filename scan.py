"""Incrementally inspect a local course mirror. Never publish scan output."""
import collections
import concurrent.futures
import json
from pathlib import Path
import re
import subprocess
import sys
from glossary import read_terms


def extract(path):
    try:
        text = subprocess.check_output(['pdftotext', str(path), '-'],
                                       stderr=subprocess.DEVNULL, timeout=100).decode()
    except (subprocess.SubprocessError, OSError, UnicodeError):
        return None
    return collections.Counter(re.findall(r'\b[A-ZÄÖÜ][a-zA-ZäöüÄÖÜß-]{3,}', text.replace('-\n', '')))


def scan(root, state):
    if not root.is_dir():
        raise SystemExit('Course mirror unavailable')
    state.mkdir(parents=True, exist_ok=True)
    cache = state / 'cache.json'
    old = json.loads(cache.read_text()) if cache.exists() else {}
    new, jobs = {}, {}
    for pdf in sorted(root.rglob('*.pdf')):
        rel = pdf.relative_to(root)
        if rel.parts[0].startswith(('00', '99')) or any(x.startswith('99_') for x in rel.parts):
            continue
        stat = pdf.stat()
        key = str(rel)
        stamp = [stat.st_size, stat.st_mtime_ns]
        if old.get(key, {}).get('stamp') == stamp:
            new[key] = old[key]
        else:
            jobs[key] = stamp
    if not jobs and not new:
        raise SystemExit('No current PDFs. Kept previous scan.')
    failed, delta = [], collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for key, counts in zip(jobs, pool.map(extract, [root / k for k in jobs])):
            if not counts:
                failed.append(key)
                if key in old:
                    new[key] = old[key]
                continue
            delta.update(counts)
            new[key] = dict(stamp=jobs[key], counts=counts)
    if not new or len(new) < 0.9 * len(old):
        raise SystemExit('Incomplete mirror. Kept previous scan.')
    total = collections.Counter()
    for item in new.values():
        total.update(item['counts'])
    known = {form.lower() for w, (_, _, _, forms, _) in read_terms().items() for form in forms | {w}}
    for name, counter in [('candidates', total), ('changed', delta)]:
        (state / (name + '.tsv')).write_text(''.join(
            f'{word}\t{n}\n' for word, n in counter.most_common() if word.lower() not in known))
    (state / 'failed.json').write_text(json.dumps(failed, ensure_ascii=False))
    (state / 'counts').write_text(''.join(json.dumps([k.split('/')[0], v['counts']]) + '\n'
                                          for k, v in new.items()))
    tmp = cache.with_suffix('.tmp')
    tmp.write_text(json.dumps(new))
    tmp.replace(cache)
    print(f'{len(new)} usable, {len(jobs)-len(failed)} rescanned, {len(failed)} unreadable or empty')


if __name__ == '__main__':
    scan(Path(sys.argv[1]), Path(sys.argv[2]))
