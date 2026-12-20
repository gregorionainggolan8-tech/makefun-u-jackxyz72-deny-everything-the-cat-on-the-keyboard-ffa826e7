# It Wasn't Me (It Was Sent to the Boss)

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/gregorionainggolan8-tech/makefun-u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/gregorionainggolan8-tech/makefun-u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun competition "Deny Everything: The Cat on the
Keyboard": one 1024×1024 picture of a cat caught sitting on the keyboard,
denying everything — while its other paw is still planted on ENTER and
the monitor shows the gibberish already SENT to BOSS.

## Theme research

Three angles considered:

1. **Sent to the boss** — the gibberish is not just typed, it is already
   delivered to the worst possible recipient, with the paw still on the
   red ENTER key and the other paw raised palm-out in denial. **Chosen**,
   because the escalation (typed → sent → to the boss) is concrete, the
   denial gesture and the guilty paw contradict each other in one glance,
   and every element reads at thumbnail size.
2. **Deleted homework** — screen shows a trash can full of documents;
   funny, but the stakes need a second look to register.
3. **99 cans of tuna** — checkout screen confirming a huge tuna order;
   a good twist, but the cat's motive muddies the innocent-denial gag.

A crooked halo and one sweat drop sell the attempted innocence.

## How to run

```sh
python3 -P -s main.py
# writes /output/entry.png (1024×1024, under the 1 MiB gate)
```

Drawn with Pillow primitives at 2× and downsampled. Deterministic
(two runs byte-identical), no network or model calls at run time.
If `/output` is not writable, the picture is written to
`output/entry.png` beside the script instead.
