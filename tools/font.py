# -*- coding: utf-8 -*-
"""Build the app's own typeface, Itinemap Sans, from Barlow Semi Condensed (SIL OFL, fonts/OFL.txt).

    pip install fonttools brotli
    python tools/font.py DIR      DIR holds BarlowSemiCondensed-Medium/SemiBold/Bold.ttf from github.com/google/fonts

What changes against Barlow:
- 6% larger, so digits and Latin letters stand as tall as the Chinese characters beside them
- its regular weight is Barlow's Medium, which matches the stroke of PingFang Regular
- every digit has the same width, without a CSS switch: times and prices line up in a column
- a colon between two digits and a dash before a digit sit at the middle of the digits (07:30–21:30)
- only Latin, punctuation, currency signs and arrows are kept; Chinese comes from the system font
"""
import os, sys
from fontTools import subset
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem

FAMILY = 'Itinemap Sans'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')
SCALE = 1.06
DIGITS = 'zero one two three four five six seven eight nine'.split()
KEEP = [*range(0x20, 0x7F), *range(0xA0, 0x180), 0x218, 0x219, 0x21A, 0x21B, 0x1E9E, *range(0x1EA0, 0x1EFA),
        0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2032, 0x2033,
        *range(0x20A0, 0x20C0), 0x2122, 0x2190, 0x2191, 0x2192, 0x2193, 0x2212, 0x2248, 0x2264, 0x2265]


def variant(font, src, dst, dy, trim=0):
    """Copy glyph src to dst, moved up by dy and narrowed by trim on each side."""
    gs, pen = font.getGlyphSet(), TTGlyphPen(None)
    rec = DecomposingRecordingPen(gs)
    gs[src].draw(rec)
    rec.replay(TransformPen(pen, (1, 0, 0, 1, -trim, dy)))
    font.setGlyphOrder(font.getGlyphOrder() + [dst])
    font['glyf'][dst] = pen.glyph()
    font['hmtx'][dst] = (font['hmtx'][src][0] - 2 * trim, 0)
    font['glyf'][dst].recalcBounds(font['glyf'])
    font['hmtx'][dst] = (font['hmtx'][dst][0], font['glyf'][dst].xMin)


def middle(font, g):
    b = font['glyf'][g]
    return (b.yMin + b.yMax) / 2


def build(src, style, weight):
    f = TTFont(src)
    scale_upem(f, round(1000 * SCALE)); f['head'].unitsPerEm = 1000
    cap = f['OS/2'].sCapHeight / 2
    for t in f['cmap'].tables:
        for i, d in enumerate(DIGITS):
            if 0x30 + i in t.cmap: t.cmap[0x30 + i] = d + '.tf'
    variant(f, 'colon', 'colon.time', round(cap - middle(f, 'colon')), 45)
    variant(f, 'endash', 'endash.time', round(cap - middle(f, 'endash')))
    variant(f, 'hyphen', 'hyphen.time', round(cap - middle(f, 'hyphen')))
    addOpenTypeFeaturesFromString(f, '@d=[%s];feature calt{sub @d colon\' @d by colon.time;'
                                  'sub endash\' @d by endash.time;sub @d hyphen\' @d by hyphen.time;}calt;'
                                  % ' '.join(d + '.tf' for d in DIGITS), tables=['GSUB'])
    o = subset.Options(); o.layout_features = ['calt', 'kern', 'mark', 'mkmk']; o.hinting = False
    o.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17]
    s = subset.Subsetter(o); s.populate(unicodes=KEEP); s.subset(f)
    n = f['name']; n.names = [r for r in n.names if r.nameID in (0, 5, 13, 14)]
    for i, v in {1: FAMILY if weight in (400, 700) else f'{FAMILY} {style}', 2: style if weight in (400, 700) else 'Regular',
                 3: f'{FAMILY} {style} 1.0', 4: f'{FAMILY} {style}', 6: f'ItinemapSans-{style}', 16: FAMILY, 17: style}.items():
        n.setName(v, i, 3, 1, 0x409)
    f['OS/2'].usWeightClass = weight
    # the baseline sits where PingFang puts it, so Chinese text does not move when this face leads the stack
    f['hhea'].ascent = f['OS/2'].sTypoAscender = f['OS/2'].usWinAscent = 960
    f['hhea'].descent = f['OS/2'].sTypoDescender = -240; f['OS/2'].usWinDescent = 240
    f['hhea'].lineGap = f['OS/2'].sTypoLineGap = 0
    f.flavor = 'woff2'
    p = os.path.join(OUT, f'itinemap-sans-{weight}.woff2')
    f.save(p); print(p, os.path.getsize(p))


if __name__ == '__main__':
    for style, w in (('Medium', 400), ('SemiBold', 600), ('Bold', 700)):
        build(os.path.join(sys.argv[1], f'BarlowSemiCondensed-{style}.ttf'), 'Regular' if w == 400 else style, w)
