# Vikarna

![The last train leaves at seven, in nine weights](documentation/vikarna-1.png)

Vikarna is a geometric sans for reading and for headlines. The name is Hindi for diagonal. The outside of every round letter is close to a circle, the space inside leans, and dots are squares standing on a corner.

![The letters on their grid](documentation/vikarna-2.png)

![Upright and italic](documentation/vikarna-3.png)

![Reading cut and headline cut](documentation/vikarna-4.png)

![Languages and signs](documentation/vikarna-5.png)

## Two families from one set of sources

- **Vikarna** has nine weights, upright and italic, and an optical size axis (`opsz`, 14 to 48). Small text gets sturdier strokes and more air, large text a finer and closer drawing.
- **Vikarna Title** is the large drawing on its own, in the same nine weights, for programs that cannot choose an optical size. It has a weight axis only.

From Thin to Bold, a line keeps its length when the weight changes, in both families. The two heaviest weights need more room: ExtraBold runs about 4 to 5 percent longer, Black about 7 to 10.

## What is in it

- 883 characters: the Google Fonts Latin Core, Plus, Vietnamese and priority African sets, pinyin, Sanskrit and Hindi in Latin letters, Azerbaijani
- Accents that attach to any letter, tabular figures, fractions, superscripts, slashed zero, marks for capitals, ₹ and arrows
- Alternates: `ss01` round E and square W, `ss02` the other a, `ss03` round y, `ss04` round b d p q at every size

It does not cover Cyrillic, Greek or Devanagari, and covers only part of the full African set.

## The drawing

Small letters, capitals and the full line are 540, 720 and 900 units high, a ratio of 3 to 4 to 5, on squares of 45 units. The italic leans one square across for every six up. The grid sets heights and angles. Stroke weight, overshoot, joins and spacing are corrected for the eye, and in text the circles are narrowed to 93 percent.

![Heights, corrections for the eye, the shared circle, points and handles](documentation/anatomy.png)

## Building

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./build.sh
```

The editable sources are the sixteen UFO masters and two designspace files in `sources/`. They open in any editor that reads UFO. `build.sh` compiles both families from them into `fonts/`: `variable`, `ttf` and `webfonts`.

The masters were first drawn by the geometry in `sources/letters.py`, `extras.py`, `more.py` and `pen.py`. `draw.sh` draws them again from that code. It overwrites the UFO files, and it needs the word list at `/usr/share/dict/words` that comes with macOS to space the letters.

## Known limits

- For outlined text, use the fixed weights. A variable font is made of overlapping parts, and an outline shows them.
- Capitals with stacked accents, as in Vietnamese or Yoruba, need a line height of 1.25 or more.
- Black headlines can be tightened to about -2 percent before letters start to touch.

## How it was made

**Vikarna was designed by Piyush Kumar and Aayush Kumar** through a geometric approach to type design.

The design process began with visual research, defining the proportions, typographic grid and structural principles of the letterforms. Each character was developed and refined to achieve consistency in stroke weight, optical balance, curves, counters and negative space.

The letterforms were developed through geometric construction, with careful refinement of Bézier curves, anchor points, spacing and kerning to ensure visual consistency and typographic balance across all weights and styles. Vikarna features original letterforms, without borrowing outlines from existing typefaces.

Piyush Kumar and Aayush Kumar designed Vikarna. They used AI tools to assist with documentation, build scripts and technical checks.

**References.** Inter set the height of the small letters, the sturdiness of Regular and the grey of a paragraph. Helvetica, Helvetica Neue and Futura were measured for scale. Three pictures of lettering were followed as ideas: their makers are not known to us. [documentation/DESIGN-RECORD.md](documentation/DESIGN-RECORD.md) says what was taken from each, what was not, and what cannot be known.

## Changelog

**Version 1.001, 24 December 2026**
- Black is clearly heavier than Bold, and ExtraBold sits between them. Both now run a little longer than the lighter weights
- Smoother curves inside the letters, in every weight
- The hook under ą ę į ų ǫ is redrawn as one curve
- Cleaner joins in ℓ, ₾ and other signs

**Version 1.000, 23 December 2026**
- First version of both families

## Licence

This Font Software is licensed under the SIL Open Font License, Version 1.1. The licence is in [OFL.txt](OFL.txt), and is also available with a FAQ at https://openfontlicense.org
