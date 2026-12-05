"""Setzt in Teilen hochgeladene Diagnosen (…ktd.gz.part1of3 …) wieder zu einer .ktd.gz zusammen (seit v5.93).

Aufruf: python3 merge_parts.py [DIAG-ORDNER]   (Standard: /home/claude/klavier-diagnose/diag)
Die Teile bleiben liegen; die zusammengesetzte Datei wird nur angelegt, wenn alle Teile da sind.
"""
import glob, os, re, sys

d = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/klavier-diagnose/diag'
groups = {}
for p in glob.glob(os.path.join(d, '*.ktd.gz.part*of*')):
    m = re.match(r'(.*\.ktd\.gz)\.part(\d+)of(\d+)$', p)
    if m:
        groups.setdefault((m.group(1), int(m.group(3))), {})[int(m.group(2))] = p
for (base, n), parts in sorted(groups.items()):
    if os.path.exists(base):
        continue
    if len(parts) != n:
        print('unvollständig', os.path.basename(base), sorted(parts), 'von', n)
        continue
    with open(base, 'wb') as out:
        for i in range(1, n + 1):
            out.write(open(parts[i], 'rb').read())
    print('zusammengesetzt', os.path.basename(base), n, 'Teile')
