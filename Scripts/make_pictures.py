"""Draws the icons, the logo and the shared surface texture. Needs NumPy and Pillow.

  python Scripts/make_pictures.py

Writes SourceArt/UI/*.png and SourceArt/Materials/*.png. Everything is computed here, so there is nothing to license
except the fonts. Import the files again in Unreal after changing them. Sounds are made by Scripts/audio/.
"""
import sys
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def star_points(cx, cy, outer, inner, turn=-90):
    return [(cx + (outer if i % 2 == 0 else inner) * math.cos(math.radians(turn + i * 36)),
             cy + (outer if i % 2 == 0 else inner) * math.sin(math.radians(turn + i * 36))) for i in range(10)]


def icon(name, draw_shape, fill, shine=None, size=128):
    """Draws a white mask four times larger, then adds the dark outline that all icons share."""
    big = size * 4
    mask = Image.new("L", (big, big), 0)
    draw_shape(ImageDraw.Draw(mask), big)
    mask = mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: 255 if v > 127 else 0)   # rounds the corners
    outline = mask.filter(ImageFilter.MaxFilter(33))
    out = Image.new("RGBA", (big, big), (27, 33, 48, 0))
    out.paste((27, 33, 48, 255), mask=outline)
    out.paste(fill + (255,), mask=mask)
    if shine:
        gloss = Image.new("L", (big, big), 0)
        shine(ImageDraw.Draw(gloss), big)
        gloss = Image.composite(gloss, Image.new("L", (big, big), 0), mask)
        out.paste((255, 255, 255, 255), mask=gloss.point(lambda v: v * 150 // 255))
    path = ROOT / "SourceArt" / "UI" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.resize((size, size), Image.LANCZOS).save(path)


def icons():
    icon("T_UI_Star", lambda d, s: d.polygon(star_points(s / 2, s * .53, s * .42, s * .22), fill=255), (255, 200, 40),
         lambda d, s: d.ellipse((s * .33, s * .28, s * .47, s * .42), fill=255))

    def drop(d, s):
        d.ellipse((s * .22, s * .38, s * .78, s * .92), fill=255)
        d.polygon([(s * .5, s * .06), (s * .245, s * .56), (s * .755, s * .56)], fill=255)
    icon("T_UI_Water", drop, (46, 168, 255), lambda d, s: d.ellipse((s * .32, s * .55, s * .43, s * .74), fill=255))

    def wrench(d, s):
        # A spanner from lower left to upper right
        d.line([(s * .24, s * .76), (s * .66, s * .34)], fill=255, width=int(s * .17))
        d.ellipse((s * .13, s * .65, s * .35, s * .87), fill=255)
        d.ellipse((s * .48, s * .08, s * .92, s * .52), fill=255)
        d.polygon([(s * .70, s * .30), (s * .80, s * .02), (s * .99, s * .20)], fill=0)
    icon("T_UI_Health", wrench, (40, 205, 180), lambda d, s: d.ellipse((s * .52, s * .16, s * .62, s * .27), fill=255))

    def pause(d, s):
        d.rounded_rectangle((s * .22, s * .18, s * .42, s * .82), s * .06, fill=255)
        d.rounded_rectangle((s * .58, s * .18, s * .78, s * .82), s * .06, fill=255)
    icon("T_UI_Pause", pause, (255, 244, 220))


    YELLOW, PAPER, TEAL, ORANGE, RED, BLUE = (255, 200, 40), (255, 244, 220), (40, 205, 180), (242, 113, 28), (232, 65, 60), (46, 168, 255)
    line = lambda d, s, points, width, fill=255: (d.line([(s * x, s * y) for x, y in points], fill=fill, width=int(s * width), joint="curve"),
                                                 [d.ellipse((s * (x - width / 2), s * (y - width / 2), s * (x + width / 2), s * (y + width / 2)), fill=fill) for x, y in points])
    shape = lambda *points: lambda d, s: d.polygon([(s * x, s * y) for x, y in points], fill=255)
    box = lambda d, s, a, b, c, e, r=.05, fill=255: d.rounded_rectangle((s * a, s * b, s * c, s * e), s * r, fill=fill)
    ring = lambda d, s, x, y, r, width, start=0, end=360: d.arc((s * (x - r), s * (y - r), s * (x + r), s * (y + r)), start, end, fill=255, width=int(s * width))

    def crown(d, s):
        shape((.1, .3), (.32, .52), (.5, .14), (.68, .52), (.9, .3), (.82, .84), (.18, .84))(d, s)
        for x, y in ((.1, .28), (.5, .15), (.9, .28)):
            d.ellipse((s * (x - .07), s * (y - .07), s * (x + .07), s * (y + .07)), fill=255)
    icon("T_UI_Crown", crown, YELLOW, lambda d, s: d.line([(s * .24, s * .74), (s * .76, s * .74)], fill=255, width=int(s * .05)))

    def lock(d, s):
        ring(d, s, .5, .36, .23, .1, 180, 360)
        box(d, s, .27, .34, .37, .5, .01), box(d, s, .63, .34, .73, .5, .01), box(d, s, .16, .44, .84, .9, .08)
        d.ellipse((s * .43, s * .56, s * .57, s * .7), fill=0), box(d, s, .465, .64, .535, .8, .02, 0)
    icon("T_UI_Lock", lock, PAPER)
    icon("T_UI_Check", lambda d, s: line(d, s, [(.17, .53), (.41, .77), (.84, .27)], .17), TEAL)
    icon("T_UI_Cross", lambda d, s: (line(d, s, [(.24, .24), (.76, .76)], .16), line(d, s, [(.76, .24), (.24, .76)], .16)), RED)
    icon("T_UI_Open", lambda d, s: ring(d, s, .5, .5, .34, .1), (182, 190, 208))
    icon("T_UI_Back", lambda d, s: (line(d, s, [(.5, .2), (.2, .5), (.5, .8)], .15), line(d, s, [(.24, .5), (.84, .5)], .15)), PAPER)
    icon("T_UI_Left", lambda d, s: line(d, s, [(.64, .18), (.32, .5), (.64, .82)], .18), PAPER)
    icon("T_UI_Right", lambda d, s: line(d, s, [(.36, .18), (.68, .5), (.36, .82)], .18), PAPER)
    play = shape((.24, .12), (.24, .88), (.88, .5))
    icon("T_UI_Play", play, (255, 255, 255))
    icon("T_UI_PlayDark", play, (24, 29, 42))

    def garage(d, s):
        shape((.5, .1), (.94, .38), (.94, .5), (.06, .5), (.06, .38))(d, s), box(d, s, .12, .4, .88, .9, .02), box(d, s, .24, .52, .76, .92, .01, 0)
        for y in (.58, .7, .82):
            box(d, s, .24, y, .76, y + .06, .01)
    icon("T_UI_Garage", garage, ORANGE)

    def gear(d, s):
        for i in range(8):
            a = math.tau * i / 8
            line(d, s, [(.5 + .2 * math.cos(a), .5 + .2 * math.sin(a)), (.5 + .35 * math.cos(a), .5 + .35 * math.sin(a))], .15)
        d.ellipse((s * .2, s * .2, s * .8, s * .8), fill=255), d.ellipse((s * .37, s * .37, s * .63, s * .63), fill=0)
    icon("T_UI_Gear", gear, PAPER)

    def toolbox(d, s):
        ring(d, s, .5, .36, .17, .08, 180, 360), box(d, s, .29, .34, .37, .44, .01), box(d, s, .63, .34, .71, .44, .01)
        box(d, s, .08, .4, .92, .84, .07), box(d, s, .08, .56, .4, .6, .01, 0), box(d, s, .6, .56, .92, .6, .01, 0), box(d, s, .44, .5, .56, .68, .02, 0)
    icon("T_UI_Toolbox", toolbox, RED)

    def magnet(d, s):
        ring(d, s, .5, .56, .38, .2, 0, 180), box(d, s, .12, .3, .32, .58, .01), box(d, s, .68, .3, .88, .58, .01)
        box(d, s, .12, .1, .32, .24, .01), box(d, s, .68, .1, .88, .24, .01)
    icon("T_UI_Magnet", magnet, RED)

    def jet(d, s):
        shape((.08, .4), (.4, .3), (.4, .7), (.08, .6))(d, s)
        for y, end in ((.22, .8), (.5, .92), (.78, .8)):
            line(d, s, [(.54, .5 + (y - .5) * .55), (end, y)], .11)
    icon("T_UI_Jet", jet, BLUE)

    def bumper(d, s):
        shape((.5, .08), (.86, .2), (.86, .52), (.74, .74), (.5, .92), (.26, .74), (.14, .52), (.14, .2))(d, s)
    icon("T_UI_Bumper", bumper, YELLOW, lambda d, s: d.polygon([(s * x, s * y) for x, y in ((.5, .2), (.25, .28), (.25, .5), (.34, .67), (.5, .8))], fill=255))

    def flag(d, s):
        box(d, s, .16, .08, .27, .92, .04), box(d, s, .27, .12, .88, .58, .01)
        for i in range(4):
            for j in range(3):
                if (i + j) % 2:
                    d.rectangle((s * (.29 + .145 * i), s * (.13 + .15 * j), s * (.29 + .145 * (i + 1)), s * (.13 + .15 * (j + 1))), fill=0)
    icon("T_UI_Flag", flag, PAPER)
    icon("T_UI_Endless", lambda d, s: line(d, s, [(.5 + .4 * math.sin(t) / (1 + math.cos(t) ** 2) * 1.0, .5 + .62 * math.sin(t) * math.cos(t) / (1 + math.cos(t) ** 2)) for t in np.linspace(0, math.tau, 90)], .13), YELLOW)

    def home(d, s):
        shape((.5, .1), (.93, .5), (.07, .5))(d, s), box(d, s, .19, .44, .81, .88, .02), box(d, s, .42, .6, .58, .9, .01, 0)
    icon("T_UI_Home", home, PAPER)

    def again(d, s):
        ring(d, s, .5, .52, .36, .14, -30, 250), shape((.62, .02), (.98, .2), (.66, .44))(d, s)
    icon("T_UI_Again", again, PAPER)
    icon("T_UI_Agility", lambda d, s: (line(d, s, [(.08, .5), (.92, .5)], .12), shape((.02, .5), (.32, .22), (.32, .78))(d, s), shape((.98, .5), (.68, .22), (.68, .78))(d, s)), ORANGE)

    def picture(d, s):
        box(d, s, .08, .16, .92, .84, .07), box(d, s, .17, .25, .83, .75, .02, 0)
        shape((.17, .75), (.4, .42), (.56, .62), (.66, .5), (.83, .75))(d, s), d.ellipse((s * .62, s * .3, s * .75, s * .43), fill=255)
    icon("T_UI_Picture", picture, PAPER)
    icon("T_UI_Sound", lambda d, s: (shape((.08, .36), (.26, .36), (.5, .14), (.5, .86), (.26, .64), (.08, .64))(d, s), ring(d, s, .5, .5, .22, .09, -50, 50), ring(d, s, .5, .5, .42, .09, -50, 50)), PAPER)
    icon("T_UI_Music", lambda d, s: (line(d, s, [(.38, .74), (.38, .2), (.8, .12), (.8, .64)], .09), shape((.38, .16), (.8, .08), (.8, .28), (.38, .36))(d, s),
                                     d.ellipse((s * .14, s * .62, s * .43, s * .86), fill=255), d.ellipse((s * .56, s * .52, s * .85, s * .76), fill=255)), PAPER)
    icon("T_UI_Vibration", lambda d, s: (box(d, s, .32, .12, .68, .88, .07), box(d, s, .4, .2, .6, .7, .01, 0), line(d, s, [(.18, .34), (.18, .66)], .08), line(d, s, [(.82, .34), (.82, .66)], .08),
                                         line(d, s, [(.05, .42), (.05, .58)], .07), line(d, s, [(.95, .42), (.95, .58)], .07)), PAPER)


def branding():
    folder = ROOT / "SourceArt" / "UI"
    ink, yellow = (24, 29, 42, 255), (255, 192, 46, 255)
    size = 512
    stripes = Image.new("RGBA", (size * 2, size), yellow)
    draw = ImageDraw.Draw(stripes)
    for x in range(-size, 3 * size, size):       # repeats after 512, so it repeats sideways
        draw.polygon([(x, size), (x + size // 2, size), (x + size, 0), (x + size // 2, 0)], fill=ink)
    stripes.resize((128, 64), Image.LANCZOS).save(folder / "T_UI_Stripes.png")

    tiles(folder)
    logo(folder)


def sunburst(wide, high, middle, rays=18, inner=(255, 206, 74), outer=(255, 158, 28)):
    """Warm rays from a point, the ground of the icon and of the splash screen."""
    y, x = np.mgrid[0:high, 0:wide].astype(float)
    dx, dy = x - middle[0], y - middle[1]
    far = np.clip(np.hypot(dx, dy) / np.hypot(wide, high) * 1.7, 0, 1)[..., None]
    ray = np.clip(np.sin(np.arctan2(dy, dx) * rays) * np.hypot(dx, dy) / 6 + .5, 0, 1)[..., None]
    out = np.array(inner) * (1 - far) + np.array(outer) * far
    return Image.fromarray(np.clip(out * (1 + .055 * ray), 0, 255).astype("uint8")).convert("RGBA")


def outlined(picture, width, color=(24, 29, 42, 255)):
    """A picture with a dark line round it, as on the logo."""
    solid = picture.getchannel("A").point(lambda v: 255 if v > 96 else 0)
    line = np.asarray(solid.filter(ImageFilter.GaussianBlur(width)), float)
    edge = Image.fromarray(np.clip((line - 14) * 9, 0, 255).astype("uint8"))
    out = Image.new("RGBA", picture.size, color)
    out.putalpha(edge)
    out.alpha_composite(picture)
    return out


def machine(name, high, line=5):
    """A machine from SourceArt/Branding, cut out and scaled. Scripts/blender/branding.py renders them."""
    picture = Image.open(ROOT / "SourceArt" / "Branding" / f"Machine_{name}.png").convert("RGBA")
    left, top, right, low = picture.getbbox()
    picture = picture.crop((left, top, right, low))
    picture = picture.resize((round(picture.width * high / picture.height), high), Image.LANCZOS)
    framed = Image.new("RGBA", (picture.width + 8 * line, high + 8 * line))
    framed.paste(picture, (4 * line, 4 * line))
    return outlined(framed, line)


def android():
    """App icon with its layers, and the splash screen, where Unreal's Android build looks for them."""
    out = ROOT / "Build" / "Android" / "res"
    art = ROOT / "SourceArt" / "Branding"
    size = 1024                                          # stands for 108 dp. Launchers cut away up to a third
    ground = sunburst(size, size, (size / 2, size * .52))
    draw = ImageDraw.Draw(ground)
    draw.polygon([(-10, 1034), (-10, 800), (190, 770), (420, 806), (640, 772), (860, 802), (1034, 776), (1034, 1034)], fill=(74, 84, 108, 255))
    draw.line([(-10, 800), (190, 770), (420, 806), (640, 772), (860, 802), (1034, 776)], fill=(24, 29, 42, 255), width=16, joint="curve")
    for crack in ([(330, 795), (300, 850), (340, 890), (310, 960), (330, 1030)], [(690, 780), (730, 840), (700, 900), (750, 1030)], [(340, 890), (420, 930)], [(700, 900), (620, 940)]):
        draw.line(crack, fill=(38, 44, 62, 255), width=13, joint="curve")
    front = Image.new("RGBA", (size, size))
    badger = machine("Icon", 560, 6)
    front.alpha_composite(badger, ((size - badger.width) // 2, (size - badger.height) // 2 - 8))
    # Themed icons on Android 13 use only the shape: the dark parts of the picture stay open.
    grey = np.asarray(front.convert("L"), float)
    solid = np.asarray(front.getchannel("A"), float)
    alone = np.zeros((size, size, 4), "uint8")
    alone[..., :3] = 255
    alone[..., 3] = (solid / 255 * np.clip((grey - 62) * 4, 0, 255)).astype("uint8")
    alone = Image.fromarray(alone)
    whole = ground.copy()
    whole.alpha_composite(front)
    whole.convert("RGB").save(art / "Icon_Full.png")
    cut = 172                                            # the middle 72 of 108 dp
    square = whole.crop((cut, cut, size - cut, size - cut))
    square.resize((512, 512), Image.LANCZOS).convert("RGB").save(art / "Icon_Store_512.png")
    mask = Image.new("L", square.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, square.width - 1, square.height - 1), square.width // 5, fill=255)
    square.putalpha(mask)
    for folder, pixels in (("drawable", 192), ("drawable-ldpi", 36), ("drawable-mdpi", 48), ("drawable-hdpi", 72), ("drawable-xhdpi", 96)):
        (out / folder).mkdir(parents=True, exist_ok=True)
        square.resize((pixels, pixels), Image.LANCZOS).save(out / folder / "icon.png")
    (out / "drawable-nodpi").mkdir(parents=True, exist_ok=True)
    for name, layer in (("ground", ground.convert("RGB")), ("machine", front), ("shape", alone)):
        layer.resize((432, 432), Image.LANCZOS).save(out / "drawable-nodpi" / f"icon_{name}.png", optimize=True)
    (out / "drawable-anydpi-v26").mkdir(parents=True, exist_ok=True)
    (out / "drawable-anydpi-v26" / "icon.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
	<background android:drawable="@drawable/icon_ground"/>
	<foreground android:drawable="@drawable/icon_machine"/>
	<monochrome android:drawable="@drawable/icon_shape"/>
</adaptive-icon>
""", encoding="utf-8", newline="\n")

    wide, high = 1080, 2400                              # the middle stays visible on every portrait phone
    splash = sunburst(wide, high, (wide / 2, high * .55), 22)
    draw = ImageDraw.Draw(splash)
    draw.polygon([(-10, high + 10), (-10, 1660), (210, 1630), (430, 1672), (690, 1628), (900, 1664), (wide + 10, 1640), (wide + 10, high + 10)], fill=(74, 84, 108, 255))
    draw.line([(-10, 1660), (210, 1630), (430, 1672), (690, 1628), (900, 1664), (wide + 10, 1640)], fill=(24, 29, 42, 255), width=14, joint="curve")
    for crack in ([(280, 1650), (240, 1760), (310, 1850), (250, 2010), (290, 2200)], [(310, 1850), (430, 1930)], [(790, 1650), (850, 1790), (790, 1900), (880, 2080)], [(790, 1900), (670, 1980), (640, 2130)]):
        draw.line(crack, fill=(38, 44, 62, 255), width=12, joint="curve")
    logo_ = Image.open(art / "Logo.png").convert("RGBA")
    logo_ = logo_.crop(logo_.getbbox())
    logo_ = logo_.resize((860, round(logo_.height * 860 / logo_.width)), Image.LANCZOS)
    splash.alpha_composite(logo_, ((wide - 860) // 2, 620))
    badger = machine("Badger", 640, 6)
    splash.alpha_composite(badger, ((wide - badger.width) // 2, 1100))
    splash.convert("RGB").save(art / "Splash.png")
    splash.convert("RGB").resize((720, 1600), Image.LANCZOS).quantize(255, dither=Image.Dither.FLOYDSTEINBERG).save(out / "drawable" / "splashscreen_portrait.png", optimize=True)
    (out / "drawable" / "splashscreen_p.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
	<item><color android:color="#FFA92E"/></item>
	<item><bitmap android:gravity="fill" android:src="@drawable/splashscreen_portrait"/></item>
</layer-list>
""", encoding="utf-8", newline="\n")


def tiles(folder):
    """The ground of full screens, and the piece of road between the levels on the map."""
    size = 512
    grain = .55 * tiling_noise(size, 9, 11) + .45 * tiling_noise(size, 60, 12)
    alpha = np.clip((grain - .5) * 90, 0, 34)
    out = np.zeros((size, size, 4), "uint8")
    out[..., :3], out[..., 3] = (12, 15, 24), alpha
    image = Image.fromarray(out)
    draw = ImageDraw.Draw(image)
    pick = np.random.default_rng(21)
    for _ in range(150):                         # stones in the asphalt
        x, y, r = pick.integers(8, size - 8), pick.integers(8, size - 8), pick.uniform(1, 2.6)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(150, 162, 190, int(pick.uniform(14, 46))))
    image.save(folder / "T_UI_Backdrop.png")

    wide, high = 256, 128
    strip = Image.new("RGBA", (wide * 2, high * 2), (24, 29, 42, 255))
    draw = ImageDraw.Draw(strip)
    draw.rectangle((0, 16, wide * 2, high * 2 - 17), fill=(72, 81, 105, 255))
    for y in (34, high * 2 - 46):
        draw.rectangle((0, y, wide * 2, y + 11), fill=(222, 214, 196, 255))
    draw.rounded_rectangle((120, high - 9, 392, high + 9), 5, fill=(255, 192, 46, 255))
    strip.resize((wide, high), Image.LANCZOS).save(folder / "T_UI_RoadStrip.png")


def logo(folder):
    """The wordmark: two rows of lettering like cut asphalt, split by the drill. ROAD stands firm, CRASH has been hit.

    Drawn four times larger. Every letter is a plate with a dark side, a lit upper edge and its own tilt."""
    ink = (24, 29, 42)
    wide, high = 4096, 2048
    font = lambda n: ImageFont.truetype(str(folder / "Fonts" / "Bungee-Regular.ttf"), n)
    face = Image.new("RGBA", (wide, high), (0, 0, 0, 0))
    solid = Image.new("L", (wide, high), 0)

    def letters(word, points, middle, colors, tilts, drops, tight):
        f = font(points)
        widths = [f.getlength(c) * tight for c in word]
        x = wide / 2 - sum(widths) / 2
        for c, w, tilt, drop in zip(word, widths, tilts, drops):
            box = int(points * 1.7)
            mask = Image.new("L", (box, box), 0)
            ImageDraw.Draw(mask).text((box / 2, box / 2), c, font=f, fill=255, anchor="mm")
            mask = mask.rotate(tilt, Image.BICUBIC)
            at = (int(x + w / 2 - box / 2), int(middle + drop - box / 2))
            x += w
            m = np.asarray(mask, dtype=float) / 255
            ramp = np.linspace(0, 1, box)[:, None] * np.ones((1, box))
            ramp = np.clip((ramp - .29) / .42, 0, 1)
            low, top = np.array(colors[1], float), np.array(colors[0], float)
            rgb = top * (1 - ramp[..., None]) + low * ramp[..., None]
            cut = np.where(ramp > .56, 1.0, 0)[..., None]                    # a hard step of light, as on painted metal
            rgb = rgb * (1 - .10 * cut)
            up = np.roll(m, 16, axis=0)
            lit = np.clip(m - up, 0, 1)[..., None]                            # upper edge
            rgb = rgb * (1 - .75 * lit) + np.array([255, 255, 255.]) * .75 * lit
            plate = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype("uint8"))
            face.alpha_composite(plate, at)
            solid.paste(255, at, mask)

    letters("ROAD", 800, 600, ((255, 250, 236), (246, 222, 180)), (1.5, -1, 1, -1.5), (8, -6, 4, -6), .97)
    letters("CRASH", 860, 1370, ((255, 214, 64), (255, 158, 20)), (4, -3, 0, 5, -5), (-14, 22, -6, 26, -10), .955)

    # The crack: from the gap between the rows down through CRASH, with splinters.
    crack = [(2170, 960), (2290, 1120), (2150, 1250), (2330, 1420), (2200, 1580), (2370, 1840)]
    gap = Image.new("L", (wide, high), 0)
    draw = ImageDraw.Draw(gap)
    left, right = [], []
    for (x, y), w in zip(crack, (10, 26, 34, 44, 56, 84)):
        left.append((x - w, y)), right.append((x + w, y))
    draw.polygon(left + right[::-1], fill=255)
    for (x, y), (dx, dy) in ((crack[1], (230, -70)), (crack[2], (-260, 60)), (crack[3], (260, 60)), (crack[4], (-220, 110))):
        draw.polygon([(x, y - 26), (x + dx, y + dy), (x, y + 30)], fill=255)
    whole = solid.copy()
    face.putalpha(Image.fromarray((np.asarray(face.getchannel("A"), float) * (1 - np.asarray(gap, float) / 255)).astype("uint8")))

    outline = whole.filter(ImageFilter.GaussianBlur(34)).point(lambda v: 255 if v > 22 else 0).filter(ImageFilter.GaussianBlur(6))
    out = Image.new("RGBA", (wide, high), ink + (0,))
    for down in range(0, 92, 6):                 # the thickness of the sign
        out.paste(ink + (255,), (0, down), outline)
    rim = outline.filter(ImageFilter.MinFilter(9))
    side = Image.new("RGBA", (wide, high), (0, 0, 0, 0))
    deep = Image.new("L", (wide, high), 0)
    for down in range(8, 46, 4):                 # dark sides of the letters
        deep.paste(255, (0, down), solid)
    deep = Image.fromarray(np.minimum(np.asarray(deep), 255 - np.asarray(gap)).astype("uint8"))
    side.paste((150, 78, 22, 255), mask=deep)
    top_half = Image.new("L", (wide, high), 0)
    ImageDraw.Draw(top_half).rectangle((0, 0, wide, 985), fill=255)
    pale = Image.new("RGBA", (wide, high), (0, 0, 0, 0))
    pale.paste((166, 148, 122, 255), mask=Image.fromarray(np.minimum(np.asarray(deep), np.asarray(top_half)).astype("uint8")))
    out.alpha_composite(side), out.alpha_composite(pale), out.alpha_composite(face)
    # Chunks that the drill has knocked out
    pick = np.random.default_rng(4)
    draw = ImageDraw.Draw(out)
    for x, y, r, c in ((2560, 985, 52, (255, 200, 50)), (2010, 1010, 40, (255, 200, 50)), (2450, 1880, 66, (240, 150, 24)), (2210, 1895, 46, (255, 200, 50)), (2660, 1930, 34, (240, 150, 24)), (2090, 1905, 28, (166, 148, 122))):
        ring = [(x + r * pick.uniform(.7, 1.2) * math.cos(math.tau * i / 5), y + r * pick.uniform(.7, 1.2) * math.sin(math.tau * i / 5)) for i in range(5)]
        for grow, fill in ((1.75, ink), (1, c)):
            draw.polygon([(x + (a - x) * grow, y + (b - y) * grow) for a, b in ring], fill=fill + (255,))
    out = out.rotate(3, Image.BICUBIC)
    box = out.getbbox()
    out = out.crop(box)
    scale = min(1000 / out.width, 496 / out.height)
    small = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
    page = Image.new("RGBA", (1024, 512), ink + (0,))
    page.alpha_composite(small, ((1024 - small.width) // 2, (512 - small.height) // 2))
    page.save(folder / "T_UI_Logo.png")
    out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save(ROOT / "SourceArt" / "Branding" / "Logo.png")


def puffs():
    """Four painted clouds of dust. R: how much light falls on it. G: how long it lasts while the cloud wears away."""
    size = 256
    page = np.zeros((size * 2, size * 2, 3))
    y, x = (np.mgrid[0:size, 0:size] / size * 2 - 1) * .74
    for cell in range(4):
        pick = np.random.default_rng(40 + cell)
        height, thick = np.full((size, size), -1.), np.zeros((size, size))
        balls = [(0, .08, .42)] + [(pick.uniform(.22, .44) * math.cos(a + pick.uniform(-.3, .3)), .72 * pick.uniform(.22, .44) * math.sin(a), pick.uniform(.19, .33)) for a in np.linspace(0, math.tau, 9)[:-1]]
        for bx, by, r in balls:
            d = np.hypot(x - bx, y - by)
            inside = np.sqrt(np.clip(r * r - d * d, 0, None)) + r * .3
            height = np.maximum(height, np.where(d < r, inside, -1))
            thick = np.maximum(thick, np.clip(1 - (d / r) ** 2, 0, 1) * (.55 + r))
        body = height > 0
        smooth = np.asarray(Image.fromarray((np.clip(height, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3)), float) / 255
        gy, gx = np.gradient(smooth * size / 2)
        light = np.clip(.52 + .42 * gy + .16 * gx, 0, 1)          # from above, a little from the left
        light = .45 * light + .55 * (np.clip((light - .34) * 4, 0, 1) * .5 + np.clip((light - .58) * 5, 0, 1) * .3 + .2)
        noise = tiling_noise(size, 14, 60 + cell)
        last = np.clip(thick * (.75 + .5 * noise), 0, 1)
        last = np.asarray(Image.fromarray((last * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(4)), float) / 255
        last *= np.clip((.73 - np.maximum(abs(x), abs(y))) * 9, 0, 1)
        light = np.asarray(Image.fromarray((np.clip(light, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5)), float) / 255
        r, c = divmod(cell, 2)
        page[r * size:(r + 1) * size, c * size:(c + 1) * size] = np.dstack([light, last, body])
    Image.fromarray((np.clip(page, 0, 1) * 255).astype("uint8")).resize((256, 256), Image.LANCZOS).save(ROOT / "SourceArt" / "Materials" / "T_Puffs.png")


def tiling_noise(size, cells, seed):
    """Smooth noise that repeats at the edges."""
    grid = np.random.default_rng(seed).random((cells, cells))
    x = np.arange(size) * cells / size
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    a, b = i % cells, (i + 1) % cells
    rows = grid[:, a] * (1 - f) + grid[:, b] * f
    return rows[a] * (1 - f)[:, None] + rows[b] * f[:, None]


def patterns():
    """The painted pattern of every skin, one small grey picture each, that repeats without a seam. White is where the
    second colour goes. Named after the skin's material; see PATTERN in Scripts/unreal/build_assets.py."""
    folder = ROOT / "SourceArt" / "Materials" / "Patterns"
    folder.mkdir(parents=True, exist_ok=True)
    size, big = 256, 768
    v, u = np.mgrid[0:big, 0:big] / big

    def cells(n, seed, wild=.75, aspect=1):
        """Distance to the nearest and to the second point of a scattered grid, and a number for each cell."""
        rnd = np.random.default_rng(seed)
        at = [((i + .5 + wild * (rnd.random() - .5)) / n, (j + .5 + wild * (rnd.random() - .5)) / n) for i in range(n) for j in range(n)]
        first, second, own = np.full(u.shape, 9.), np.full(u.shape, 9.), np.zeros(u.shape)
        for k, (x, y) in enumerate(at):
            d = np.hypot((u - x + .5) % 1 - .5, ((v - y + .5) % 1 - .5) * aspect)
            near = d < first
            second = np.where(near, first, np.minimum(second, d))
            own = np.where(near, k, own)
            first = np.where(near, d, first)
        return first, second, rnd.random(n * n)[own.astype(int)]

    def around(points, draw):
        """Largest value of a shape drawn round every point. draw gets the way from the point."""
        out = np.zeros(u.shape)
        for x, y, turn, large in points:
            dx, dy = (u - x + .5) % 1 - .5, (v - y + .5) % 1 - .5
            c, s = np.cos(turn), np.sin(turn)
            out = np.maximum(out, draw((dx * c + dy * s) / large, (dy * c - dx * s) / large))
        return out
    hard = lambda q: np.clip(q * big / 2.5 + .5, 0, 1)                      # a clean edge at zero
    offset = [(.25, .25, .2, 1), (.75, .75, 1.1, 1)]
    leafy = [(.18, .22, .5, 1), (.68, .16, 2.4, .85), (.42, .58, 4.2, 1.05), (.90, .60, 1.2, .9), (.15, .84, 3.4, .9), (.64, .88, 5.4, .8)]
    first, second, own = cells(5, 4)
    wide_a, wide_b, wide_own = cells(4, 9)
    lava_a, lava_b, _ = cells(4, 21, .9)
    small_a, small_b, small_own = cells(4, 33, .55)

    def flower(x, y):
        r, a = np.hypot(x, y), np.arctan2(y, x)
        petal = hard(.15 + .055 * np.cos(8 * a) - r)
        return petal * (1 - .75 * hard(.075 - r))

    def clover(x, y):
        leaf = np.zeros(u.shape)
        for k in range(3):
            a = 2 * np.pi * k / 3
            for side in (-.38, .38):
                leaf = np.maximum(leaf, hard(.062 - np.hypot(x - .10 * np.cos(a + side), y - .10 * np.sin(a + side))))
        return np.maximum(leaf, hard(.012 - np.abs(x - .03)) * (y > 0) * (y < .2) * hard(.2 - y))

    def lemon(x, y):
        r, a = np.hypot(x, y), np.arctan2(y, x)
        ring = hard(.175 - r) * (1 - hard(.150 - r))
        parts = hard(.132 - r) * hard(r * np.abs(np.sin(4 * a)) - .012) * hard(r - .016)
        return np.maximum(ring, parts)

    def leaf(x, y):
        body = hard(.075 * np.clip(1 - (x / .19) ** 2, 0, 1) - np.abs(y))
        rib = hard(.006 - np.abs(y)) + hard(.005 - np.abs(np.abs(y) - (x * .7 + .02) % .055)) * (np.abs(y) < .06)
        return body * (1 - .8 * np.clip(rib, 0, 1))

    def wave(x):
        return .5 + .5 * np.cos(2 * np.pi * x)
    row = np.floor(v * 4)
    brick = np.minimum(np.abs(((u * 3 + .5 * (row % 2)) % 1) - .5) * -1 + .5, (np.abs((v * 4) % 1 - .5) * -1 + .5) * .75)
    diamond = np.abs((u * 2 + .5) % 1 - .5) + np.abs((v * 2 + .5) % 1 - .5)
    zigzag = np.abs((u * 6) % 1 - .5) * .09
    band = (v + zigzag) % .5
    made = {
        "MI_Badger": around([(.25, .25, .1, 1.1), (.75, .75, .5, 1.1), (.78, .24, .3, .55), (.24, .78, .7, .55)], flower),
        "MI_Badger_Polar": hard(.5 * (second - first) - .008) * np.where(own > .62, .85, np.where(own > .35, .30, 0)),
        "MI_Badger_NightShift": np.maximum(hard(.05 - np.abs((v * 1 + np.abs(((u * 2) % 1) - .5) * .5) % .5 - .25)), .55 * hard(.010 - np.abs((v + np.abs(((u * 2) % 1) - .5) * .5) % .5 - .36))),
        "MI_Jackrabbit": around([(.24, .26, .3, 1.05), (.74, .74, 2.6, 1.05), (.76, .22, 4.4, .62), (.26, .76, 1.4, .62)], clover),
        "MI_Jackrabbit_Bubblegum": np.maximum(around(offset, lambda x, y: hard(.135 - np.hypot(x, y))), around([(.75, .25, 0, 1), (.25, .75, 0, 1)], lambda x, y: hard(.07 - np.hypot(x, y)))),
        "MI_Jackrabbit_Lemonade": around([(.25, .25, .2, 1.05), (.75, .75, .5, 1.05), (.76, .24, .1, .6), (.24, .76, .9, .6)], lemon),
        "MI_Mammoth": np.where(wide_own > .66, 1, np.where(wide_own > .33, .45, 0)) * hard(.5 * (wide_b - wide_a) - .007),
        "MI_Mammoth_Jungle": np.maximum(around(leafy, leaf), .35 * hard(tiling_noise(big, 5, 3) - .56)),
        "MI_Mammoth_Glacier": np.maximum(hard(.011 - .5 * (wide_b - wide_a)), .45 * hard(.005 - .5 * (second - first))),
        "MI_Camel": np.maximum(hard(.028 - np.abs((v + .035 * np.sin(4 * np.pi * u)) % .25 - .125)), .5 * hard(.006 - np.abs((v + .035 * np.sin(4 * np.pi * u)) % .25 - .19))),
        "MI_Camel_Oasis": np.maximum(hard(.12 - np.abs(diamond - .5) * 1.0) * (1 - hard(.05 - np.abs(diamond - .5))), hard(.14 - diamond)),
        "MI_Camel_Caravan": np.maximum.reduce([hard(.022 - np.abs(band - .08)), hard(.012 - np.abs(band - .15)), hard(.055 - np.abs((v + .10) % .5 - .25) - np.abs((u * 6) % 1 - .5) * .16)]),
        "MI_Rhino": np.maximum(hard(.055 - brick) * .9, hard(.05 - np.hypot(((u * 3 + .5 * (row % 2)) % 1) - .12, ((v * 4) % 1 - .16) * .75))),
        "MI_Rhino_Volcano": hard(.004 - .5 * (lava_b - lava_a) + .012 * tiling_noise(big, 9, 5)),
        "MI_Rhino_Savanna": hard(.5 * (small_b - small_a) - .017 + .006 * wave(u * 9)) * (.75 + .25 * small_own),
    }
    for name, picture in made.items():
        Image.fromarray((np.clip(picture, 0, 1) * 255).astype("uint8")).resize((size, size), Image.LANCZOS).save(folder / f"T_Pattern_{name[3:]}.png")


def cards():
    """Pictures of the places on the Drive screen, from store_pictures.cards()."""
    for shot in (ROOT / "Saved" / "Captures" / "cards").glob("*.png"):
        Image.open(shot).convert("RGB").resize((1024, 384), Image.LANCZOS).save(ROOT / "SourceArt" / "UI" / f"T_Card_{shot.stem}.png")


def line_up():
    """All five machines, rendered from the models of the game."""
    out = sunburst(1080, 1920, (540, 1180))
    for name, high, x, y in (("Mammoth", 560, 290, 640), ("Rhino", 560, 800, 660), ("Camel", 600, 270, 1130), ("Jackrabbit", 560, 830, 1130), ("Badger", 660, 540, 1560)):
        picture = machine(name, high, 6)
        if picture.width > 600:
            picture = picture.resize((600, round(picture.height * 600 / picture.width)), Image.LANCZOS)
        out.alpha_composite(picture, (max(0, min(1080 - picture.width, x - picture.width // 2)), y - picture.height // 2))
    return out


CAPTIONS = {"1_Drill": "RIP UP\nTHE ROAD", "2_Places": "7 PLACES\n35 LEVELS", "3_Machines": "5 MACHINES\n15 PAINT JOBS", "4_Storm": "SUN, SNOW\nAND STORM", "5_Night": "NO ADS\nPLAYS OFFLINE"}


def store():
    """Key art and store pictures, from store_pictures.store(). Nothing is drawn into the game's pictures except logo and caption."""
    shots, art = ROOT / "Saved" / "Captures" / "store", ROOT / "SourceArt" / "Branding"
    mark = Image.open(art / "Logo.png").convert("RGBA")
    mark = mark.crop(mark.getbbox())
    key = Image.open(shots / "Key.png").convert("RGBA")
    key.save(art / "KeyArt_Plain.png")
    wide = round(key.width * .47)
    logo_there = mark.resize((wide, round(mark.height * wide / mark.width)), Image.LANCZOS)
    key.alpha_composite(logo_there, (round(key.width * .035), (key.height - logo_there.height) // 2 - 40))
    key = key.convert("RGB")
    key.save(art / "KeyArt.png")
    key.resize((1024, 500), Image.LANCZOS).save(art / "Store_Feature_1024x500.png")
    letters = ImageFont.truetype(str(ROOT / "SourceArt" / "UI" / "Fonts" / "Bungee-Regular.ttf"), 112)
    for name, words in CAPTIONS.items():
        shot = Image.open(shots / f"{name}.png").convert("RGBA") if name != "3_Machines" else line_up()
        text = Image.new("RGBA", shot.size)
        ImageDraw.Draw(text).multiline_text((shot.width / 2, 190), words, font=letters, fill=(255, 244, 222, 255), anchor="mm", align="center", spacing=8, stroke_width=14, stroke_fill=(24, 29, 42, 255))
        shot.alpha_composite(text)
        shot.convert("RGB").save(art / f"Store_{name}.png")


def textures():
    folder = ROOT / "SourceArt" / "Materials"
    folder.mkdir(parents=True, exist_ok=True)
    size = 512
    # Surface detail. R: asphalt with small stones. G: painted grass strokes. B: soft patches. Mean is about 0.5.
    asphalt = .5 + .22 * (tiling_noise(size, 170, 1) - .5) + .28 * (tiling_noise(size, 24, 2) - .5)
    stones = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(stones)
    pick = np.random.default_rng(3)
    for _ in range(420):
        x, y, r = pick.integers(size), pick.integers(size), pick.uniform(1.2, 2.8)
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                draw.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), fill=int(pick.uniform(90, 255)))
    asphalt += .16 * np.asarray(stones) / 255
    grass = Image.new("L", (size, size), 128)
    draw = ImageDraw.Draw(grass)
    for _ in range(1500):
        x, y = pick.integers(size), pick.integers(size)
        length, tilt, shade = pick.uniform(8, 20), pick.uniform(-6, 6), int(pick.uniform(95, 172))
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                draw.line((x + dx, y + dy, x + dx + tilt, y + dy - length), fill=shade, width=3)
    grass = np.asarray(grass.filter(ImageFilter.GaussianBlur(.8))) / 255
    patches = .55 * tiling_noise(size, 5, 5) + .3 * tiling_noise(size, 11, 6) + .15 * tiling_noise(size, 23, 8)
    rgb = np.stack([asphalt, grass, patches], axis=-1)
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8")).save(folder / "T_Surface_Masks.png")


if __name__ == "__main__" and len(sys.argv) > 1:        # only the pictures that come from captures
    {"cards": cards, "store": store}[sys.argv[1]]()
elif __name__ == "__main__":
    icons()
    (ROOT / "SourceArt" / "Branding").mkdir(exist_ok=True)
    branding()
    textures()
    puffs()
    patterns()
    if (ROOT / "SourceArt" / "Branding" / "Machine_Icon.png").exists():
        android()
    print("Icons and textures written to SourceArt/")
