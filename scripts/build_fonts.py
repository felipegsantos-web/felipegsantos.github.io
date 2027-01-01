#!/usr/bin/env python3
"""Builds the two WOFF2 files of Archivo in assets/fonts/ from the official variable font (SIL OFL 1.1, no Reserved Font Name).

Source (google/fonts on GitHub, ofl/archivo): Archivo[wdth,wght].ttf
Kept: weights 400 to 800 and widths 62 to 100 (text at 100, titles at 62), as one variable font.
Two files, so that most pages load only the first:
  archivo-latin.woff2      Basic Latin, Latin-1 (all Spanish letters), general punctuation, euro, minus
  archivo-latin-ext.woff2  Latin Extended-A and the comma-below letters (Babeș-Bolyai, Mărgărit, Hungarian names)
Kerning against the space is removed: Archivo tightens "P y" and "y V" so much that "PP y Vox" loses its word spaces.

Usage: python3 scripts/build_fonts.py SOURCE_DIR   (needs: pip install fonttools brotli)
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

SOURCE = "Archivo[wdth,wght].ttf"
AXES = {"wght": (400, 800), "wdth": (62, 100)}
FILES = {
    "archivo-latin.woff2": "U+0020-007E,U+00A0-00FF,U+2013-2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+202F,U+20AC,U+2190-2193,U+2212",
    "archivo-latin-ext.woff2": "U+0100-017F,U+0218-021B",
}
SPACES = {"space", "uni00A0", "nbspace", "uni202F"}


def unicodes(spec):
    out = []
    for part in spec.split(","):
        lo, _, hi = part[2:].partition("-")
        out.extend(range(int(lo, 16), int(hi or lo, 16) + 1))
    return out


def unkern_spaces(font):
    """Take the space out of every kerning pair, as first and as second glyph."""
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if st.__class__.__name__ != "PairPos":
                continue
            keep = [i for i, g in enumerate(st.Coverage.glyphs) if g not in SPACES]
            if st.Format == 1:
                st.PairSet = [st.PairSet[i] for i in keep]
                for ps in st.PairSet:
                    ps.PairValueRecord = [r for r in ps.PairValueRecord if r.SecondGlyph not in SPACES]
                    ps.PairValueCount = len(ps.PairValueRecord)
                st.PairSetCount = len(st.PairSet)
            else:
                for g in SPACES:
                    st.ClassDef2.classDefs.pop(g, None)
                    st.ClassDef1.classDefs.pop(g, None)
            st.Coverage.glyphs = [st.Coverage.glyphs[i] for i in keep]


def main(src, dest):
    for out, spec in FILES.items():
        font = instancer.instantiateVariableFont(TTFont(Path(src) / SOURCE), AXES)
        unkern_spaces(font)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.name_IDs = [0, 1, 2, 3, 4, 6, 13, 14]  # keep the copyright and license notices
        opts.notdef_outline = True
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=unicodes(spec))
        sub.subset(font)
        target = Path(dest) / out
        subset.save_font(font, target, opts)
        print(f"{out}: {target.stat().st_size / 1024:.1f} KB, {len(font.getBestCmap())} characters")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "assets" / "fonts")
