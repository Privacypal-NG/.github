#!/usr/bin/env python3
"""Draw profile/banner.svg: Pal files six kinds of records, then clicks shut.

Usage: python3 tools/banner.py FOLDER_WITH_POPPINS_WOFF2_FILES

The folder is files/ from the @fontsource/poppins npm package. Words are drawn
as shapes so the banner looks the same everywhere. Needs fonttools and brotli.
"""
import pathlib
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

W, H = 1000, 380
GREEN, DARK, GOLD, LINE = "#1c3f3a", "#122b27", "#f0b429", "#2e5a53"
PAPER, INK, MUTED, PALE = "#fbfaf5", "#12201a", "#5b6b63", "#c8d4ce"
OK = "#1f8a5b"

DRAWERS = [
    ("Records", "NDPA s.25"), ("Impact assessments", "NDPA s.28"),
    ("Breach log", "NDPA s.40"), ("Data requests", "NDPA ss.34–38"),
    ("Deadlines", "GAID Arts. 10, 13"), ("Website security", "NDPA s.39"),
]

CYCLE, FIRST, STEP = 18.0, 1.0, 2.2       # seconds: whole loop, first drawer, time per drawer
DONE = FIRST + STEP * len(DRAWERS)        # when everything is filed
RESET = CYCLE - 0.9

FONTS = {}


def words(text, x, y, size, fill, weight=600, track=0.0):
    font = FONTS[weight]
    glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    out = []
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(glyphs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        glyphs[name].draw(TransformPen(pen, Transform(scale, 0, 0, -scale, x, y)))
        out.append(pen.getCommands())
        x += glyphs[name].width * scale + track
    return '<path d="%s" fill="%s"/>' % ("".join(out), fill), x


def put(out, *args, **kw):
    shape, end = words(*args, **kw)
    out.append(shape)
    return end


def rect(x, y, w, h, fill, rx=0, extra=""):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" %s/>' % (x, y, w, h, rx, fill, extra)


def pc(seconds):
    return "%.2f%%" % (100 * seconds / CYCLE)


def main():
    folder = pathlib.Path(sys.argv[1])
    for weight in (500, 600, 700):
        FONTS[weight] = TTFont(folder / ("poppins-latin-%d-normal.woff2" % weight))

    css, s = [], []

    # background with the brand's pills and arches
    s.append(rect(0, 0, W, H, DARK))
    s += [rect(300, -18, 170, 46, "#ffffff", 23, 'opacity=".05"'), rect(-40, 346, 170, 50, GOLD, 25, 'opacity=".12"'),
          rect(880, 348, 190, 50, "#ffffff", 25, 'opacity=".05"')]
    s.append('<path d="M392 372v-22a24 24 0 0 1 48 0v22" fill="none" stroke="%s" stroke-opacity=".22" stroke-width="10" '
             'stroke-linecap="round"/>' % GOLD)

    # words on the left
    s.append('<g transform="translate(48 44) scale(.4)">%s</g>' % lock(tile=True))
    end = put(s, "PrivacyPal", 108, 77, 23, "#ffffff", weight=700)
    s.append(rect(end + 9, 59, 33, 22, GOLD, 5))
    put(s, "NG", end + 15.5, 75, 12.5, DARK, weight=700)
    for k, line in enumerate(("Your NDPA", "compliance, kept", "in one place.")):
        put(s, line, 48, 152 + k * 47, 40, "#ffffff", weight=700, track=-0.5)
    put(s, "NDPA compliance, made friendly", 49, 296, 17, GOLD)
    put(s, "privacypal.com.ng", 49, 326, 15, PALE, weight=500)

    # cabinet
    cx, cy, dw, dh, gap = 592, 40, 174, 86, 8
    cw, ch = dw * 2 + gap * 3, dh * 3 + gap * 4
    s += [rect(cx + 14, cy + ch, 22, 14, "#0c1f1c", 3), rect(cx + cw - 36, cy + ch, 22, 14, "#0c1f1c", 3),
          rect(cx, cy, cw, ch, GREEN, 14, 'stroke="%s" stroke-width="2"' % LINE)]

    for k, (name, law) in enumerate(DRAWERS):
        x = cx + gap + (k % 2) * (dw + gap)
        y = cy + gap + (k // 2) * (dh + gap)
        t = FIRST + STEP * k
        # the inside, seen when the drawer is pulled out
        s.append(rect(x, y, dw, dh, "#0c1f1c", 9))
        s += [rect(x + 16, y + 7, dw - 32, 30, "#d8d2bd", 4), rect(x + 12, y + 12, dw - 24, 30, "#ece7d6", 4),
              rect(x + 24 + (k % 3) * 34, y + 6, 34, 10, GOLD, 3)]
        front = [rect(x, y, dw, dh, PAPER, 9)]
        put(front, name, x + 13, y + 29, 14, INK)
        put(front, law, x + 13, y + 47, 10.5, MUTED, weight=500)
        front.append(rect(x + dw / 2 - 24, y + 60, 48, 8, GREEN, 4))
        front.append('<g class="k%d"><circle cx="%g" cy="%g" r="10.5" fill="%s"/><path d="M%g %gl3.4 3.6 6.4-7" fill="none" '
                     'stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>'
                     % (k, x + dw - 20, y + 64, OK, x + dw - 25, y + 64.4))
        css.append(".d%d{animation:d%d %gs ease-in-out infinite}" % (k, k, CYCLE))
        css.append("@keyframes d%d{0%%,%s{transform:none}%s,%s{transform:translateY(17px)}%s,100%%{transform:none}}"
                   % (k, pc(t), pc(t + 0.45), pc(t + 1.35), pc(t + 1.75)))
        css.append(".k%d{animation:k%d %gs ease-out infinite;transform-origin:%gpx %gpx}" % (k, k, CYCLE, x + dw - 20, y + 64))
        css.append("@keyframes k%d{0%%,%s{transform:scale(0)}%s{transform:scale(1.25)}%s,%s{transform:scale(1)}%s,100%%{transform:scale(0)}}"
                   % (k, pc(t + 1.7), pc(t + 1.95), pc(t + 2.1), pc(RESET), pc(RESET + 0.3)))

        sx, sy = 500, 190
        tx, ty = x + dw / 2 - 16 - sx, y + 4 - sy
        # the sheet that Pal sends into it, hidden by the drawer front as it drops in
        s.append('<g class="p%d" opacity="0">%s%s%s%s</g>' % (
            k, rect(sx, sy, 32, 40, "#ffffff", 4), rect(sx + 6, sy + 8, 20, 4, GOLD, 2),
            rect(sx + 6, sy + 17, 20, 3, "#b9c5bf", 1.5), rect(sx + 6, sy + 24, 14, 3, "#b9c5bf", 1.5)))
        s.append('<clipPath id="c%d">%s</clipPath><g clip-path="url(#c%d)"><g class="d%d">%s</g></g>'
                 % (k, rect(x, y, dw, dh, "#000", 9), k, k, "".join(front)))
        css.append(".p%d{animation:p%d %gs linear infinite;transform-box:fill-box;transform-origin:50%% 50%%}" % (k, k, CYCLE))
        css.append("@keyframes p%d{0%%,%s{opacity:0;transform:translate(0,0) scale(.4)}%s{opacity:1;transform:translate(0,-26px) scale(1)}"
                   "%s{opacity:1;transform:translate(%gpx,%gpx) rotate(9deg)}%s{opacity:1;transform:translate(%gpx,%gpx) rotate(0)}"
                   "%s,100%%{opacity:0;transform:translate(%gpx,%gpx) scale(.9)}}"
                   % (k, pc(t), pc(t + 0.3), pc(t + 0.75), tx * 0.55, min(ty * 0.55 - 52, ty - 30), pc(t + 1.15), tx, ty,
                      pc(t + 1.35), tx, ty + 30))

    # Pal, standing beside the cabinet
    s.append('<ellipse class="sh" cx="516" cy="335" rx="50" ry="7" fill="#0a1a17"/>')
    s.append('<g class="pal"><g transform="translate(422 166) scale(1.56)">%s</g></g>' % lock(tile=False))

    css += [
        ".pal{animation:pal %gs ease-in-out infinite;transform-origin:516px 334px}" % CYCLE,
        "@keyframes pal{%s}" % hops(),
        ".sh{animation:sh %gs ease-in-out infinite;transform-origin:516px 335px}" % CYCLE,
        "@keyframes sh{0%%,%s,%s,100%%{transform:none}%s{transform:scale(.7)}}" % (pc(DONE + 0.55), pc(DONE + 1.15), pc(DONE + 0.85)),
        # open while there is filing to do, clicks shut when it is all in
        ".lk{animation:lk %gs ease-in-out infinite}" % CYCLE,
        "@keyframes lk{0%%,%s{transform:none}%s,%s{transform:translateY(-8px)}%s{transform:translateY(1.5px)}%s,100%%{transform:none}}"
        % (pc(0.2), pc(0.6), pc(DONE + 0.1), pc(DONE + 0.35), pc(DONE + 0.5)),
        ".ey{animation:ey 4.5s linear infinite;transform-origin:60px 69px}",
        "@keyframes ey{0%,94%,100%{transform:none}97%{transform:scaleY(.1)}}",
        ".lo{animation:lo %gs ease-in-out infinite}" % CYCLE,
        "@keyframes lo{0%%,%s{transform:none}%s,%s{transform:translateX(3.5px)}%s,100%%{transform:none}}"
        % (pc(0.6), pc(0.9), pc(DONE - 0.1), pc(DONE + 0.2)),
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}",
    ]

    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-labelledby="t d">'
           '<title id="t">PrivacyPal NG: your NDPA compliance, kept in one place</title>'
           '<desc id="d">A smiling gold padlock files documents into a cabinet with six drawers: records, impact assessments, breach log, '
           'data requests, deadlines and website security.</desc><style>%s</style>'
           '<defs><clipPath id="c"><rect width="%d" height="%d" rx="18"/></clipPath></defs><g clip-path="url(#c)">%s</g></svg>\n'
           % (W, H, W, H, "".join(css), W, H, "\n".join(s)))
    out = pathlib.Path(__file__).resolve().parent.parent / "profile" / "banner.svg"
    out.write_text(svg, encoding="utf-8")
    print("wrote", out, len(svg))


def hops():
    """A small lean for each sheet, then one happy jump."""
    frames = ["0%,100%{transform:none}"]
    for k in range(len(DRAWERS)):
        t = FIRST + STEP * k
        frames.append("%s{transform:none}%s{transform:scale(1.04,.95)}%s{transform:scale(.98,1.03)}%s{transform:none}"
                      % (pc(t - 0.25), pc(t), pc(t + 0.25), pc(t + 0.5)))
    t = DONE + 0.5
    frames.append("%s{transform:scale(1.07,.9)}%s{transform:translateY(-26px)}%s{transform:scale(1.06,.93)}%s{transform:none}"
                  % (pc(t), pc(t + 0.35), pc(t + 0.7), pc(t + 1.0)))
    return "".join(frames)


def lock(tile):
    """The brand mark, with its parts grouped so they can move."""
    shape = ""
    if tile:
        shape += '<rect x="4" y="4" width="112" height="112" rx="28" fill="%s" stroke="%s" stroke-width="2"/>' % (GREEN, LINE)
    moving = ("", "", "") if tile else (' class="lk"', ' class="lo"', ' class="ey"')
    return shape + (
        '<path%s d="M44 %dV42a16 16 0 0 1 32 0V54" fill="none" stroke="%s" stroke-width="9" stroke-linecap="round"/>'
        '<rect x="28" y="50" width="64" height="48" rx="14" fill="%s"/><g%s><g%s><circle cx="50" cy="69" r="4.5" fill="%s"/>'
        '<circle cx="70" cy="69" r="4.5" fill="%s"/></g><path d="M49 80Q60 89 71 80" fill="none" stroke="%s" stroke-width="4.5" '
        'stroke-linecap="round"/></g>' % (moving[0], 54, GOLD, GOLD, moving[1], moving[2], GREEN, GREEN, GREEN))


if __name__ == "__main__":
    main()
