# Where Vikarna came from

Vikarna was designed by Piyush Kumar and Aayush Kumar. Piyush Kumar gave the brief, chose the references, asked for a geometric drawing on a grid with a full range of weights and italics, and sent letters back for correction. Aayush Kumar helped direct the design.

It was made on 22 and 23 December 2026. On 24 December the Black was made stronger and the curves were refined. The Devanagari was drawn from 23 to 26 December, and the Latin was kerned again. On 28 December the difference between thick and thin was made smaller in both scripts, and Hindi letters that were built differently from established typefaces were drawn again. On 29 December the curves were eased into their stems, a g s and S were drawn again, and the steps between the English weights were made even. The drawing code defines the outlines geometrically. The designers used AI tools to assist with documentation, build scripts and technical checks. The brief was a sans in the direction of Inter, or of the typeface the airline IndiGo uses, with more character of its own.

## In short

- **Latin: no borrowed outlines were found.** Every shape is calculated by the code in `sources/`. None of it opens another font, an image or a tracing.
- **Devanagari.** Piyush Kumar describes Poppins as a visual reference for the design. Vikarna’s drawing code defines the letter paths in [`akshar.py`](../sources/devanagari/drawing/akshar.py) and draws the strokes with `kalam.py`.
- **Borrowed in the Latin: proportions.** Small letters are 0.750 of the capitals, the same as Inter. That is a measured match.
- **Borrowed: ideas.** They are listed below.
- **Limits of comparison.** Measuring similarities between letters cannot establish how they were designed.

## What came from where

| Source | How it informed Vikarna | What was excluded | Licence of the source |
|---|---|---|---|
| Inter | Height of the small letters, sturdiness of Regular, grey of a paragraph | Outlines, spacing tables, kerning | OFL |
| Helvetica, Helvetica Neue, Futura | Measured for scale. No value could be traced to them | Outlines | Commercial |
| A picture of the word PERS | Wide letters beside narrow ones, full circles on stems, a round E as tall as the capitals (now the optional `ss01`) | Its upright stress, cut ends and leg of R | Maker and licence unknown |
| A picture of the word CIAO | The leaning space inside round letters. It was in the first drawings, was dropped, and came back after this picture | Its direction, which is the opposite, its hairlines and its cut A | Maker and licence unknown |
| A picture of the word race | Large, plain circles | Its hairlines, one-storey a and spacing | Maker and licence unknown |
| Calcula | Possibly the diamond dot. The recorded reason is the mark of the Devanagari reed pen, but this page had been seen earlier | Its square, interlocking letters | Commercial |
| Poppins Devanagari, by Indian Type Foundry and Ninad Kale | Visual reference for proportions and the placement of signs | The outlines, the strokes and their thick and thin, the dots, the numerals, the forms of ल and ळ | OFL, Copyright 2020 The Poppins Project Authors |
| Devanagari MT, Devanagari Sangam MN, Shree Devanagari 714, ITF Devanagari, Kohinoor Devanagari | Compared for the build of each Hindi letter: heights, widths, where strokes begin, end and meet, and the thick side of the pen | Outlines, spacing tables, kerning | Commercial, part of macOS |
| Poppins, Mukta and Anek Devanagari | References for comparing the spacing between letters | Outlines, spacing tables, kerning | OFL |
| The Romain du Roi grid, 1690s | The habit of placing letters on a grid | Its letters | Public domain |

The pictures are not in this repository, and no code reads them.

`sources/languages.txt` lists the alphabets of Latin-script languages. It was made from Google's language data (gflanguages, Apache License 2.0) and is used only to decide which pairs of letters can meet.

## Compared with other fonts

Twenty-four Latin letters of version 1.001 were laid over the same letters in 1,581 fonts on one Mac. A value of 1.00 means the same shape.

| Pair | Shared ink |
|---|---|
| Helvetica Neue and Helvetica | 0.87 |
| Arial and Helvetica | 0.82 |
| Vikarna Black and its nearest neighbour, Bitstream Vera Sans Bold | 0.74 |
| Vikarna Black and Inter Bold | 0.70 |
| Futura Medium and Jost | 0.69 |
| Vikarna Regular and its nearest neighbour, Google Sans Flex | 0.66 |

No single letter passed 0.95. The measure was written for this project. It compares shapes, not origin, and knows only the fonts on that Mac.

The Devanagari has not been laid over other fonts in this way.

## Not known

- Who made the PERS, CIAO and race pictures
- How close Vikarna is to fonts that were not on that Mac
- Whether the name is free as a trademark. The name checker at namecheck.fontdata.com showed no font called Vikarna or Vikarna Title. On 23 December 2026 the US register and TMview showed no mark for fonts under that name. That is a search, not a legal clearance
