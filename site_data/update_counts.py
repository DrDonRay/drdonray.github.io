#!/usr/bin/env python3
"""Keep the hand-written count words in category descriptions in step with the real counts.

The ledes and meta/OG descriptions start with (or contain) phrases such as "Forty-seven essays and poems",
"Twenty-six poems" or "Six close, first-person ...". This script finds a spelled-out number directly
followed by "essays", "poems" or "close" and sets it to the category's actual count.
Usage: update_counts.py          rewrite the manifest (then run generate_site.py)
       update_counts.py --check  report mismatches only (exit 1 if any)
Added Nov 23, 2026."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_manifest, save_manifest

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()


def words(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else '-' + ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + ' hundred' + ('' if rest == 0 else ' and ' + words(rest))
    raise ValueError(n)


NUM = r'(?:(?:' + '|'.join(TENS[2:]) + r')(?:-(?:' + '|'.join(ONES[1:10]) + r'))?|' + '|'.join(ONES[1:]) + r'|(?:' + '|'.join(ONES[1:10]) + r') hundred(?: and [a-z-]+)?)'
PAT = re.compile(r'\b(' + NUM + r')(\s+(?:close|essays|poems)\b)', re.I)


def fix(text, n):
    def rep(mm):
        w = words(n)
        w = w[0].upper() + w[1:] if mm.group(1)[0].isupper() else w
        return w + mm.group(2)
    return PAT.sub(rep, text)


def main():
    check = '--check' in sys.argv
    m = load_manifest()
    bad = 0
    for c, cat in m['categories'].items():
        n = sum(1 for e in m['essays'].values() if c in e['memberships'])
        for k in ('lede', 'meta_description', 'og_description', 'blurb'):
            v = cat.get(k)
            if not v: continue
            new = fix(v, n)
            if new != v:
                bad += 1
                print(f'{c}.{k}: count words -> {words(n)} ({n})')
                cat[k] = new
    if check:
        sys.exit(1 if bad else 0)
    if bad:
        save_manifest(m)
    print('counts up to date' if not bad else f'updated {bad} field(s)')


if __name__ == '__main__':
    main()
