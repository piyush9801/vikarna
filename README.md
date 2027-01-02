# Vikarna विकर्ण

**A free typeface for English and Hindi.** Nine weights with italics, for headlines and for long reading.

**[Download Vikarna](https://github.com/piyush9801/vikarna/releases/latest/download/Vikarna.zip)** · [See all files](https://github.com/piyush9801/vikarna/releases/latest) · [How to use it](#use-it)

![The name Vikarna in Hindi and in English](documentation/page/01-name.png)

## What it is

### One design, two scripts

Hindi and English share one stroke weight, one calm contrast and one diamond dot. The Hindi headline sits halfway between the small letters and the capitals.

![The word Hindi in English and in Hindi on one grid](documentation/page/02-heights.png)

### Round letters start as a circle

The outside is a circle and the space inside leans. *Vikarna* is Hindi for diagonal.

![The word good with a red circle behind each round letter](documentation/page/03-circle.png)

### Nine weights, from Thin to Black

![The last train, in nine weights in English and in Hindi](documentation/page/04-weights.png)

### And every weight in between

The variable font moves from 100 to 900 in one file.

![The word weight in Hindi and English, growing from Thin to Black and back](documentation/page/05-moving.gif)

### Italics in both scripts

The letters lean, and some change their shape, like the a.

![The word slant in English and in Hindi, upright and italic](documentation/page/06-italic.png)

## How the letters are built

### From circles, ovals and straight lines

Circles and ovals come first, then the straight strokes. The numbers are thousandths of the type size.

![The letters b and ka, built step by step from circles, ovals and straight lines](documentation/page/17-built.gif)

### English

Blue shows where a curve leaves its oval, so that it flows into the next stroke.

![The construction of R, a, g, the ampersand, 5 and 2, with their sizes](documentation/page/18-built-english.png)

### Hindi

The letters hang from one bar. The pen is heavier at the top left and lighter at the bottom.

![The construction of the Hindi letters tha, dha, gha, a, va and ha, with their sizes](documentation/page/19-built-hindi.png)

### Where the eye corrects the circle

Drawn as two plain ovals, the S leans back by 9.6 degrees. Its open ends are drawn wider, and it stands upright.

![The letter S as two plain ovals, then with wider open ends in blue](documentation/page/20-corrected.gif)

## What it does

### It carries a name across a platform

![A station sign for Chandni Chowk in Hindi and English](documentation/page/07-station.png)

### It keeps prices in line

Figures of one width, the rupee sign, and two languages in one row.

![A menu in Hindi and English with prices in rupees](documentation/page/08-menu.png)

### It stays clear in long text

Small text gets stronger strokes and more air by itself. Headlines get a finer drawing.

![A headline and a paragraph in English and in Hindi](documentation/page/09-read.png)

### Hindi letters join as you type

![Three pairs of Hindi letters and the joined letter each pair becomes](documentation/page/10-one.png)

### Sixty common joined letters

![Sixty joined Hindi letters](documentation/page/11-joined.png)

### The short i reaches the letter it belongs to

![Four Hindi words with the short i in colour](documentation/page/12-short-i.png)

### One र, four shapes

Alone, above the next letter, inside प and under ट.

![The letter ra in its four shapes](documentation/page/13-ra.png)

## All the letters

![The English alphabet and figures](documentation/page/14-english.png)

![The Hindi alphabet and figures](documentation/page/15-hindi.png)

### Many languages

In Devanagari: Hindi, Marathi, Nepali, Sanskrit, Konkani, Dogri and Bodo.

In Latin letters, Europe: English, Spanish, French, Portuguese, German, Italian, Dutch, Polish, Romanian, Czech, Hungarian, Swedish, Danish, Norwegian, Finnish, Catalan, Croatian, Slovak, Slovenian, Lithuanian, Latvian, Estonian, Icelandic, Irish, Welsh, Albanian, Basque, Galician and Maltese.

In Latin letters, Asia and Africa: Turkish, Vietnamese, Indonesian, Malay, Javanese, Filipino, Azerbaijani, Uzbek, Swahili, Hausa, Yoruba, Igbo, Oromo, Somali, Zulu, Xhosa, Afrikaans, Kinyarwanda, Shona, Wolof and Malagasy.

Greek and Cyrillic are not drawn yet.

![Ten languages by their own names](documentation/page/16-languages.png)

## Use it

1. **[Download Vikarna](https://github.com/piyush9801/vikarna/releases/latest/download/Vikarna.zip)** and open the folder.
2. For Word, PowerPoint and other office programs, install the files in `ttf`. If your program has a weight slider, install the ones in `variable`. Take one of the two folders, not both.
3. Choose **Vikarna** in your program. For large headlines in Word, PowerPoint and similar programs, use **[Vikarna Title](https://github.com/piyush9801/vikarna/releases/latest/download/VikarnaTitle.zip)**.

On a website, with the files from `fonts/webfonts`:

```css
@font-face {
  font-family: "Vikarna";
  src: url("Vikarna[opsz,wght].woff2") format("woff2");
  font-weight: 100 900;
}

body { font-family: "Vikarna", sans-serif; line-height: 1.56; }
```

It is free for personal and commercial work under the SIL Open Font License.

## Details

<details>
<summary><b>Two families from one set of sources</b></summary>

- **Vikarna** has nine weights, upright and italic, and an optical size axis (`opsz`, 14 to 48). Small text gets sturdier strokes and more air, large text a finer and closer drawing.
- **Vikarna Title** is the large drawing on its own, in the same nine weights, for programs that cannot choose an optical size. It has a weight axis only.

From Thin to Bold, an English line keeps its length when the weight changes, in both families. ExtraBold runs about 4 to 5 percent longer than Regular and Black about 8 to 10. A Hindi line grows step by step: Bold is about 5 to 6 percent longer, Black about 11 to 13.

</details>

<details>
<summary><b>What is in it</b></summary>

- 982 characters
- Latin: the Google Fonts Latin Core, Plus, Vietnamese and priority African sets, pinyin, Sanskrit and Hindi in Latin letters, Azerbaijani
- Devanagari: 99 characters with half letters and joined letters, and a short i in several hundred lengths, so that its arch ends above the letter it belongs to. The letters of Hindi, Marathi, Nepali, Konkani, Dogri, Bodo and Sanskrit are complete
- Accents that attach to any letter, tabular figures, fractions, superscripts, slashed zero, marks for capitals, ₹ and arrows
- Alternates: `ss01` round E and square W, `ss02` the other a, `ss03` round y, `ss04` b d p q whose stem melts into the bowl

It does not cover Cyrillic or Greek, and covers only part of the full African set. In Devanagari it leaves out the Vedic marks and a few letters and signs. By Google's language data these are ◌ऺ ◌ऻ ◌ॆ ◌ॊ ◌ॏ for Maithili, the same five with ऎ ऒ ॳ ॴ ॵ for Bhojpuri and Magahi, ऄ for Awadhi, and ॻ ॼ ॾ ॿ for Sindhi.

</details>

<details>
<summary><b>The drawing: grid, corrections and points</b></summary>

Small letters, capitals and the full line are 540, 720 and 900 units high, a ratio of 3 to 4 to 5, on squares of 45 units. The italic leans one square across for every six up. The grid sets heights and angles. Stroke weight, overshoot, joins and spacing are corrected for the eye, and in text the circles are narrowed to 93 percent.

The Devanagari takes the weight of its stems and its thin strokes from the Latin. Its thick side is where a reed pen has it, at the top left and the bottom right. Its headline is one unbroken bar at every weight and size.

![Heights, corrections for the eye, the shared circle, points and handles](documentation/anatomy.png)

</details>

<details>
<summary><b>Known limits</b></summary>

- For outlined text, use the fixed weights. A variable font is made of overlapping parts, and an outline shows them.
- Capitals with stacked accents, as in Vietnamese or Yoruba, need a line height of 1.25 or more.
- Black headlines can be tightened to about -2 percent before letters start to touch.
- For Hindi and mixed paragraphs, use automatic line spacing or a line height of 1.56. A fixed value of 1.2 can make vowel marks touch across lines.
- Devanagari must not be letterspaced: any added space breaks the headline.
- PowerPoint on the Mac shows the variable files in Thin only. Use the files in `ttf` there.
- The rare pairs ख्च, भ्च, म्च, च्झ, थ्झ and ध्झ show a small step or a thin line of white where they join, in some weights. In Black, ट्वु and छ्वु show a very thin line of white.
- Rare groups of three letters, such as ट्ट्य, ङ्ग्र, द्ध्य and ग्र्य, are written with a visible halant.
- The variable files are 2.2 to 4.2 MB, because the short i has many lengths in every weight. As web fonts they are 0.5 to 1 MB; subset by script to make them smaller.

</details>

<details>
<summary><b>Building the fonts</b></summary>

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./build.sh
```

The editable sources are UFO masters with designspace files: sixteen for the Latin in `sources/`, on 1,000 units, and thirty-six for the Devanagari in `sources/devanagari/`, on 2,000 units. They open in any editor that reads UFO. `build.sh` compiles the Latin, doubles it to 2,000 units, joins the Devanagari to it (`tools/devanagari/`) and writes both families into `fonts/`: `variable`, `ttf` and `webfonts`.

The Latin masters were first drawn by the geometry in `sources/letters.py`, `extras.py`, `more.py` and `pen.py`. `draw.sh` draws them again from that code. It overwrites the UFO files, and it needs the word list at `/usr/share/dict/words` that comes with macOS to space the letters.

The Devanagari masters are drawn by the code in `sources/devanagari/drawing/`, where each letter is the path of a pen. `draw-devanagari.sh` draws them again and overwrites the UFO files. How it works is written down in [its own page](sources/devanagari/drawing/README.md).

</details>

## How it was made

**Vikarna was designed by Piyush Kumar and Aayush Kumar** through a geometric approach to type design.

The design process began with visual research, defining the proportions, typographic grid and structural principles of the letterforms. Each character was developed and refined to achieve consistency in stroke weight, optical balance, curves, counters and negative space.

The letterforms were developed through geometric construction, with careful refinement of Bézier curves, anchor points, spacing and kerning to ensure visual consistency and typographic balance across all weights and styles. The Latin letterforms do not borrow outlines from existing typefaces.

**Devanagari.** We drew the letterforms for Vikarna, including the stroke endings, joins, numerals and the forms of ल and ळ.

Piyush Kumar and Aayush Kumar designed Vikarna. They used AI tools to assist with documentation, build scripts and technical checks.

**References.** Inter set the height of the small letters, the sturdiness of Regular and the grey of a paragraph. Helvetica, Helvetica Neue and Futura were measured for scale. Three pictures of lettering were followed as ideas: their makers are not known to us. [documentation/DESIGN-RECORD.md](documentation/DESIGN-RECORD.md) says what was taken from each, what was not, and what cannot be known.

## Changelog

**Version 1.204, 2 January 2027**
- New drawings of ठ, ध and घ. The neck of ठ stands to the right, like that of ट. The bowls of ध and घ are rounder. The letters joined from them follow: ठ्य ठ्ठ ट्ठ ठ्र, द्ध and द्घ
- Smoother curves in इ ई ज झ भ म ख ल ह, in the figures ३ ५ ६ ९, in the sign ू and in most half letters, above all half प, ष and स before न
- Small corners are gone from the italics of इ, ई and झ, and from the insides of G, e and c in Bold
- Lines keep their length
- On this page: how the letters are built

<details>
<summary><b>Earlier versions</b></summary>

**Version 1.203, 31 December 2026**
- Eighteen more Hindi letters join: छ्य ट्य ठ्य ड्य ढ्य ळ्य, ट्व ड्व छ्व, द्ग द्घ द्ब द्भ, ङ्क ङ्ग, ठ्ठ ळ्ळ and ह्ल, as in नाट्य, उद्घाटन and अद्भुत. Before, they showed a halant
- The short र of Marathi and Nepali, as in वाऱ्या and गर्‍यो
- A new १ with a small ring and its own leg, so that it is not taken for २
- Larger and stronger signs: the र above a letter, ि ी े ै, the dots, the moon and the halant
- इ, ई and झ are wider, with rounder bowls. The stem of ळ stands on its right ring
- Heavy English weights are more even: the level bars of E, the middle of S, the waist of 8, the right stroke of v, and capitals beside small letters
- Small faults repaired: hair-thin cuts in ख and ८ of Vikarna Title, the hook under द्वु, and the tail of ू under ह in Black
- Lines keep their length, except where a word has इ, ई, झ, १ or one of the new joined letters

**Version 1.202, 29 December 2026**
- Curves leave their stems more softly, as in n h m and u, and in the Hindi letters
- New drawings of a g s and S. The a is less thin where it joins, and the s stands upright
- b d p q keep their full stem at every size. The forms that headlines had before are in `ss04`
- English weights grow in even steps from Regular to Black. Bold is clearly bolder than SemiBold, and the level bars of heavy letters are stronger
- Places where strokes meet are less dark in heavy weights
- Hindi half letters join cleanly: झ before थ ध भ श, and क त फ य़ before ग, as in अफ़्ग़ान
- Small faults repaired in क ख इ झ ३ क्य, in half ज, in Q, and in the hook under Ḑ and ţ
- The raised dot of Catalan, as in col·legi, and the dotted i of Turkish have their own forms
- Lines of English run about 0.3 percent longer than in 1.200. Hindi lines keep their length

**Version 1.200, 28 December 2026**
- Calmer letters. The difference between thick and thin is smaller, in Hindi and in English, most of all in headlines
- Rounder Hindi letters. Every letter, sign, figure and joined letter was compared with established Hindi typefaces, and those that were built differently are redrawn: among them ज झ इ ए उ ऊ ऋ ड ङ, the figures ३ and ६, and the signs under द
- The thick side of the Hindi pen is now where a reed pen has it, at the top left and the bottom right
- Smoother curves. Every edge was measured for soft bends, and the bowls of ज झ इ ज्ञ, the figures ३ ९ and 2, and the rings of द्व and द्ध were redrawn
- The dot of क़ ख़ ग़ ज़ फ़ hangs under the bowl of the letter
- Half letters meet ज, as in सब्ज़ी and इज़्ज़त
- The letter alternates show their names again in the fixed fonts
- Lines can break in other places than in 1.103, because some letters have new widths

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

</details>

## Licence

This Font Software is licensed under the SIL Open Font License, Version 1.1. The licence is in [OFL.txt](OFL.txt), and is also available with a FAQ at https://openfontlicense.org
