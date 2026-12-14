"""Check named text contrasts in the TryHardToxin documentation palette."""
# SPDX-License-Identifier: MIT
import argparse
import json
from pathlib import Path
import re

HEX = re.compile(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?')


def luminance(value):
    if value == 'white':
        value = '#fff'
    if not HEX.fullmatch(value):
        raise ValueError("only simple hex colors and white are supported")
    c = value[1:]
    if len(c) == 3:
        c = ''.join(x * 2 for x in c)
    channels = [int(c[i:i+2],16)/255 for i in (0,2,4)]
    rgb = [n/12.92 if n <= .04045 else ((n+.055)/1.055)**2.4 for n in channels]
    return sum(a*b for a,b in zip(rgb,(.2126,.7152,.0722)))


def ratio(a,b):
    x,y = sorted((luminance(a),luminance(b)))
    return (y+.05)/(x+.05)


def inspect(html):
    match = re.search(r'<style>(.*?)</style>',html,re.S)
    if not match:
        raise ValueError('inline documentation stylesheet missing')
    css = match[1].split('@media',1)[0]
    styles = {}
    for selector, props in re.findall(r'([^{}]+)\{([^{}]*)\}',css):
        key = selector.strip()
        if key in styles:
            raise ValueError('duplicate palette selector')
        styles[key] = dict(p.split(':',1) for p in props.split(';') if ':' in p)
    pairs = [('body text','body','body'),('page links','a','body'),
             ('header text','header','header'),('header label','small','header'),
             ('header button','header a','header a'),('panel text','body','.panel'),
             ('panel numeral','.num','.panel'),('code sample','pre','pre'),
             ('status label','.status','body'),('skip link','a','.skip')]
    result = []
    for name, text, back in pairs:
        value = ratio(styles[text]['color'], styles[back]['background'])
        result.append({'pair':name,'ratio':round(value,4),'pass':value >= 4.5})
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('html',type=Path)
    a=p.parse_args()
    try:
        with a.html.open('rb') as f:
            raw=f.read(131073)
        if len(raw)>131072:
            raise ValueError('HTML exceeds size limit')
        result=inspect(raw.decode())
    except (OSError,KeyError,ValueError) as exc:
        p.exit(2,f'Could not inspect fixed documentation palette: {exc}\n')
    print(json.dumps(result,indent=2))
    return int(not all(r['pass'] for r in result))


if __name__=='__main__':
    raise SystemExit(main())
