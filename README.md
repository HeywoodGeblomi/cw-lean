# cw-lean

A Lean 4 checker for constant-weight binary codes, with kernel-checked
certificates that a listed set of words is a valid code. The five codes
here each prove **A(32,12,15) ≥ 646**.

This is a "best found" result, not a new upper or lower bound on the
table: it ties the entry in Brouwer's table (D. Doering, 646) and is not
a new record. The word lists themselves live in
[HeywoodGeblomi/a32-12-15-641](https://github.com/HeywoodGeblomi/a32-12-15-641).

Core Lean 4 only (toolchain `leanprover/lean4:v4.35.0`). No Mathlib, no
Batteries. There are no `sorry`s.

## What it proves

* `CWLean/Spec.lean` defines the objects, in ordinary language:
  * `weight n x` is how many of the first `n` bits of `x` are 1.
  * `dist n x y` is how many of the first `n` bits differ (Hamming distance).
  * `IsCWCode n d w L` means every word of `L` is below `2^n` and has
    weight `w`, the words are pairwise distinct, and any two are at
    distance at least `d`.
  * `AtLeast n d w m` means some valid code has exactly `m` words. That
    is the statement `A(n,d,w) ≥ m`. The function `A` itself is not
    defined as a number.
  * `atLeast_of_code` turns a valid code `L` into `AtLeast n d w L.length`.
* `CWLean/Checker.lean` has a Boolean checker `checkCW n d w L` and a
  soundness theorem
  `checkCW_sound : checkCW n d w L = true → IsCWCode n d w L`.
  Popcount is computed with `Nat` operations (`x % 2`, `x / 2`) on
  Nat-encoded words, so the kernel's built-in arithmetic does the work.
* The certificates that count are in `CWKernel/<Code>/`. Each row of
  pairs is a theorem proved by `decide +kernel`. Those rows are chained
  in `Main.lean` into
  * `check : checkCW 32 12 15 L = true`
  * `valid : IsCWCode 32 12 15 L`
  * `atLeast : AtLeast 32 12 15 646`
* `CWLean/NegativeTests.lean` shows the checker rejects a duplicate word,
  a word of the wrong weight, a pair at distance 10, and a word at least
  `2^32`.

## Main theorems and axioms

For each of the five codes, the certificate theorem is
`CW.K.<name>.atLeast : AtLeast 32 12 15 646`.
`#print axioms` on those theorems, and on `valid` and `checkCW_sound`,
shows only `[propext, Quot.sound]`. That is the standard Lean
propositional-extensionality / quotient axiom set. Certificates only
count if nothing else appears.

**Cite the kernel certificates.** The theorems to cite are
`CW.K.<code>.atLeast` (for example `CW.K.best646.atLeast`, module
`CWKernel.Best646.Main`).

`CWLean/Records.lean` has an optional fast path,
`best646_valid_native` and `A_32_12_15_ge_646_native`, proved with
`native_decide`. That path trusts the compiler, adds an extra
`native_decide` axiom, and **does not count** as a certificate. It is
not part of the default build (see "How to build"); build it on purpose
with `lake build CWLeanRecords`.

To re-check the axiom lists of all six `CW.K.*.atLeast` theorems after
building them, run `lake env lean scripts/print_kernel_axioms.lean`. Each
line should read `[propext, Quot.sound]`.

## How to build

You need [elan](https://github.com/leanprover/elan) with Lean 4.35.0
(the `lean-toolchain` file pins it).

```
lake build
```

That builds the specification, the checker, the soundness proof and the
negative tests (all checked with `decide +kernel`, not `native_decide`).
It does **not** build the kernel certificates, and it does **not** build
`CWLean/Records.lean` (the `native_decide` fast path).

To build the optional `native_decide` fast path as well (it is its own
`lean_lib`, `CWLeanRecords`, and also builds `CWLean/Axioms.lean`, which
prints its axiom lists):

```
lake build CWLeanRecords
```

Nothing in `CWKernel/` imports `CWLean.Records`, so the kernel
certificates do not depend on it.

To build a kernel-checked certificate, one module at a time (this keeps
memory use down):

```
bash scripts/build_kernel.sh CWKernel/Best646 CWKernel.Best646
bash scripts/build_kernel.sh CWKernel/C646_ktl5k37 CWKernel.C646_ktl5k37
bash scripts/build_kernel.sh CWKernel/C646_r2l5k39 CWKernel.C646_r2l5k39
bash scripts/build_kernel.sh CWKernel/C646_r2l5k310 CWKernel.C646_r2l5k310
bash scripts/build_kernel.sh CWKernel/C646_r2l5k311 CWKernel.C646_r2l5k311
```

Each run takes about four to six minutes. A single `decide +kernel` over
all 208,335 pairs is not practical, which is why the proof is split into
one theorem per row.

To add a new word list:

```
python3 scripts/gen_lean_data.py WORDS.txt myname CWLean/Data/MyCode.lean
python3 scripts/gen_kernel_proof.py CWLean.Data.MyCode CW.Data myname 646 32 12 15 CWKernel/MyCode CWKernel.MyCode
bash scripts/build_kernel.sh CWKernel/MyCode CWKernel.MyCode
```

The generator does not check the file. A bad list will simply fail to
build.

## Check times

Times are for a sequential kernel build (13 parts plus `Main`) on the
machine that first ran these proofs, 2026-12-07:

| code | theorem | time |
|---|---|---|
| best646 | `CW.K.best646.atLeast` | about 265 s |
| ktl5k3_7 | `CW.K.c646_ktl5k3_7.atLeast` | 276 s |
| r2l5k3_9 | `CW.K.c646_r2l5k3_9.atLeast` | 279 s |
| r2l5k3_10 | `CW.K.c646_r2l5k3_10.atLeast` | 254 s |
| r2l5k3_11 | `CW.K.c646_r2l5k3_11.atLeast` | 344 s |

An independent `lake env leanchecker --fresh CWKernel.Best646.Main`
replay of the best646 certificate finished with exit 0 in 251 s. See
`RESULTS.md` for more.

A smaller entry, `CW.K.bch31_14_510.atLeast : AtLeast 31 12 14 510`
(`CWKernel/Bch31_14_510`), builds in about 38 s with 8 parallel jobs.
See `RESULTS.md`.

The checker has also passed a local-only test on a third-party 646 that
is not redistributed.

## Input files (sha256)

These are the sha256 hashes of the original word files, also recorded
in the generated Lean data files:

| Lean name | source file | sha256 |
|---|---|---|
| best646 | ktl5k3_6_k646.txt | 8d357fd935c9d6c599060d868e11cc67f3e24353ca3d961b21b180073e9a00cc |
| c646_ktl5k3_7 | ktl5k3_7_k646.txt | 995693857a491afe07122f7a3c82958ab3cd293e80dd1d9bcc0242c787b3ac14 |
| c646_r2l5k3_9 | r2l5k3_9_k646.txt | d90c5333d8d0581265ee8349012be55f793802645f67191e400e196c18180054 |
| c646_r2l5k3_10 | r2l5k3_10_k646.txt | 5d282445562dfcac8f0ef7a2b39a26c85adef8b114524c9841d26478d9106528 |
| c646_r2l5k3_11 | r2l5k3_11_k646.txt | e77ddef5f901a0aee03376769b9646d218e8dfb9dfb0c8e8c4b7badd1b0474ee |
| bch31_14_510 | witnesses/bch31_14_510.txt (rebuilt by scripts/gen_bch31_14.py) | 92fab95131c6df8e0e7341f38d3a18d145a71d6e43a3b22a6e1b692f2bc9ceb5 |

## License

MIT. See `LICENSE`.
