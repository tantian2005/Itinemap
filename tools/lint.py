# -*- coding: utf-8 -*-
"""Repository rules that a machine can check. CI runs this on every push and pull request.

    python tools/lint.py                 file checks
    python tools/lint.py --base REF      compare with REF (default: the merge base with origin/main, when there is one):
                                         limits only get stricter, VERSION and CACHE move together, agent commits use noreply

Each check prints what broke and how to fix it. A RATCHET number may only go down: when you remove some of
those, lower the number here in the same commit.
"""
import ast, io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAN = re.compile(r'[㐀-鿿]')
# Raw values still in the CSS from before the design tokens. New CSS uses the tokens, so these may only go down.
RATCHET = {'raw transition/animation durations': 20, 'gradients': 28, 'inset box-shadows': 21}
# Root instructions for agents. Anything a check can catch belongs in a check, not here.
AGENT_DOCS_MAX = {'AGENTS.md': 1024}

errors, warnings = [], []


def read(p): return io.open(os.path.join(ROOT, p), encoding='utf-8', newline='').read()
def git(*a): return subprocess.run(['git', *a], cwd=ROOT, check=True, text=True, capture_output=True).stdout


def css_of(html): return '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', html, re.S))


def check_css(html):
    css = css_of(html)
    for m in re.finditer(r'border-radius:\s*([^;}]+)', css):
        for v in m.group(1).replace('!important', '').split():
            if v.startswith('var(') or v in ('0', '50%', 'inherit') or v.endswith('mm'): continue
            px = re.fullmatch(r'(\d*\.?\d+)px', v)
            if px and float(px.group(1)) <= 4: continue
            line = css[:m.start()].count('\n')
            errors.append(f'CSS border-radius {m.group(1).strip()!r} (style line {line}): use --r-xs…--r-3xl or --r-pill; '
                          'only 0, 50%, inherit and ≤4px may be written directly')
    for m in re.finditer(r'font-size:\s*([^;}]+)|font:\s*(?:\d{3}\s+)?(\d*\.?\d+(?:px|r?em|%))', css):
        v = (m.group(1) or m.group(2)).replace('!important', '').strip()
        if v.startswith('var(--fs-') or v in ('inherit', '0'): continue
        if '.kdw' in css[css.rfind('\n', 0, m.start()):m.start()]: continue  # SVG clock dial, viewBox units
        line = css[:m.start()].count('\n')
        errors.append(f'CSS font size {v!r} (style line {line}): use one of the five sizes --fs-xs/s/m/l/xl '
                      '(12/14/16/20/24px); inputs on phones stay ≥16px')
    for m in re.finditer(r'([^{}]*)\{([^{}]*)\}', css):  # weights and line heights: three steps each
        if '@font-face' in m.group(1) or '.kdw' in m.group(1): continue
        line = css[:m.start(2)].count('\n')
        for w in re.findall(r'(?:font-weight:|font:)\s*(\d{3})', m.group(2)):
            if w not in ('400', '600', '700'):
                errors.append(f'CSS font weight {w} (style line {line}): use 400 text, 600 names/labels/buttons, 700 titles')
        for h in re.findall(r'(?:line-height:|font:[^;}/]*/)\s*(\d*\.\d+|\d+)(?=[\s;!]|$)', m.group(2)):
            if h not in ('1', '1.3', '1.5'):
                errors.append(f'CSS line height {h} (style line {line}): use 1 (one-line labels), 1.3 (titles, short lines) or 1.5 (text)')
    durs = [t for t in re.findall(r'(?:transition|animation)(?:-duration)?:\s*([^;}]+)', css)
            if re.search(r'(?<![\w-])\d*\.?\d+m?s\b', t) and 'var(--dur' not in t]
    counts = {'raw transition/animation durations': len(durs), 'gradients': len(re.findall(r'gradient\(', css)),
              'inset box-shadows': len(re.findall(r'box-shadow:[^;}]*inset', css))}
    for k, n in counts.items():
        if n > RATCHET[k]:
            errors.append(f'CSS {k}: {n}, limit {RATCHET[k]}. Use --dur-1/2/3 and --ease-out; floating glass is flat '
                          '(1px --lg-hair border, one --lg-tsh shadow, no gradient or inset highlight)')
        elif n < RATCHET[k]:
            warnings.append(f'CSS {k}: {n} < {RATCHET[k]}: lower RATCHET in tools/lint.py')
    if not re.search(r'@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{\s*\*\s*\{\s*transition:\s*none\s*!important;\s*'
                     r'animation:\s*none\s*!important', css):
        errors.append('the global reduced-motion rule (* {transition:none!important;animation:none!important}) is gone')


LIT = r"""(?:'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`)"""


# one word for one thing in the Chinese UI: wrong -> right
WORDS = {'币种': '货币', '点击': '点', '去掉': '移除 or 清除', '删掉': '删除', '失败': '无法…', '没能': '无法…', '读不出': '无法读取',
         '本日': '这一天', '这趟行程': '这个行程', '这份行程': '这个行程', '新增': '添加'}


def check_words(zh, en, src):
    plain = re.sub(r'\$\{[^}]*\}', '\0', zh)
    for bad, good in WORDS.items():
        if bad in plain: errors.append(f'Chinese UI text says {bad}, the app says {good}: {src[:90]}')
    if re.search(r'[㐀-鿿][A-Za-z0-9]|[A-Za-z0-9][㐀-鿿]', plain):
        errors.append(f'Chinese UI text needs a space between Han and Latin or digits: {src[:90]}')
    if re.search(r'(?<!纬度)(?<=[㐀-鿿])[,;:!?]|\.\.\.', plain):
        errors.append(f'Chinese UI text has half-width punctuation (use ，；：！？…): {src[:90]}')
    if '<' not in en and re.search(r'"|[A-Za-z]\\?\'[A-Za-z]', re.sub(r'\$\{[^}]*\}', '', en)):
        errors.append(f'English UI text has straight quotes (use “ ” ’): {src[:90]}')


def check_text(html):
    for m in re.finditer(r'\btr\(\s*(' + LIT + r')\s*,\s*(' + LIT + r')\s*\)', html):
        if HAN.search(re.sub(r'\$\{[^}]*\}', '', m.group(2))):
            errors.append(f'English UI text has Chinese in it: {m.group(0)[:90]}')
        check_words(m.group(1)[1:-1], m.group(2)[1:-1], m.group(0))
    for m in re.finditer(r'data-(?:t|th|tt|tph|tal|ttip)="([^"|]*)\|([^"]*)"', html):
        if HAN.search(m.group(2)): errors.append(f'English UI text has Chinese in it: {m.group(0)[:90]}')
        check_words(m.group(1), m.group(2), m.group(0))
    if re.search(r'type=["\']?time\b', html):
        errors.append('<input type="time"> found: times are 24-hour text fields (T24) with the tpkOpen picker on touch')


def check_js(html):
    # a second top-level declaration silently replaces the first everywhere, also for callers written for the first
    js = '\n'.join(re.findall(r'<script>(.*?)</script>', html, re.S))
    seen = {}
    for m in re.finditer(r'^(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(', js, re.M):
        n = m.group(1)
        if n in seen:
            errors.append(f'JS function {n} is declared twice (script lines {seen[n]} and {js[:m.start()].count(chr(10)) + 1}): '
                          'the later one replaces the earlier for every caller; rename one')
        else:
            seen[n] = js[:m.start()].count('\n') + 1


def check_files():
    for f in git('ls-files').split('\n'):
        if f.startswith('docs/'): errors.append(f'{f}: docs/ holds private notes and is never committed')
        if f.endswith('.pyc') or '__pycache__/' in f: errors.append(f'{f}: compiled Python is not committed')
    for f, n in AGENT_DOCS_MAX.items():
        if os.path.exists(os.path.join(ROOT, f)) and len(read(f).encode()) > n:
            errors.append(f'{f} is {len(read(f).encode())} bytes, budget {n}: turn the new rule into a check instead')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'guides.py'), '--verify'], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode: errors.append('guides: ' + (r.stderr or r.stdout).strip().split('\n')[-1])
    for line in r.stdout.split('\n'):
        if 'older than' in line or 'check again' in line: warnings.append('guides: ' + line.strip())


def limits(lint_src, tests_src):
    m = lambda pat, src: re.search(pat, src or '')
    out = {}
    for name in ('RATCHET', 'AGENT_DOCS_MAX'):
        x = m(name + r' = (\{[^}]*\})', lint_src)
        if x: out[name] = ast.literal_eval(x.group(1))
    x = m(r'const MIN_HIT = (\d+)', tests_src)
    if x: out['MIN_HIT'] = int(x.group(1))
    x = m(r'const TOUCH_KNOWN = new Set\((\[[^\]]*\])', tests_src)
    if x: out['TOUCH_KNOWN'] = set(ast.literal_eval(x.group(1)))
    return out


def check_stricter(base):
    def show(f):
        r = subprocess.run(['git', 'show', f'{base}:{f}'], cwd=ROOT, capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else ''
    old = limits(show('tools/lint.py'), show('tools/run_tests.mjs'))
    new = limits(read('tools/lint.py'), read('tools/run_tests.mjs'))
    for name in ('RATCHET', 'AGENT_DOCS_MAX'):
        for k, v in old.get(name, {}).items():
            if k not in new.get(name, {}) or new[name][k] > v:
                errors.append(f'{name}[{k!r}] went from {v} to {new.get(name, {}).get(k)}: checks may only get stricter. '
                              'Fix the code instead, or ask the user before loosening a check')
    if 'MIN_HIT' in old and new.get('MIN_HIT', 0) < old['MIN_HIT']:
        errors.append(f"MIN_HIT went down from {old['MIN_HIT']}: checks may only get stricter")
    added = new.get('TOUCH_KNOWN', set()) - old.get('TOUCH_KNOWN', set())
    if 'TOUCH_KNOWN' in old and added:
        errors.append(f'TOUCH_KNOWN gained {sorted(added)}: grow the hit area instead of listing the control')


def check_since(base):
    check_stricter(base)
    old_v = re.search(r"const VERSION='([^']*)'", git('show', f'{base}:index.html'))
    old_c = re.search(r"var CACHE = '([^']*)'", git('show', f'{base}:sw.js'))
    new_v = re.search(r"const VERSION='([^']*)'", read('index.html'))
    new_c = re.search(r"var CACHE = '([^']*)'", read('sw.js'))
    if not (new_v and new_c): errors.append('VERSION in index.html or CACHE in sw.js is missing')
    elif (old_v.group(1) != new_v.group(1)) != (old_c.group(1) != new_c.group(1)):
        errors.append('VERSION and sw.js CACHE must change together: release with python tools/release.py x.y.z')
    for line in git('log', '--format=%H%x09%ae%x09%(trailers:key=Co-Authored-By,valueonly,separator=;)',
                    f'{base}..HEAD').strip().split('\n'):
        if not line: continue
        sha, email, co = (line.split('\t') + ['', ''])[:3]
        if 'claude' in co.lower() and 'noreply' not in email:
            errors.append(f'commit {sha[:8]} by an agent uses {email}: commit with a GitHub noreply address')


def main():
    html = read('index.html')
    check_css(html); check_text(html); check_js(html); check_files()
    base = sys.argv[sys.argv.index('--base') + 1] if '--base' in sys.argv else None
    if not base:  # default: what this branch adds on top of origin/main
        r = subprocess.run(['git', 'merge-base', 'HEAD', 'origin/main'], cwd=ROOT, capture_output=True, text=True)
        base = r.stdout.strip() if r.returncode == 0 else None
    if base: check_since(base)
    for w in warnings: print('warning:', w)
    for e in errors: print('error:', e)
    print(f'{len(errors)} errors, {len(warnings)} warnings')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
