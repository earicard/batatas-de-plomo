#!/usr/bin/env python3
"""Reproducible engineering checkpoint export (HQ Sync V5.5 item 6).

  python3 tools/release/make_checkpoint.py tools/release/checkpoints/P12.json

The JSON spec lists, per export folder, the repository files or globs to copy, plus the README source. The tool:
- copies files from the git tree (it refuses files with uncommitted changes, so the export always matches a commit);
- writes MANIFEST.sha256 (sha256 + size of every file) and BUILD_INFO.json (git commit, spec, tool version);
- packs a deterministic ZIP: sorted entries, fixed timestamps (the commit time), fixed permissions. The same commit + spec
  therefore produce a byte-identical ZIP, whose sha256 is printed and stored next to it as <zip>.sha256.
"""
import fnmatch, glob, hashlib, json, os, subprocess, sys, zipfile, datetime

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOL_VERSION = 1


def git(*a): return subprocess.run(['git'] + list(a), cwd=R, capture_output=True, text=True, check=True).stdout.strip()


def sha(b): return hashlib.sha256(b).hexdigest()


def main(spec_path):
    spec = json.load(open(spec_path, encoding='utf-8'))
    commit = git('rev-parse', 'HEAD'); ctime = int(git('show', '-s', '--format=%ct', 'HEAD'))
    dirty = set(git('status', '--porcelain').splitlines())
    dirty_paths = {l[3:] for l in dirty}
    root = spec['name']; files = {}   # arcname -> repo path
    for folder, patterns in spec['folders'].items():
        for pat in patterns:
            src, _, rename = pat.partition(' -> ')
            hits = sorted(glob.glob(os.path.join(R, src), recursive=True)) if any(ch in src for ch in '*?[') else [os.path.join(R, src)]
            if not hits or not all(os.path.isfile(h) for h in hits): sys.exit(f'ERROR {src}: no such file(s)')
            for h in hits:
                rel = os.path.relpath(h, R)
                if rel in dirty_paths: sys.exit(f'ERROR {rel} has uncommitted changes: commit first so the export matches {commit[:7]}')
                arc = (f'{root}/' if folder == '.' else f'{root}/{folder}/') + (rename if rename else os.path.basename(h))
                if arc in files: sys.exit(f'ERROR duplicate entry {arc}')
                files[arc] = h
    blobs = {a: open(p, 'rb').read() for a, p in files.items()}
    info = {'name': root, 'git_commit': commit, 'commit_time_utc': datetime.datetime.utcfromtimestamp(ctime).isoformat() + 'Z', 'spec': os.path.relpath(spec_path, R), 'tool_version': TOOL_VERSION,
            'files': len(blobs) + 2}
    blobs[f'{root}/BUILD_INFO.json'] = (json.dumps(info, indent=1) + '\n').encode()
    blobs[f'{root}/MANIFEST.sha256'] = ''.join(f'{sha(b)}  {len(b):>10}  {a[len(root) + 1:]}\n' for a, b in sorted(blobs.items()) if not a.endswith('MANIFEST.sha256')).encode()
    out = os.path.join(R, spec['output']); os.makedirs(os.path.dirname(out), exist_ok=True)
    dt = datetime.datetime.utcfromtimestamp(ctime).timetuple()[:6]
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for a in sorted(blobs):
            zi = zipfile.ZipInfo(a, date_time=dt); zi.external_attr = 0o644 << 16; zi.compress_type = zipfile.ZIP_DEFLATED; zi.create_system = 3
            z.writestr(zi, blobs[a])
    h = sha(open(out, 'rb').read()); open(out + '.sha256', 'w').write(f'{h}  {os.path.basename(out)}\n')
    print(f'{out}  {os.path.getsize(out)} bytes  {len(blobs)} entries  sha256 {h}  (commit {commit[:7]})')


if __name__ == '__main__':
    main(sys.argv[1])
