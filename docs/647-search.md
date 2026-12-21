# The A(32,12,15) ≥ 647 search: search space, methods, and negative result

Status: **closed, negative.** No 647-word code was found. The raw 647 sprint was
shut down on 2026-12-07 in favor of formal verification. Nothing in this note
bounds the true value of A(32,12,15); it records what was searched and what
was observed.

This note summarizes results recorded elsewhere. The search logs and notes it
draws on are local to the working box and are not part of this repository, so
the figures below are reported as recorded there, not re-run here.

## 1. Target and background

* A(32,12,15) is the largest set of length-32 binary words of weight 15 with
  pairwise Hamming distance at least 12. Equivalently, any two of the
  15-element subsets overlap in at most 9 positions.
* On 2026-12-05 HeywoodGeblomi/a32-12-15-641 published a verified 641-word
  code. On 2026-12-06 Andries Brouwer replied that someone else had already
  submitted a 646-word code (D. Doering, listed in Brouwer's table), so the
  next target became 647.
* On 2026-12-06 the team found verified 646-word codes of its own, which tie
  the table entry and are not a new record. This repository holds
  kernel-checked certificates for five of them (`README.md`, `RESULTS.md`).
* The 647 search ran on 2026-12-06 and 2026-12-07 and was closed on
  2026-12-07.

## 2. Search space

**Where the 646s were built from.** The team's 646s were not found by local
search around the earlier 641. They were built from a 572-word weight-15
layer of a coset of the extended BCH code [32,11,12] (`lay5`), by an
exhaustive scan of all C(32,15) = 565,722,720 weight-15 words for words with
at most 3 conflicts against that layer (pool of 84,972 words), followed by a
fixed-k minimum-conflict tabu search. Each 646 keeps 505–513 layer words and
adds 133–141 patch words.

**The seven published 646s share one coset.** The seven 646-word codes
published in HeywoodGeblomi/a32-12-15-641 (`best646.txt`, the four codes in
`codes_646/`, and the two in `contrib/test-e/`) all have only odd pairwise
overlaps. For weight-15 words, all overlaps odd means the code lies in a
single coset of a doubly-even self-orthogonal code. For these seven, that
code is a doubly-even [32,15,8] code, and all seven lie in the *same* coset
of it. That coset contains exactly 17,252 weight-15 words, so each of the
seven is a 646-vertex independent set in one conflict graph on 17,252
vertices. (Re-checked for this note on 2026-12-21 from the seven published
files: 0 even-overlap pairs in each, difference span of dimension 15 with
weights in {0, 8, 12, 16, 20, 24}, one common coset, 17,252 weight-15 words.)

**Two-coset pools.** Later searches also used pools that are unions of two
coset slices. Two recorded examples: one of 34,580 weight-15 words (17,252 +
17,328) and one of 34,504 (17,252 + 17,252).

**Scope limit.** The all-odd, single-coset structure describes the seven
published 646s and the 572-word layer. It is not a legality condition, and it
does not cover every valid code, so the graph on 17,252 vertices is a
restriction of the search space, not the whole space.

## 3. Methods attempted and recorded outcomes

All outcomes below are heuristic search results unless stated otherwise.
None of them is a proof that no 647 exists.

| Method | Recorded outcome |
|---|---|
| Fixed-k tabu search on larger pools (words with up to 4 conflicts against the layer; up to 7 against a 646; the union of such pools around all five 646s) | stalled at 646 with exactly one conflicting pair remaining |
| Tabu search restricted to codes invariant under the layer's C5 | reached 642, not 646 |
| Exact maximum for codes invariant under ΓL(1,32) (order 155) | 558 |
| Exact re-solves of regions of up to about 230 words removed from a 646 | no gain |
| Tabu search on the 34,580-word two-coset pool, targeting k = 647 | best\_conf\_at\_k = 1 after 107,180,032 iterations; no conflict-free 647 |
| Tabu search on a 34,504-word two-coset pool | k = 647, best\_conf\_at\_k = 1 after 164,333,900 iterations |
| Tabu search on a second 34,504-word two-coset pool built from the 572-word layer | only ran k = 630 (461,627,392 iterations, best\_conf\_at\_k = 1); no k = 647 run is logged for it |
| Large-neighbourhood search (CP-SAT destroy-and-rebuild, destroyed regions up to 450 words) on two-coset pools | stayed at size 646 |
| CP-SAT extension of best646 by up to 3-conflict words (846 extra words) | best 646, upper bound 719, 1500 s, not proven optimal |
| Delsarte LP bound on the Johnson scheme J(32,15) | about 2511.3 (all overlaps); about 1462.4 and about 1296.1 for odd-overlap restrictions. All far above 647, so no LP obstruction (a floating-point LP, not an exact certificate) |

The recurring pattern: searches aimed at 647 kept stalling with exactly one
conflicting pair left. The detached, checkpointed long run started on
2026-12-06 at 20:13 ET; its last log line is 2026-12-07 at 12:01 ET, and no
"found 647" file was written.

Not recorded: a complete enumeration of the search space, and any exhaustive
proof that a 647 is impossible.

## 4. Pivot to formal verification

On 2026-12-07 the raw 647 sprint was shut down, and the work moved to
building a Lean certificate verifier. The same day,
HeywoodGeblomi/cw-lean v0.1.0 was released with kernel-checked certificates
(`decide +kernel`, axioms only `[propext, Quot.sound]`) that five of the
published 646-word codes are valid, i.e. `CW.K.<code>.atLeast : AtLeast 32 12 15 646`.
These certify the 646 lower bound that the table already lists. They say
nothing about 647.

## 5. Third-party data

No third-party 646H code data is included in this note or in this
repository: no word lists, tables, or dumps. The only word of that data named
here is `A1B96495`.
