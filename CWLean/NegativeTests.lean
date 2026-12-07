import CWLean.Checker
import CWLean.Data.Best646
/-!
# Negative tests: lists the checker must reject

Small isolated cases are checked in the kernel (`decide +kernel`, no compiler
trust). Each one also pins down which part of the check fails.
The best646-based mutants are also kernel-checked: the bad word is put first,
so the short-circuiting `&&` rejects within the first row.
-/
namespace CW.Neg
open CW CW.Data

-- weight 15 words used below
-- a = bits 0..14, b = bits 5..19 (share 10 ones -> distance 10),
-- c = bits 15..29 (disjoint from a -> distance 30)
def a : Nat := 0x00007FFF
def b : Nat := 0x000FFFE0
def c : Nat := 0x3FFF8000

-- sanity: the good small code is accepted
example : checkCW 32 12 15 [a, c] = true := by decide +kernel

-- 1. duplicate word
def dupList : List Nat := [a, c, a]
example : checkCW 32 12 15 dupList = false := by decide +kernel
example : wordsOK 32 15 dupList = true := by decide +kernel  -- fails only on pairs
example : ¬ IsCWCode 32 12 15 dupList := by
  intro h; have := h.2.1; simp [dupList, a, c] at this

-- 2. wrong weight (16 ones)
def heavyList : List Nat := [a, 0xFFFF0000]
example : checkCW 32 12 15 heavyList = false := by decide +kernel
example : wordsOK 32 15 heavyList = false := by decide +kernel

-- 3. a pair at distance 10
def closeList : List Nat := [a, b]
example : popcount 32 (a ^^^ b) = 10 := by decide +kernel
example : checkCW 32 12 15 closeList = false := by decide +kernel
example : wordsOK 32 15 closeList = true := by decide +kernel
example : checkCW 32 10 15 closeList = true := by decide +kernel  -- fine at d = 10

-- 4. a word ≥ 2^32 whose low 32 bits still have weight 15 (bit 32 + bits 0..14)
def bigList : List Nat := [0x100007FFF, c]
example : popcount 32 0x100007FFF = 15 := by decide +kernel
example : checkCW 32 12 15 bigList = false := by decide +kernel
example : pairsOK 32 12 bigList = true := by decide +kernel  -- fails only on the range check

-- best646 mutants (kernel)
def w0 : Nat := best646.head!
example : checkCW 32 12 15 (w0 :: best646) = false := by decide +kernel          -- duplicate
example : checkCW 32 12 15 (0xFFFF0000 :: best646.tail) = false := by decide +kernel -- wrong weight
-- a weight-15 word sharing exactly 10 ones with w0: drop 5 ones of w0, add 5 zeros
def nearW0 : Nat :=
  let ones  := (List.range 32).filter (fun i => w0.testBit i)
  let zeros := (List.range 32).filter (fun i => !w0.testBit i)
  let drop  := (ones.take 5).foldl (fun s i => s + 2 ^ i) 0
  let add   := (zeros.take 5).foldl (fun s i => s + 2 ^ i) 0
  w0 - drop + add
example : popcount 32 nearW0 = 15 ∧ popcount 32 (w0 ^^^ nearW0) = 10 := by decide +kernel
example : checkCW 32 12 15 (nearW0 :: best646) = false := by decide +kernel        -- distance 10
example : checkCW 32 12 15 ((w0 + 2 ^ 32) :: best646.tail) = false := by decide +kernel -- ≥ 2^32
example : wordsOK 32 15 ((w0 + 2 ^ 32) :: best646.tail) = false := by decide +kernel

end CW.Neg
