"""Assemble Jua Extended from the three bundled source fonts."""
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib.instancer import instantiateVariableFont

SOURCES = Path("sources")
BUILD = Path("build")


def subset_font(font, ranges, excluded=()):
    options = subset.Options()
    options.layout_features = ["*"]
    options.hinting = False
    keep = subset.parse_unicodes(ranges)
    cutter = subset.Subsetter(options=options)
    cutter.populate(unicodes=set(keep).difference(excluded))
    cutter.subset(font)


def apply_adjusted_outlines(font):
    """Install the FreeType-adjusted outlines, expressed at 1000 units/em."""
    scale_upem(font, 1000)
    cmap = font.getBestCmap()
    with (BUILD / "outlines").open() as stream:
        for line in stream:
            code, advance, contours, points, *data = map(int, line.split())
            if code not in cmap:
                continue
            glyph = Glyph()
            glyph.numberOfContours = contours
            glyph.endPtsOfContours = data[:contours]
            triples = data[contours:]
            glyph.coordinates = GlyphCoordinates(zip(triples[::3], triples[1::3]))
            glyph.flags = bytearray(triples[2::3])
            glyph.program = Program()
            glyph.program.fromBytecode([])
            name = cmap[code]
            font["glyf"][name] = glyph
            font["hmtx"][name] = (advance, min(triples[::3]))


def build():
    base = TTFont(SOURCES / "Jua.ttf")
    rounded = TTFont(SOURCES / "RoundedMplusBold.ttf")
    arabic = TTFont(SOURCES / "BalooBhaijaan2.ttf")
    subset_font(rounded, "0400-052F,2DE0-2DFF,A640-A69F,3000-30FF,31F0-31FF,"
                "3400-9FFF,F900-FAFF,FF01-FF9F", base.getBestCmap())
    apply_adjusted_outlines(rounded)
    # The shipped family uses horizontal metrics across all three sources.
    for tag in ("vhea", "vmtx"):
        if tag in rounded:
            del rounded[tag]
    instantiateVariableFont(arabic, {"wght": 642}, inplace=True)
    subset_font(arabic, "0600-06FF,0750-077F,0870-08FF,200C-200D,FB50-FDFF,FE70-FEFC")

    with TemporaryDirectory(dir=BUILD) as temp:
        paths = []
        for label, font in [("jua", base), ("rounded", rounded), ("arabic", arabic)]:
            path = Path(temp) / (label + ".ttf")
            font.save(path)
            paths.append(str(path))
        merged = Merger().merge(paths)

    names = merged["name"]
    for record in names.names:
        value = {1: "Jua Extended", 2: "Regular", 3: "JuaExtended-Regular",
                 4: "Jua Extended", 6: "JuaExtended-Regular",
                 16: "Jua Extended", 17: "Regular"}.get(record.nameID)
        if value:
            record.string = value.encode(record.getEncoding())
    output = BUILD / "JuaExtended.ttf"
    merged.save(output.with_suffix(".tmp"))
    output.with_suffix(".tmp").replace(output)


if __name__ == "__main__":
    build()
