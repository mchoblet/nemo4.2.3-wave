#!/usr/bin/env python3
"""Turn a git diff of src/ (and cfgs/) into side-by-side LaTeX code boxes: NEMO 4.2.3 left, patched right.

The boxes are always generated from the real diff, never typed by hand.
  tools/diff2tex.py W17                 pending change (HEAD vs working tree)  -> doc/generated/W17.tex
  tools/diff2tex.py W17 --rev <commit>  a committed item (<commit>^ vs <commit>)
  tools/diff2tex.py W17fu --left 'after W17'   a follow-up: label the left side with the earlier state
Lines: changed lines shaded (red left, green right); changed characters inside a changed line in bold.
Common indentation of a chunk is removed and long lines are wrapped (continuation marked with a hook).
"""
import argparse, difflib, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDTH = 54          # characters per side: scriptsize mono in a column of half the box width (doc/preamble.tex)
CONTEXT = 3


def git(*a):
    return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True, check=True).stdout


def tex(s):
    out = []
    for c in s:
        out.append({'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '$': r'\$', '&': r'\&', '#': r'\#',
                    '^': r'\^{}', '_': r'\_', '%': r'\%', '~': r'\textasciitilde{}', ' ': '~',
                    "'": r'\textquotesingle{}', '`': r'\textasciigrave{}', '-': '-{}', '<': r'\textless{}',
                    '>': r'\textgreater{}', '"': r'\textquotedbl{}'}.get(c, c))
    return ''.join(out)


def comment_start(line):
    q = None
    for i, c in enumerate(line):
        if q:
            if c == q: q = None
        elif c in '\'"': q = c
        elif c == '!': return i
    return len(line)


def render(line, marks):
    """line -> list of wrapped LaTeX segments; marks = set of char indices to emphasise."""
    cs = comment_start(line)
    segs, i = [], 0
    while True:
        w = WIDTH if i == 0 else WIDTH - 2      # room for the continuation hook
        chunk = line[i:i + w]
        parts, cur, cur_style = [], '', None
        for j, c in enumerate(chunk):
            k = i + j
            style = ('b' if k in marks else '') + ('c' if k >= cs else '')
            if style != cur_style and cur:
                parts.append((cur_style, cur)); cur = ''
            cur_style = style; cur += c
        if cur: parts.append((cur_style, cur))
        s = ''
        for st, txt in parts:
            t = tex(txt)
            if 'c' in st: t = r'\textcolor{cmt}{' + t + '}'
            if 'b' in st: t = r'\textbf{\textcolor{chg}{' + t + '}}'
            s += t
        segs.append(s)
        i += w
        if i >= len(line): break
    return segs or ['']


def char_marks(a, b):
    ma, mb = set(), set()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal':
            ma.update(range(i1, i2)); mb.update(range(j1, j2))
    return ma, mb


def chunks(diff):
    files, cur = [], None
    for l in diff.splitlines():
        if l.startswith('diff --git'):
            cur = {'path': l.split(' b/')[-1], 'chunks': []}; files.append(cur)
        elif l.startswith('@@'):
            m = re.match(r'@@ -(\d+)(?:,\d+)? \+(\d+)', l)
            cur['chunks'].append({'a0': int(m.group(1)), 'b0': int(m.group(2)), 'lines': []})
        elif cur and cur['chunks'] and l[:1] in (' ', '-', '+') and not l.startswith(('---', '+++')):
            cur['chunks'][-1]['lines'].append((l[0], l[1:]))
        elif cur and cur['chunks'] and l == '':
            cur['chunks'][-1]['lines'].append((' ', ''))
    return files


def rows(h):
    """Align a unified chunk into (left, right) rows; each side (lineno|None, text|None, kind)."""
    out, a, b, i, L = [], h['a0'], h['b0'], 0, h['lines']
    while i < len(L):
        if L[i][0] == ' ':
            out.append(((a, L[i][1], ' '), (b, L[i][1], ' '))); a += 1; b += 1; i += 1; continue
        dels, adds = [], []
        while i < len(L) and L[i][0] == '-': dels.append(L[i][1]); i += 1
        while i < len(L) and L[i][0] == '+': adds.append(L[i][1]); i += 1
        # pair each removed line with the most similar added line (order kept); the rest stand alone
        pairs, j0 = [], 0
        for d in dels:
            best, bj = 0.5, None
            for j in range(j0, len(adds)):
                r = difflib.SequenceMatcher(None, d.strip(), adds[j].strip(), autojunk=False).ratio()
                if r > best: best, bj = r, j
            pairs.append(bj)
            if bj is not None: j0 = bj + 1
        j = 0
        for k, d in enumerate(dels):
            while pairs[k] is not None and j < pairs[k]:          # added lines before the partner
                out.append(((None, None, '-'), (b, adds[j], '+'))); b += 1; j += 1
            if pairs[k] is None:
                out.append(((a, d, '-'), (None, None, '+'))); a += 1
            else:
                out.append(((a, d, '-'), (b, adds[j], '+'))); a += 1; b += 1; j += 1
        while j < len(adds):
            out.append(((None, None, '-'), (b, adds[j], '+'))); b += 1; j += 1
    return out


def box(path, h, n, ntot, left='NEMO 4.2.3'):
    R = rows(h)
    texts = [t for row in R for (_, t, _) in row if t and t.strip()]
    indent = min((len(t) - len(t.lstrip(' ')) for t in texts), default=0)
    a_lines = [l for (l, t, _), _r in R if l]
    b_lines = [l for _l, (l, t, _) in R if l]
    rng = lambda v: f'{min(v)}--{max(v)}' if v else '--'
    body = []
    for (la, ta, ka), (lb, tb, kb) in R:
        ma = mb = set()
        if ka == '-' and ta is not None and tb is not None:
            ma, mb = char_marks(ta[indent:], tb[indent:])
        sa = render(ta[indent:], ma) if ta is not None else ['']
        sb = render(tb[indent:], mb) if tb is not None else ['']
        for k in range(max(len(sa), len(sb))):
            ca = 'old' if (ka == '-' and ta is not None) else ('pad' if ta is None else None)
            cb = 'new' if (kb == '+' and tb is not None) else ('pad' if tb is None else None)
            na = str(la) if (k == 0 and la) else ''
            nb = str(lb) if (k == 0 and lb) else ''
            ta_s = (r'$\hookrightarrow$' if k and k < len(sa) else '') + (sa[k] if k < len(sa) else '')
            tb_s = (r'$\hookrightarrow$' if k and k < len(sb) else '') + (sb[k] if k < len(sb) else '')
            cell = lambda c: (r'\cellcolor{' + c + '}') if c else ''
            num = lambda x: r'\lno{' + x + '}'
            body.append(f'{cell(ca)}{num(na)}{ta_s} & {cell(cb)}{num(nb)}{tb_s} \\\\')
    title = tex(path) + (f' \\hfill chunk {n}/{ntot}' if ntot > 1 else '')
    return '\n'.join([
        r'\begin{codebox}{' + title + '}',
        r'\begin{tabular}{@{}p{\cw}@{\hspace{3pt}}|@{\hspace{3pt}}p{\cw}@{}}',
        r'\textbf{' + left + r'}, l.\,' + rng(a_lines) + r' & \textbf{patched}, l.\,' + rng(b_lines) + r' \\[1pt]',
        *body,
        r'\end{tabular}',
        r'\end{codebox}', ''])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id'); ap.add_argument('--rev'); ap.add_argument('paths', nargs='*')
    ap.add_argument('--left', default='NEMO 4.2.3', help='label of the left side (e.g. "after E02" for a follow-up)')
    a = ap.parse_args()
    paths = a.paths or ['src', 'cfgs']
    rng = [f'{a.rev}^', a.rev] if a.rev else ['HEAD']
    d = git('diff', f'-U{CONTEXT}', '--no-color', *rng, '--', *paths)
    if not d.strip():
        sys.exit('no difference in ' + ' '.join(paths))
    out = [f'% generated by tools/diff2tex.py {a.id} ({" ".join(rng)}) -- do not edit']
    for f in chunks(d):
        for n, h in enumerate(f['chunks'], 1):
            out.append(box(f['path'], h, n, len(f['chunks']), left=a.left))
    os.makedirs(os.path.join(ROOT, 'doc', 'generated'), exist_ok=True)
    p = os.path.join(ROOT, 'doc', 'generated', f'{a.id}.tex')
    open(p, 'w').write('\n'.join(out))
    print('wrote', os.path.relpath(p, ROOT))


if __name__ == '__main__':
    main()
