"""Every paint colour of the production assets, as one small texture: SourceArt/Materials/T_Palette.png.

A face of a mesh knows only its slot, such as "paint1" or "rubber". A row gives the slots their colours, so a skin or a
colour variant is one more row, without a new mesh or texture. The left half holds colours, the right half the surface:
red is roughness, green is metal, blue is glow. Run this file with Python to write the texture.
"""
import os
import struct
import zlib

SLOTS = ("paint1", "paint2", "accent", "light", "dark", "rubber", "steel", "iron",
         "glass", "red", "amber", "lamp", "water", "foam", "black", "extra")
SIZE = 32       # columns: 16 colours, then 16 surfaces
HEIGHT = 64     # rows
CELL = 2        # pixels

COMMON = {      # slot: (colour, roughness, metal, glow)
    "paint1": ("#FFB81C", .34, 0, 0), "paint2": ("#FF7A1E", .36, 0, 0), "accent": ("#12B5A5", .36, 0, 0),
    "light": ("#FFF1D6", .42, 0, 0), "dark": ("#39404F", .55, 0, 0), "rubber": ("#2C313C", .88, 0, 0),
    "steel": ("#C9D2DE", .26, .75, 0), "iron": ("#6B7484", .42, .6, 0), "glass": ("#1D3B57", .10, 0, 0),
    "red": ("#FF3B36", .22, 0, .75), "amber": ("#FFA51F", .22, 0, .75), "lamp": ("#FFF6D8", .2, 0, .8),
    "water": ("#25A2FF", .14, 0, .35), "foam": ("#BFEBFF", .3, 0, .35), "black": ("#14171E", .7, 0, 0),
    "extra": ("#FFFFFF", .5, 0, 0),
}


def row(**changes):
    out = dict(COMMON)
    for slot, value in changes.items():
        base = COMMON[slot]
        out[slot] = (value, *base[1:]) if isinstance(value, str) else tuple(value) + base[len(value):]
    return out


ROWS = {
    # Badger
    0: row(),
    1: row(paint1="#F4F0E6", paint2="#2E7BE0", accent="#FFC02E", light="#FFFFFF", dark="#2B3A55"),              # Polar
    2: row(paint1=("#3B4152", .3, .35), paint2=("#E9B13B", .24, .7), accent="#F0523D", light="#F6E3B4", dark="#20242E"),   # Night Shift
    # Jackrabbit
    3: row(paint1="#1FC7AE", paint2="#FFF3DC", accent="#FF6B5E", light="#FFF3DC", dark="#2F4152", extra="#FF9C90"),
    4: row(paint1="#FF7EA8", paint2="#FFF6EE", accent="#7A4DE0", light="#FFF6EE", dark="#4A3358", extra="#FFC5D8"),        # Bubblegum
    5: row(paint1="#FFE14A", paint2="#3B4A8C", accent="#4FC3F0", light="#FFF9E0", dark="#2A3158", extra="#FFF3A8"),        # Lemonade
    # Mammoth
    6: row(paint1="#5B4BC4", paint2="#8A79EE", accent="#FFB02E", light="#FFF0CF", dark="#332F4E", extra="#FFF0CF"),
    7: row(paint1="#3F8F52", paint2="#7DBB4B", accent="#FFC933", light="#FFF0CF", dark="#28382F", extra="#FFF0CF"),        # Jungle
    # Obstacles. Three vans in a row, chosen for each van by the game.
    10: row(paint1="#FF6A5C", paint2="#E04A41", accent="#14B8A8", light="#FFF6E4", extra="#FFF6E4", dark="#343B49"),
    11: row(paint1="#3FA9F0", paint2="#2582CC", accent="#FFD23E", light="#FFFFFF", extra="#FFFFFF", dark="#2C3850"),
    12: row(paint1="#FFF3DD", paint2="#E9CFA6", accent="#F4523F", light="#FF8F4A", extra="#FF8F4A", dark="#43393A"),
    13: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#FFC22E", light=("#FFFDF6", .4), extra="#FFFFFF", dark="#363D4C"),  # signs, cones
    14: row(paint1="#DE7440", paint2="#F0935A", accent="#FFC22E", light="#E9A876", dark="#4A2516", extra="#C68F56"),       # pipes, wood
    15: row(paint1="#8D94A6", paint2="#B7BDCB", accent="#6A4630", light="#D3D8E2", dark="#2B1F1B", extra="#A9764C"),       # broken road
    # Snow: three ploughs, signs, timber. foam is snow here.
    28: row(paint1="#FF8A2B", paint2="#4F6E8C", accent="#FFD23E", light="#FFF6E4", dark="#343B49", foam=("#F1F5FA", .8, 0, .1)),
    29: row(paint1="#39A6C9", paint2="#E3E9F0", accent="#FFC22E", light="#FFFFFF", dark="#2C3850", foam=("#F1F5FA", .8, 0, .1)),
    30: row(paint1="#E4544A", paint2="#5C6578", accent="#FFD23E", light="#FFF6E4", dark="#343B49", foam=("#F1F5FA", .8, 0, .1)),
    31: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#FFC22E", light=("#FFFDF6", .4), extra="#FFFFFF", dark="#363D4C", foam=("#EAF1F9", .8, 0, .1)),
    32: row(paint1="#7A4A30", paint2="#93603F", accent="#FFC22E", light="#E8B679", dark="#3A2418", extra="#B97F4C", red=("#EE3B34", .4, 0, .1), foam=("#F1F5FA", .8, 0, .1)),
    # Beachside: three campers, a boat, signs. foam is sand here.
    33: row(paint1="#2FB5A8", paint2="#1F8F88", accent="#FF9A3D", light="#FFF8EA", dark="#33404F", foam=("#EBCF9C", .9, 0, 0)),
    34: row(paint1="#FF8F7A", paint2="#E8705E", accent="#2F9FC4", light="#FFF4E2", dark="#3A3F4F", foam=("#EBCF9C", .9, 0, 0)),
    35: row(paint1="#4A86D0", paint2="#3368AE", accent="#FF9A3D", light="#FFFFFF", dark="#2C3850", foam=("#EBCF9C", .9, 0, 0)),
    36: row(paint1="#2C8FB0", paint2="#3FB6C4", accent="#FFC22E", light="#FFF8EA", dark="#4A3A30", extra="#C99A63", red=("#EE3B34", .4, 0, .1), foam=("#FFF8EA", .6, 0, 0)),
    37: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#FFC22E", light=("#FFFDF6", .4), extra="#FFFFFF", dark="#363D4C", red=("#EE3B34", .4, 0, .1), foam=("#EBCF9C", .9, 0, 0)),
    # Village: three trailers, bamboo, signs. foam is hay.
    38: row(paint1="#2F7FBF", paint2="#D9603F", accent="#F2B33C", light="#FFF3DC", dark="#33394A", foam=("#E9C46E", .9, 0, 0)),
    39: row(paint1="#3E9A5C", paint2="#3B7FC4", accent="#F28A3C", light="#FFF3DC", dark="#33394A", foam=("#DDB45C", .9, 0, 0)),
    40: row(paint1="#D9709A", paint2="#3E9A5C", accent="#F2C14E", light="#FFF3DC", dark="#3B3348", foam=("#E9C46E", .9, 0, 0)),
    41: row(paint1="#C9A85A", paint2="#DDC27A", accent="#FFC22E", light="#EAD79C", dark="#5E4A2A", extra="#9A7B3E", red=("#EE3B34", .4, 0, .1), foam=("#FFF8EA", .6, 0, 0)),
    42: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#2F7FBF", light=("#FFFDF6", .4), extra="#A9764C", dark="#363D4C", foam=("#DDB483", .9, 0, 0)),
    # Modern City: three trucks, roadworks, barriers. foam is dug earth.
    43: row(paint1="#2F9E98", paint2="#25807C", accent="#FF9A3D", light="#F6F4EE", dark="#333B4B"),
    44: row(paint1="#6C5BB5", paint2="#5648A0", accent="#FFC22E", light="#F6F4EE", dark="#2F2F48"),
    45: row(paint1="#E98540", paint2="#C96A2C", accent="#2F7FBF", light="#FFFFFF", dark="#33394A"),
    46: row(paint1="#FF7A1A", paint2="#E0641A", accent="#FFC22E", light=("#FFFDF6", .4), extra="#5E9DC0", dark="#39404F", red=("#EE3B34", .4, 0, .1), foam=("#7C6A60", .9, 0, 0)),
    47: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#FFC22E", light=("#FFFDF6", .4), extra="#FFFFFF", dark="#363D4C"),
    # Desert: three off-road cars, a stone column, signs. foam is sand.
    48: row(paint1="#2FA7A0", paint2="#D9824A", accent="#FFC22E", light="#FFF3DC", dark="#3B3A44", extra="#A9764C"),
    49: row(paint1="#7E8F4E", paint2="#C46A46", accent="#FF9A3D", light="#F6E9CF", dark="#33382F", extra="#C9A06C"),
    50: row(paint1="#8A5C86", paint2="#2FA7A0", accent="#FFC22E", light="#FFF3DC", dark="#352F40", extra="#A9764C"),
    51: row(paint1="#D9A472", paint2="#F2CC98", accent="#FFC22E", light="#FFF0D4", dark="#8E5E42", extra="#6E4C38", red=("#EE3B34", .4, 0, .1), foam=("#F0CC94", .9, 0, 0)),
    52: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#A9764C", light=("#FFFDF6", .4), extra="#CBA076", dark="#363D4C", foam=("#EBCB98", .9, 0, 0)),
    8: row(paint1="#DCEBF5", paint2="#5FA9D6", accent="#FF7A4A", light="#FFFFFF", dark="#2C4258", extra="#FFFFFF"),        # Glacier, for Mammoth
    # Camel
    9: row(paint1="#F0803C", paint2="#FFE9C4", accent="#1F8FA6", light="#FFF6E2", dark="#43352F", extra="#FFE9C4"),
    58: row(paint1="#2FA672", paint2="#F6F0D0", accent="#F2A22C", light="#FFFBEA", dark="#26423A", extra="#F6F0D0"),       # Oasis
    59: row(paint1="#8A4FC9", paint2="#FFC2D6", accent="#FFB02E", light="#FFF0F4", dark="#38264F", extra="#FFC2D6"),       # Caravan
    # Rhino
    60: row(paint1="#2F6BE0", paint2="#8DB8F5", accent="#FFC02E", light="#F2F6FF", dark="#26324F", extra="#FFB3A0"),
    61: row(paint1=("#3A3438", .4, .2), paint2="#FF6A2B", accent="#FFC933", light="#FFE3C0", dark="#1F1C22", extra="#FF9A5C"),   # Volcano
    62: row(paint1="#F4E9DA", paint2="#C98F6B", accent="#3FA7A0", light="#FFFFFF", dark="#4A3A36", extra="#F2B7A0"),       # Savanna
    # Mountains: three timber trucks, rocks, signs. foam is moss.
    53: row(paint1="#2F7E78", paint2="#8E5F42", accent="#FF9A3D", light="#E9C08A", dark="#2F3646", extra="#B98052"),
    54: row(paint1="#E0713C", paint2="#8E5F42", accent="#3FA7A0", light="#E9C08A", dark="#343341", extra="#B98052"),
    55: row(paint1="#6470B0", paint2="#8E5F42", accent="#FFC22E", light="#E9C08A", dark="#2B2F45", extra="#B98052"),
    56: row(paint1="#6B6E84", paint2="#9496A8", accent="#FFC22E", light="#C6C5CE", dark="#4B4450", extra="#FFF8EA", red=("#EE3B34", .4, 0, .1), foam=("#7DA05C", .9, 0, 0)),
    57: row(paint1="#EE3B34", paint2="#FF7A1A", accent="#9A6B48", light=("#FFFDF6", .4), extra="#9496A8", dark="#363D4C"),
    # Collectibles
    18: row(paint1=("#FFC21A", .24, .25, .42), paint2=("#FF9A12", .26, .25, .35), accent=("#FFE98A", .2, .2, .6), light=("#FFFFFF", .2, 0, .5)),
    19: row(paint1=("#2EA8FF", .12, 0, .32), paint2=("#1478E0", .14, 0, .3), accent=("#A9E8FF", .1, 0, .45), light=("#FFFFFF", .3, 0, .25)),
    20: row(paint1=("#FFC21A", .2, .5, .3), paint2=("#E0820F", .24, .5, .2), accent=("#E43B7D", .1, 0, .5), light=("#7B4DFF", .1, 0, .5), extra=("#9B2F4E", .7, 0, .1)),
    21: row(paint1=("#EF4136", .32, 0, .12), paint2=("#C42B2B", .36, 0, .1), accent=("#35D07F", .3, 0, .45), light=("#FFFFFF", .35, 0, .25)),
    22: row(paint1=("#2B8FF2", .2, 0, .22), paint2=("#FFFFFF", .3, 0, .22), accent=("#FFC22E", .25, 0, .3), light=("#E9FAFF", .15, 0, .5), water=("#37B4FF", .1, 0, .45), foam=("#BDEEFF", .15, 0, .5)),    # water jet
    23: row(paint1=("#FF8A24", .34, 0, .22), paint2=("#F06A12", .36, 0, .18), accent=("#14BFAE", .3, 0, .3), light=("#FFF6E0", .35, 0, .3)),       # bumper
    24: row(paint1=("#8A4DF0", .24, 0, .28), paint2=("#6A34CC", .28, 0, .22), accent=("#FFD23E", .2, 0, .55), light=("#F4F1FF", .2, .1, .4)),      # magnet
}


def rgb(text):
    return [int(text[i:i + 2], 16) for i in (1, 3, 5)]


def pixels():
    """Rows from the top, as bytes of red, green, blue."""
    lines = []
    for r in range(HEIGHT):
        slots = ROWS.get(r, ROWS[0])
        cells = [rgb(slots[s][0]) for s in SLOTS] + [[round(255 * v) for v in slots[s][1:4]] for s in SLOTS]
        line = bytes(v for c in cells for _ in range(CELL) for v in c)
        lines += [line] * CELL
    return lines


def write(path):
    wide, high = SIZE * CELL, HEIGHT * CELL
    raw = b"".join(b"\0" + line for line in pixels())
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", wide, high, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


PATH = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "SourceArt", "Materials", "T_Palette.png"))

if __name__ == "__main__":
    write(PATH)
