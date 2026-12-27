# Vikarna

![The last train leaves at seven, in nine weights](documentation/vikarna-1.png)

Vikarna is a geometric sans for reading and for headlines, in Latin and Devanagari. The name is Hindi for diagonal (विकर्ण). The outside of every round letter is close to a circle, the space inside leans, and dots are squares standing on a corner. Both scripts share the same pen, the same stroke weights and the same diamond dot.

![The last train leaves at seven from platform five, in Hindi, in nine weights](documentation/vikarna-6.png)

![The letters on their grid](documentation/vikarna-2.png)

![Upright and italic](documentation/vikarna-3.png)

![Reading cut and headline cut](documentation/vikarna-4.png)

![Languages and signs](documentation/vikarna-5.png)

## Devanagari

![The word Devanagari, as wide as the page](documentation/devanagari-1-name.png)

![The Devanagari alphabet: vowels, consonants, joined and dotted letters, figures](documentation/devanagari-2-alphabet.png)

![Hindi text at three sizes](documentation/devanagari-3-text.png)

![The word for pen, with the path of the pen inside each letter](documentation/devanagari-4-pen.png)

![The Hindi headline sits halfway between small letters and capitals](documentation/devanagari-5-heights.png)

![The arch of the short i ends above the letter it belongs to](documentation/devanagari-6-short-i.png)

![Fifty joined letters](documentation/devanagari-7-joined.png)

![One ra in four shapes: alone, above, inside and under a letter](documentation/devanagari-8-ra.png)

![The Hindi words for light and heavy, in Thin and in Black](documentation/devanagari-9-light-heavy.png)

![The Hindi word for slope, upright and italic](documentation/devanagari-10-italic.png)

![Eight languages by their own names](documentation/devanagari-11-languages.png)

![Hindi and English in one paragraph](documentation/vikarna-7.png)

## Two families from one set of sources

- **Vikarna** has nine weights, upright and italic, and an optical size axis (`opsz`, 14 to 48). Small text gets sturdier strokes and more air, large text a finer and closer drawing.
- **Vikarna Title** is the large drawing on its own, in the same nine weights, for programs that cannot choose an optical size. It has a weight axis only.

From Thin to Bold, a line keeps its length when the weight changes, in both families. The two heaviest weights need more room: ExtraBold runs about 4 to 5 percent longer, Black about 7 to 10.

## What is in it

- 982 characters
- Latin: the Google Fonts Latin Core, Plus, Vietnamese and priority African sets, pinyin, Sanskrit and Hindi in Latin letters, Azerbaijani
- Devanagari: 99 characters with half letters and joined letters, and a short i in several hundred lengths, so that its arch ends above the letter it belongs to. The letters of Hindi, Marathi, Nepali, Konkani, Maithili, Dogri, Bodo and Sanskrit are complete
- Accents that attach to any letter, tabular figures, fractions, superscripts, slashed zero, marks for capitals, ₹ and arrows
- Alternates: `ss01` round E and square W, `ss02` the other a, `ss03` round y, `ss04` round b d p q at every size

It does not cover Cyrillic or Greek, and covers only part of the full African set. In Devanagari it leaves out the Vedic marks and a few letters: ऎ ऒ ॳ ॴ ॵ, which Google's language data lists for Bhojpuri and Magahi, ऄ for Awadhi, and ॻ ॼ ॾ ॿ for Sindhi.

## The drawing

Small letters, capitals and the full line are 540, 720 and 900 units high, a ratio of 3 to 4 to 5, on squares of 45 units. The italic leans one square across for every six up. The grid sets heights and angles. Stroke weight, overshoot, joins and spacing are corrected for the eye, and in text the circles are narrowed to 93 percent.

The Devanagari takes its stems, its thin strokes and the lean of its counters from the Latin. Its headline is one unbroken bar at every weight and size.

![Heights, corrections for the eye, the shared circle, points and handles](documentation/anatomy.png)

## Building

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./build.sh
```

The editable sources are UFO masters with designspace files: sixteen for the Latin in `sources/`, on 1,000 units, and thirty-six for the Devanagari in `sources/devanagari/`, on 2,000 units. They open in any editor that reads UFO. `build.sh` compiles the Latin, doubles it to 2,000 units, joins the Devanagari to it (`tools/devanagari/`) and writes both families into `fonts/`: `variable`, `ttf` and `webfonts`.

The Latin masters were first drawn by the geometry in `sources/letters.py`, `extras.py`, `more.py` and `pen.py`. `draw.sh` draws them again from that code. It overwrites the UFO files, and it needs the word list at `/usr/share/dict/words` that comes with macOS to space the letters.

The Devanagari masters are drawn by the code in `sources/devanagari/drawing/`, where each letter is the path of a pen. `draw-devanagari.sh` draws them again and overwrites the UFO files. How it works is written down in [its own page](sources/devanagari/drawing/README.md).

## Known limits

- For outlined text, use the fixed weights. A variable font is made of overlapping parts, and an outline shows them.
- Capitals with stacked accents, as in Vietnamese or Yoruba, need a line height of 1.25 or more.
- Black headlines can be tightened to about -2 percent before letters start to touch.
- For Hindi and mixed paragraphs, use automatic line spacing or a line height of 1.56. A fixed value of 1.2 can make vowel marks touch across lines.
- Devanagari must not be letterspaced: any added space breaks the headline.
- The variable files are 2.4 to 4.5 MB, because the short i has many lengths in every weight. For the web, subset by script.

## How it was made

**Vikarna was designed by Piyush Kumar and Aayush Kumar** through a geometric approach to type design.

The design process began with visual research, defining the proportions, typographic grid and structural principles of the letterforms. Each character was developed and refined to achieve consistency in stroke weight, optical balance, curves, counters and negative space.

The letterforms were developed through geometric construction, with careful refinement of Bézier curves, anchor points, spacing and kerning to ensure visual consistency and typographic balance across all weights and styles. The Latin letterforms do not borrow outlines from existing typefaces.

**Devanagari.** We used [Poppins](https://github.com/itfoundry/Poppins) as a visual reference alongside Mukta and Anek Devanagari when studying proportions and spacing. We drew the letterforms for Vikarna, including the stroke endings, joins, numerals and the forms of ल and ळ.

Piyush Kumar and Aayush Kumar designed Vikarna. They used AI tools to assist with documentation, build scripts and technical checks.

**References.** Inter set the height of the small letters, the sturdiness of Regular and the grey of a paragraph. Helvetica, Helvetica Neue and Futura were measured for scale. Three pictures of lettering were followed as ideas: their makers are not known to us. [documentation/DESIGN-RECORD.md](documentation/DESIGN-RECORD.md) says what was taken from each, what was not, and what cannot be known.

## Changelog

**Version 1.103, 27 December 2026**
- Cleaner drawings. Points a letter does not need are gone. The Devanagari masters now hold the drawn cubic curves, with points where a curve is highest, lowest, furthest left and furthest right
- Widths, spacing, kerning and line height are the same as in 1.102. No edge has moved by more than 2.5 thousandths of the size
- The variable fonts are about a sixth smaller

**Version 1.102, 27 December 2026**
- Both families now allow 1.56 times the type size between baselines, up from 1.40. This gives Hindi vowel marks more room. The same setting applies to Latin, so page breaks may change. Letter widths and kerning are unchanged.

**Version 1.101, 26 December 2026**
- The sign of र over ी, as in विद्यार्थी and पार्टी, now grows out of the upright. Before, it stopped just above the headline and left a small step beside it. Nothing else has changed

**Version 1.100, 26 December 2026**
- Devanagari in both families, upright and italic, in all nine weights
- New kerning for the Latin. Heavy letters no longer overlap when a program switches kerning off
- Curves of the Latin gone over again in every weight
- The fonts stand on 2,000 units instead of 1,000. Letters keep their size
- The line is taller, 1.4 times the size, to hold the signs above and below Devanagari

**Version 1.001, 24 December 2026**
- Black is clearly heavier than Bold, and ExtraBold sits between them. Both now run a little longer than the lighter weights
- Smoother curves inside the letters, in every weight
- The hook under ą ę į ų ǫ is redrawn as one curve
- Cleaner joins in ℓ, ₾ and other signs

**Version 1.000, 23 December 2026**
- First version of both families

## Licence

This Font Software is licensed under the SIL Open Font License, Version 1.1. The licence is in [OFL.txt](OFL.txt), and is also available with a FAQ at https://openfontlicense.org

Reference credit for Poppins Devanagari (Indian Type Foundry, designed by Ninad Kale) — Copyright 2020 The Poppins Project Authors, SIL Open Font License 1.1.
