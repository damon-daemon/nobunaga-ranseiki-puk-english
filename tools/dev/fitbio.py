#!/usr/bin/env python3
"""Bios that overflow their box (GitHub #17): list them, and check a batch of rewrites.

  fitbio.py list A B > todo.txt   entries A..B-1 whose English wraps past the box, as a tl batch
                                  (each with a '# N lines' comment)
  fitbio.py check batch.txt       wrap every entry of a batch with the box rules; exit 1 if any
                                  is still too long or does not parse (then fix and re-run)

Uses tl.py's own measuring/wrapping, so 'check' clean == no 'lines >' warning after apply.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tl  # noqa: E402

BLOCK = 'message'
_BOX = []


def box():
    if not _BOX:
        _BOX.append(tl.Box(BLOCK))
    return _BOX[0]


def fit(e, src):
    """-> (lines, max_lines, error) for English src as unit 0 of entry e."""
    toks, spans = tl.units_of(BLOCK, e)
    a, z = spans[0]
    try:
        en = tl.english_bytes(src, tl.unit_bytes(toks, a, z))
    except ValueError as x:
        return None, None, str(x)
    errs, warns, et = tl.check_unit(toks[a:z], en)
    if et is None or errs:
        return None, None, '; '.join(errs) or 'does not parse'
    width, max_lines, _ = box().limits(toks[a:z], e)
    return tl.wrap(BLOCK, et, width), max_lines, None


def cmd_list(a, b):
    tls = tl.load_tl(BLOCK)
    n = 0
    for e in range(a, b):
        src = tls.get(str(e))
        if not src or src.strip() == '=':
            continue
        lines, mx, err = fit(e, src)
        if err or len(lines) <= mx:
            continue
        print('@%d\n# %d lines, max %d\n%s' % (e, len(lines), mx, src))
        n += 1
    print('# %d entries' % n, file=sys.stderr)


def cmd_check(path):
    bad = 0
    new = tl.parse_tl(path)
    for k, src in new.items():
        if not k.isdigit():
            print('@%s: only whole-entry keys are checked here' % k)
            continue
        lines, mx, err = fit(int(k), src)
        if err:
            print('@%s ERROR %s' % (k, err)); bad += 1
        elif len(lines) > mx:
            print('@%s TOO LONG: %d lines > %d; last line: %s' % (
                k, len(lines), mx, b''.join(t for _, t in lines[-1]).decode('latin-1')))
            bad += 1
    print('%d entries, %d to fix' % (len(new), bad))
    return bad == 0


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'list':
        cmd_list(int(sys.argv[2]), int(sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == 'check':
        sys.exit(0 if cmd_check(sys.argv[2]) else 1)
    else:
        sys.exit(__doc__)
