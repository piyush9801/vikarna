# The code that draws the Devanagari

These files draw the thirty-six Devanagari masters in `sources/devanagari/`: nine weights, each in a reading cut and a headline cut, upright and italic. The UFO files there are what the code writes. `build.sh` needs only the UFO files.

```bash
./draw-devanagari.sh          # from the top of the repository: draws all masters again and overwrites them
./build.sh
```

To change a letter, change its path in `akshar.py`, draw the masters again and build. A change made by hand in the UFO files works too, but it is lost the next time the code draws them.

If a letter has changed its shape, measure the room between Hindi words and brackets, quotes and stops again, and build once more:

```bash
./draw-devanagari.sh signs
./build.sh
```

Drawn again with the versions in `requirements.txt`, all thirty-six masters come out exactly as they are here. The two `signs` files do not: they were first measured on a font with 1,000 units and doubled. Measured again on the finished font, 99 of 100 values lie within 2 units of 2,000 and the largest difference is 30. Letters that need nearly the same room share one value, and the measuring sorts some of them into other groups.

## What each file does

| File | What it holds |
|---|---|
| `akshar.py` | Every letter and sign as the path of a hand, in hundredths of the height |
| `kalam.py` | The pen: how thick a stroke is in each direction, and how strokes end and meet |
| `hand.py` | Strokes that turn and change their weight along the way, as in ज, झ and इ |
| `match.py` | Gives each letter the same points in all eighteen drawings, so that a variable font can run through them |
| `deva.py` | Places the letters in font units, in each weight and cut |
| `arms.py` | How far the arm of each half letter reaches into the next letter |
| `space.py` | The white around each letter |
| `glyphs.py` | Puts letters together: vowel signs, dots, ra below, conjuncts, the headline; writes the OpenType rules |
| `draw.py` | Draws everything and writes the UFO files and the designspace |
| `signs.py` | Measures the finished font and writes `signs.fea`: the room between a Hindi word and the Latin signs beside it |
| `outline.py` | Lines and curves |
| `tidy.py` | Leaves each piece of a letter the fewest points that hold its shape in all eighteen drawings, with points where a curve is highest, lowest, furthest left and furthest right |
| `whole.py` | Looks at a letter as one shape, and gives strokes that end hidden inside another stroke a plain end |

The UFO files hold cubic curves, as they are drawn. `tools/devanagari/grid.py` puts their points on whole units and, when a font is built, turns them into the quadratic curves of a TrueType file.

The comma comes from `sources/letters.py`, so it is the same as in the Latin.

## The numbers in `data/`

| File | What it holds |
|---|---|
| `space.json` | White at the left and right of each letter, for each weight and cut |
| `arms.json` | Length and cut of the arms of the half letters |
| `even.json` | Small changes of stroke weight that give the heavy weights an even grey |
| `room.json` | Pieces of headline for places where two syllables would run into each other |
| `splits.json` | In how many curves each piece of a stroke is drawn, the same in every weight |
| `apart.json` | Half letters and letters that no arm can join: they stand apart with clear air between them |
| `pair-counts.json` | How often 3,458 pairs of letters stand side by side, counted in Hindi interface texts. They decide how long the arm of a half letter must be, and which letter pairs get an arch of the short i that fits closely. The file holds counts only, no text |

These numbers were found by drawing the letters, measuring them and looking at them. The scripts that did the measuring are not included. Nothing here needs them.

## Where it comes from

[Poppins](https://github.com/itfoundry/Poppins) was a visual reference for Devanagari proportions. The designers also looked at Mukta and Anek Devanagari when considering spacing. The drawing process uses the paths in `akshar.py` and the pen defined in `kalam.py`. `draw.py` does not load a Poppins font file. `signs.py` measures the built Vikarna font.

Poppins reference credit — Copyright 2020 The Poppins Project Authors, SIL Open Font License 1.1.

Piyush Kumar and Aayush Kumar designed Vikarna. They used AI tools to assist with documentation, build scripts and technical checks.

All of it is under the SIL Open Font License 1.1, like the rest of this repository.
