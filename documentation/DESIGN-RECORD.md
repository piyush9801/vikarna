# Where Vikarna came from

Vikarna was designed by Piyush Kumar and Aayush Kumar. Piyush Kumar gave the brief, chose the references, asked for a geometric drawing on a grid with a full range of weights and italics, and sent letters back for correction. Aayush Kumar helped direct the design.

It was made on 22 and 23 December 2026. On 24 December the Black was made stronger and the curves were refined. The outlines were written as geometry in code with AI tools, under their direction. The brief was a sans in the direction of Inter, or of the typeface the airline IndiGo uses, with more character of its own.

## In short

- **No borrowed outlines were found.** Every shape is calculated by the code in `sources/`. None of it opens another font, an image or a tracing.
- **Borrowed: proportions.** Small letters are 0.750 of the capitals, the same as Inter. That is a measured match.
- **Borrowed: ideas.** They are listed below.
- **Not proved: originality.** Resemblance can be measured. Independence cannot, least of all for outlines made with AI tools.

## What came from where

| Source | What Vikarna took | What it did not take | Licence of the source |
|---|---|---|---|
| Inter | Height of the small letters, sturdiness of Regular, grey of a paragraph | Outlines, spacing tables, kerning | OFL |
| Helvetica, Helvetica Neue, Futura | Measured for scale. No value could be traced to them | Outlines | Commercial |
| A picture of the word PERS | Wide letters beside narrow ones, full circles on stems, a round E as tall as the capitals (now the optional `ss01`) | Its upright stress, cut ends and leg of R | Maker and licence unknown |
| A picture of the word CIAO | The leaning space inside round letters. It was in the first drawings, was dropped, and came back after this picture | Its direction, which is the opposite, its hairlines and its cut A | Maker and licence unknown |
| A picture of the word race | Large, plain circles | Its hairlines, one-storey a and spacing | Maker and licence unknown |
| Calcula | Possibly the diamond dot. The recorded reason is the mark of the Devanagari reed pen, but this page had been seen earlier | Its square, interlocking letters | Commercial |
| The Romain du Roi grid, 1690s | The habit of placing letters on a grid | Its letters | Public domain |

The pictures are not in this repository, and no code reads them.

`sources/languages.txt` lists the alphabets of Latin-script languages. It was made from Google's language data (gflanguages, Apache License 2.0) and is used only to decide which pairs of letters can meet.

## Compared with other fonts

Twenty-four letters of version 1.001 were laid over the same letters in 1,581 fonts on one Mac. A value of 1.00 means the same shape.

| Pair | Shared ink |
|---|---|
| Helvetica Neue and Helvetica | 0.87 |
| Arial and Helvetica | 0.82 |
| Vikarna Black and its nearest neighbour, Bitstream Vera Sans Bold | 0.74 |
| Vikarna Black and Inter Bold | 0.70 |
| Futura Medium and Jost | 0.69 |
| Vikarna Regular and its nearest neighbour, Google Sans Flex | 0.66 |

No single letter passed 0.95. The measure was written for this project. It compares shapes, not origin, and knows only the fonts on that Mac.

## Not known

- What the AI tools had seen in training, and whether that shaped any letter
- Who made the PERS, CIAO and race pictures
- How close Vikarna is to fonts that were not on that Mac
- Whether the name is free as a trademark. The name checker at namecheck.fontdata.com showed no font called Vikarna or Vikarna Title. On 23 December 2026 the US register and TMview showed no mark for fonts under that name. That is a search, not a legal clearance
