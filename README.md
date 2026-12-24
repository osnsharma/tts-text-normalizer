# tts-text-normalizer

Rewrite written text into what a speech synthesiser should say, and leave alone anything that cannot be read aloud unambiguously.

```
$ python3 demo.py
written: Your order of 2kg of coffee ships on 24 Dec 2026 at 3:30pm.
spoken:  Your order of two kilograms of coffee ships on the twenty fourth of December two thousand twenty six at three thirty p m.
rewrites: 3, left alone: 0

written: It costs ₹1,299.50, and 12.5% of that is tax on 250g packs.
spoken:  It costs one thousand two hundred ninety nine rupees fifty paise, and twelve point five percent of that is tax on two hundred fifty grams packs.
rewrites: 3, left alone: 0

written: Dr. Rao confirmed the 1st slot, about 3.2km from the depot.
spoken:  doctor Rao confirmed the first slot, about three point two kilometres from the depot.
rewrites: 3, left alone: 0

written: Use the code SAVE20 before 2027-01-31, e.g. on orders over Rs. 500.
spoken:  Use the code SAVE20 before the thirty first of January two thousand twenty seven, for example on orders over five hundred rupees.
rewrites: 3, left alone: 0

written: See St. John or Main St. for the 2nd pickup point.
spoken:  See St. John or Main St. for the second pickup point.
rewrites: 1, left alone: 2

the last line in detail:
written: See St. John or Main St. for the 2nd pickup point.
spoken:  See St. John or Main St. for the second pickup point.
rewrites:
  ordinal              '2nd'        -> 'second'
left alone:
  ambiguous-abbreviation 'St.'        could be Saint or Street; left as written
  ambiguous-abbreviation 'St.'        could be Saint or Street; left as written

reading the spoken text again changes nothing:
  True
```

No dependencies, no API key. Python 3.9 or newer, standard library only.

## The rules, in order

Order is the design. A rule only ever sees what earlier rules left behind, so a date is read before its day number can be read as a bare number, and a currency amount is read before the integer rule can take it apart.

| Written | Spoken | Rule |
| --- | --- | --- |
| `₹1,299.50` | one thousand two hundred ninety nine rupees fifty paise | currency |
| `$12.05` | twelve dollars five cents | currency |
| `Rs. 500` | five hundred rupees | currency-word |
| `12.5%` | twelve point five percent | percent |
| `3:30pm` | three thirty p m | time |
| `9:00 am` | nine o'clock a m | time |
| `24 Dec 2026` | the twenty fourth of December two thousand twenty six | date-named |
| `2027-01-31` | the thirty first of January two thousand twenty seven | date-iso |
| `2kg` | two kilograms | unit |
| `1st` | first | ordinal |
| `Dr.` | doctor | abbreviation |
| `1024` | one thousand twenty four | integer |

Units cover `kg`, `g`, `km`, `cm`, `mm`, `ms`, `gb` and `mb`, with a singular form for a value of one.

## What it refuses to guess

`St.` is Saint or Street, and a fraction like `1/2` is one half or the second of January. Reading either one wrong is worse than leaving a full stop in the audio, so both are left exactly as written and reported as warnings.

That refusal has to survive the rest of the pipeline, which is the one subtle part of this code: text that has been refused is swapped for a marker that no later rule can match, and put back untouched at the end. Without that, `1/2` would come out as "one slash two" a rule later, which is the worst of both outcomes: still wrong, and now confidently wrong.

## Checking it

The demo ends by reading its own output back through the normaliser. Nothing changes on the second pass, which is the property that matters in a pipeline that may normalise twice.

Every rewrite is returned with the text it replaced, so a caller can log what the synthesiser was told, and a warning list carries everything that was left alone.

## Command line

```
$ python3 -m ttsnorm say --text "Your ₹1,299.50 order of 2kg ships on 24 Dec 2026 at 3:30pm." --trace
written: Your ₹1,299.50 order of 2kg ships on 24 Dec 2026 at 3:30pm.
spoken:  Your one thousand two hundred ninety nine rupees fifty paise order of two kilograms ships on the twenty fourth of December two thousand twenty six at three thirty p m.
rewrites:
  currency             '₹1,299.50'  -> 'one thousand two hundred ninety nine rupees fifty paise'
  time                 '3:30pm'     -> 'three thirty p m'
  date-named           '24 Dec 2026' -> 'the twenty fourth of December two thousand twenty six'
  unit                 '2kg'        -> 'two kilograms'
```

Without `--trace` the command prints only the spoken sentence. `--strict` makes it exit 1 when anything was left alone, which is the form a build step wants: a warning that fails the build is a warning someone fixes.

## Layout

```
ttsnorm/numbers.py    integers, decimals and ordinals as words
ttsnorm/rules.py      the ordered rules, the currency and unit tables, the ambiguity list
ttsnorm/normalize.py  applying the rules, the trace, the protection of refused text
ttsnorm/cli.py        say
demo.py               the run printed above
```

## Tests

```
$ python3 -m unittest discover -s tests -p 'test_*.py'
Ran 68 tests in 0.004s

OK
```

68 tests: the number and ordinal tables, every rule including its singular and plural forms and its refusal paths, a product code left intact, idempotence, the trace covering every change, and the CLI including `--strict` exit codes.

## What it does not do

- English only, and one variety of it: no "and" between hundreds and tens, and years read as numbers ("two thousand twenty six") rather than "twenty twenty six".
- No context. It cannot tell "St." apart by looking at the next word, so it refuses both cases rather than being right half the time.
- No SSML, prosody or phonemes. This decides words, not how they sound.
- No Indian digit grouping: `1,00,000` is not understood as one lakh. Written as `100000` it reads correctly as one hundred thousand.
