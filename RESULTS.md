# Results (local run, 2026-12-07, box clock America/New_York)

Toolchain: Lean 4.35.0 (`leanprover/lean4:v4.35.0`, commit eb6cafb7), core only, no Mathlib/Batteries.
`sorry` count: 0 (search over all `.lean` files).

## Kernel-checked certificates (decide +kernel, no native_decide)

Axioms for every `CW.K.<code>.atLeast` / `.valid`: `[propext, Quot.sound]`.

| code | theorem | kernel build time (13 parts + Main, sequential) |
|---|---|---|
| best646 | `CW.K.best646.atLeast : AtLeast 32 12 15 646` | about 265 s (Part0 38 s + 227 s) |
| ktl5k3_7_k646 | `CW.K.c646_ktl5k3_7.atLeast` | 276 s |
| r2l5k3_9_k646 | `CW.K.c646_r2l5k3_9.atLeast` | 279 s |
| r2l5k3_10_k646 | `CW.K.c646_r2l5k3_10.atLeast` | 254 s |
| r2l5k3_11_k646 | `CW.K.c646_r2l5k3_11.atLeast` | 344 s |

Independent replay: `lake env leanchecker --fresh CWKernel.Best646.Main`
re-checked the whole best646 certificate from the `.olean` files: exit 0
in 251 s.

Cost is about 1.2 ms per pair in the kernel. One `decide +kernel` over all
208,335 pairs is not practical: it grows faster than linearly (100 words
11.7 s, 150 words 104 s), so the proof uses one theorem per row of pairs.

The checker also passes a local-only test on a third-party 646 that is
not redistributed.

## Other entries: A(31,12,14) ≥ 510 (2026-12-14)

| code | theorem | kernel build |
|---|---|---|
| bch31_14_510 | `CW.K.bch31_14_510.atLeast : AtLeast 31 12 14 510` | 11 parts + Main; `lake build CWKernel.Bch31_14_510.Main` with 8 parallel jobs (including CWLean.Spec and CWLean.Checker): 37.8 s wall, 126.6 s user + 18.8 s sys CPU, peak RSS 1093 MB for the largest single process |

510 words, 129,795 pairs (about 1.1 ms of CPU per pair, in line with best646).
Axioms of `atLeast` and `valid`: `[propext, Quot.sound]`.
Independent replay: `lake env leanchecker --fresh CWKernel.Bch31_14_510.Main` exited 0 in 173 s.
Python cross-check (independent of Lean): 510 distinct words, all of weight 14
and below 2^31, and all 129,795 pairs at distance ≥ 12 (minimum 12).

Witness: the 510 weight-14 words of the coset `0x0B000124 + C`, where `C` is the
dual of the 2-error-correcting BCH code of length 31 (weights 0, 12, 16, 20).
`python3 scripts/gen_bch31_14.py witnesses/bch31_14_510.txt` rebuilds the word file.
This is the construction Brouwer's table credits for this entry ([CXY]). It
matches the listed lower bound and claims nothing beyond it.

## Optional native fast path (does NOT count)

`CW.best646_valid_native`, `CW.A_32_12_15_ge_646_native`:
`[propext, Quot.sound, CW.best646_check._native.native_decide.ax_1_1]`;
about 2 s. This trusts the compiler and is not a certificate.

## Negative tests (`CWLean/NegativeTests.lean`, all kernel-checked)

Rejected: a duplicate word, a weight-16 word, a pair at distance 10, and
a word ≥ 2^32 whose low 32 bits still have weight 15 — both as short
lists and as best646 mutants.

## Python cross-check

The independent Python verifier in the a32-12-15-641 work tree reported
PASS for each of the five input files (646 words, minimum distance 12).
