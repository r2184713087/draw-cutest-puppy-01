# Strategy — Draw the Cutest Puppy

Entry for the make.fun bounty
[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
($2, 1 place paid, ends 2026-12-07 04:35 CST).

## Goal

Win a blind head-to-head judge that ranks on first-glance cuteness. The
image must read as "cute puppy" in under a second, with no text and no
ambiguity about what the animal is.

## Approach: draw it in code

`main.py` draws the puppy procedurally in pure Python (standard library
only: a small PNG encoder built on `zlib` + `struct`, no PIL, no network,
no copied artwork). The kit's brief says the puppy must be drawn by the
program and that a non-code-drawn image loses to any code-drawn one, so
every pixel comes from shapes the program computes.

## What makes it cute

- **Face-first composition:** a big golden puppy face fills the frame,
  front-facing, so the judge meets the eyes immediately.
- **Eyes:** oversized round eyes with white glints — the single strongest
  cuteness cue, kept perfectly symmetrical.
- **Ears:** long floppy brown ears framing the face, a classic puppy
  silhouette.
- **Markings:** a white forehead blaze and a light muzzle break up the
  gold and give the face character.
- **Expression:** rosy cheeks, a small dark nose, and a pink tongue out —
  happy, not neutral.
- **Props and setting:** a small red heart and a bone on green grass, warm
  peach sky with a sun and soft clouds. Bright, warm, child-book palette;
  nothing dark, busy, or scary.

## Determinism and limits

- Fixed 800×800 canvas, fixed palette, no randomness, no time or input
  dependence: two runs write byte-identical PNGs (verified locally,
  sha256 `4b6a6dba…`).
- Output is 10,682 bytes — well under the 1 MiB cap and the 1024×1024 cap.

## Run

```sh
python3 main.py   # writes /output/entry.png
```
