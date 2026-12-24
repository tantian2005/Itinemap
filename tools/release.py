# -*- coding: utf-8 -*-
"""Release Itinemap in one step.

    python tools/release.py 0.4.3            bump, commit, tag, push, then wait until the live site shows it
    python tools/release.py 0.4.3 --no-push  bump, commit and tag only

It runs tools/lint.py and tools/run_tests.mjs (both must pass), raises VERSION in index.html and CACHE in sw.js
together, commits every change as "Itinemap <version>" and tags it v<version>.
"""
import io, os, re, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://tantian2005.github.io/Itinemap/'
TRAILER = 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'


def git(*a, capture=False):
    r = subprocess.run(['git', *a], cwd=ROOT, check=True, text=True, capture_output=capture)
    return r.stdout.strip() if capture else ''


def sub(path, pattern, repl):
    p = os.path.join(ROOT, path)
    s = io.open(p, encoding='utf-8', newline='').read()
    s2, n = re.subn(pattern, repl, s, count=1)
    if n != 1: sys.exit(f'{path}: pattern not found: {pattern}')
    io.open(p, 'w', encoding='utf-8', newline='').write(s2)
    return re.search(pattern, s).group(0)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 1 or not re.fullmatch(r'\d+\.\d+\.\d+', args[0]): sys.exit(__doc__)
    v, push = args[0], '--no-push' not in sys.argv
    if git('tag', '-l', f'v{v}', capture=True): sys.exit(f'v{v} already exists')
    if git('rev-parse', '--abbrev-ref', 'HEAD', capture=True) != 'main': sys.exit('not on main')

    # lint checks the author of agent commits only once the release commit exists, so check it before making one
    if 'noreply' not in git('var', 'GIT_AUTHOR_IDENT', capture=True):
        sys.exit('commit with a GitHub noreply address: set GIT_AUTHOR_EMAIL and GIT_COMMITTER_EMAIL')

    for cmd in ([sys.executable, os.path.join(ROOT, 'tools', 'lint.py')], ['node', os.path.join(ROOT, 'tools', 'run_tests.mjs')]):
        if subprocess.run(cmd, cwd=ROOT).returncode: sys.exit('checks failed: not releasing')
    old = sub('index.html', r"const VERSION='[^']*';", f"const VERSION='{v}';")
    cache = re.search(r"itinera-v(\d+)", io.open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read())
    sub('sw.js', r"var CACHE = 'itinera-v\d+';", f"var CACHE = 'itinera-v{int(cache.group(1)) + 1}';")
    print(f'{old}  ->  {v};  cache itinera-v{cache.group(1)} -> v{int(cache.group(1)) + 1}')

    git('add', '-A')
    print(git('status', '--short', capture=True))
    git('commit', '-q', '-m', f'Itinemap {v}\n\n{TRAILER}')
    git('tag', f'v{v}')
    if not push:
        print('committed and tagged; not pushed'); return
    git('push', '-q', 'origin', 'main', f'v{v}')
    print('pushed; waiting for GitHub Pages…')
    for _ in range(40):
        try:
            html = urllib.request.urlopen(f'{SITE}index.html?t={time.time()}', timeout=20).read().decode('utf-8')
            if f"const VERSION='{v}';" in html: print(f'live: {v}'); return
        except Exception as e:
            print('  ', e)
        time.sleep(15)
    sys.exit('not live after 10 minutes; check the Pages build')


if __name__ == '__main__':
    main()
