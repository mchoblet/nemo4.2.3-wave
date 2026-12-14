#!/usr/bin/env python3
"""Type-check NEMO 4.2.3 sources with gfortran -fsyntax-only, in module-dependency order.

Not a build: nothing is linked or run. Every file of src/OCE (+ ext/IOIPSL) is preprocessed with the
cpp keys of the reference configuration and checked against the .mod files of the modules it USEs,
so a wrong name, type, rank or argument in a changed file is reported as a compiler error.
NetCDF and MPI come from tools/stubs/ (permissive stand-ins: netcdf_stub.F90, mpi_stub.F90, mpif.h),
XIOS and OASIS are off (no key_xios, no key_oasis3). Used by tools/check.sh; see README.md "Checking a change".

Modes
  default : repository src/ as it is in the working tree (the upstream form of the patches)
  --bs    : as makenemo with a configuration's MY_SRC: every file of --mysrc-full (a full MY_SRC copy, see README)
            replaces the src/ file of the same name, and the repository's mysrc/ files replace those.
"""
import argparse, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RE_MOD = re.compile(r'^\s*module\s+(?!procedure\b)(\w+)\s*(?:!.*)?$', re.I)
RE_USE = re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::)?\s*(\w+)', re.I)


def scan(path):
    mods, uses = set(), set()
    with open(path, errors='replace') as f:
        for line in f:
            m = RE_MOD.match(line)
            if m:
                mods.add(m.group(1).lower()); continue
            u = RE_USE.match(line)
            if u:
                uses.add(u.group(1).lower())
    return mods, uses - mods


def collect(args):
    files = {}
    def add(path):
        files[os.path.basename(path).lower()] = path
    add(os.path.join(ROOT, 'tools', 'stubs', 'netcdf_stub.F90'))
    add(os.path.join(ROOT, 'tools', 'stubs', 'mpi_stub.F90'))
    for top in [os.path.join(ROOT, 'ext', 'IOIPSL', 'src'), os.path.join(ROOT, 'src', 'OCE')]:
        for d, _, fs in os.walk(top):
            for f in fs:
                if f.endswith(('.F90', '.f90')):
                    add(os.path.join(d, f))
    overlay = []
    if args.bs:      # as makenemo: every MY_SRC file replaces the src file of the same name; mysrc/ (repo) last
        if not os.path.isdir(args.mysrc_full):
            sys.exit(f'--bs needs a full MY_SRC copy in {args.mysrc_full} (see README.md, "Checking a change")')
        for top in [args.mysrc_full, os.path.join(ROOT, 'mysrc')]:
            for d, _, fs in os.walk(top):
                for f in fs:
                    if f.endswith('.F90'):
                        add(os.path.join(d, f))
                        if top != args.mysrc_full:
                            overlay.append(os.path.join(d, f))
    return files, overlay


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('targets', nargs='*', help='files to report on (default: all)')
    ap.add_argument('--bs', action='store_true', help='overlay mysrc/ files')
    ap.add_argument('--mysrc-full', default=os.path.expanduser('~/.cache/nemo4.2.3_wave/MY_SRC'),
                    help='full MY_SRC copy providing extra modules in --bs mode')
    ap.add_argument('--keys', default='key_qco', help='cpp keys (reference without key_xios)')
    ap.add_argument('-j', type=int, default=os.cpu_count() or 4)
    ap.add_argument('-v', action='store_true', help='print errors of every failing file')
    args = ap.parse_args()

    files, overlay = collect(args)
    info = {k: scan(p) for k, p in files.items()}
    provider = {}
    for k, (mods, _) in info.items():
        for m in mods:
            provider.setdefault(m, k)
    # dependency levels (unknown modules such as xios, mod_oasis, agrif are ignored: their USE sits in #if blocks)
    deps = {k: {provider[u] for u in info[k][1] if u in provider and provider[u] != k} for k in files}
    level, todo = {}, set(files)
    while todo:
        ready = {k for k in todo if all(d in level for d in deps[k])}
        if not ready:          # cycle through inactive #if branches: break it
            ready = {min(todo, key=lambda k: sum(d not in level for d in deps[k]))}
        lv = 1 + max([level[d] for k in ready for d in deps[k] if d in level] or [-1])
        for k in ready:
            level[k] = max(lv, 1 + max([level[d] for d in deps[k] if d in level] or [-1]))
        todo -= ready

    incdirs = sorted({os.path.dirname(p) for p in files.values()})
    keys = ['-D' + k for k in args.keys.split()]
    modd = tempfile.mkdtemp(prefix='nemo_fsyntax_')
    base = ['gfortran', '-cpp', '-fsyntax-only', '-ffree-line-length-none', '-fdefault-real-8', '-fcray-pointer', '-fallow-argument-mismatch',
            '-w', '-J', modd, '-I', modd] + keys + sum([['-I', d] for d in incdirs], [])
    results = {}

    def run(k):
        r = subprocess.run(base + [files[k]], capture_output=True, text=True)
        return k, r.returncode, r.stderr

    for lv in sorted(set(level.values())):
        batch = [k for k in files if level[k] == lv]
        with ThreadPoolExecutor(args.j) as ex:
            for k, rc, err in ex.map(run, batch):
                results[k] = (rc, err)

    failed = sorted(k for k, (rc, _) in results.items() if rc)
    # a file whose only error is a missing .mod of a failing dependency is not itself wrong: label it SKIP
    cascade = {k for k in failed if 'Cannot open module file' in results[k][1]
               and any(d in failed for d in deps[k])}
    root = [k for k in failed if k not in cascade]
    targets = [os.path.basename(t).lower() for t in args.targets] or (sorted(files) if args.v else root)
    rel = lambda p: os.path.relpath(p, ROOT)
    print(f'checked {len(results)} files, keys: {args.keys}, mode: {"bs (mysrc overlay)" if args.bs else "src"}')
    for p in overlay:
        print(f'  overlay: {rel(p)}')
    for k in targets:
        if k not in results:
            print(f'  ?? {k}: not found'); continue
        rc, err = results[k]
        tag = 'ok  ' if not rc else ('SKIP' if k in cascade else 'FAIL')
        print(f'  {tag} {rel(files[k])}' + ('  (not checked: a module it uses failed)' if tag == 'SKIP' else ''))
        if tag == 'FAIL':
            print('\n'.join('       ' + l for l in err.strip().splitlines()[:40]))
    others = [k for k in root if k not in targets]
    if others:
        print(f'  other failing files ({len(others)}): ' + ', '.join(rel(files[k]) for k in others))
    if cascade:
        print(f'  {len(cascade)} more files not checked because a module they use failed')
    print('RESULT:', 'FAIL' if failed else f'OK (all {len(results)} files type-check)')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
