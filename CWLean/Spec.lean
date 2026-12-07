/-!
# Constant-weight codes: specification

A binary word of length `n` is a natural number `x` with `x < 2^n`;
bit `i` of `x` (for `i < n`) is `x.testBit i`.

* `weight n x`  = number of positions `i < n` where bit `i` of `x` is 1.
* `dist n x y`  = number of positions `i < n` where `x` and `y` differ (Hamming distance).
* `IsCWCode n d w L` : every word of `L` lies below `2^n` and has weight `w`,
  the words of `L` are pairwise distinct, and any two words of `L` taken at
  different positions of the list are at distance at least `d`.
* `A(n,d,w)` is the largest size of such a code. We do not define it as a number;
  instead `AtLeast n d w m` says "there is a valid code with exactly `m` words",
  which is exactly the statement `A(n,d,w) ≥ m`.

Everything here is core Lean 4, no Mathlib.
-/

namespace CW

/-- Number of the first `n` bits of `x` that are 1. -/
def weight (n x : Nat) : Nat :=
  ((List.range n).filter (fun i => x.testBit i)).length

/-- Hamming distance between the first `n` bits of `x` and `y`. -/
def dist (n x y : Nat) : Nat :=
  ((List.range n).filter (fun i => x.testBit i != y.testBit i)).length

/-- `L` is a binary constant-weight code of length `n`, minimum distance `≥ d`,
weight `w`. -/
def IsCWCode (n d w : Nat) (L : List Nat) : Prop :=
  (∀ x ∈ L, x < 2 ^ n ∧ weight n x = w) ∧
  L.Nodup ∧
  L.Pairwise (fun x y => d ≤ dist n x y)

/-- `A(n,d,w) ≥ m`: some valid code has exactly `m` words. -/
def AtLeast (n d w m : Nat) : Prop :=
  ∃ L : List Nat, IsCWCode n d w L ∧ L.length = m

theorem dist_comm (n x y : Nat) : dist n x y = dist n y x := by
  unfold dist
  congr 1
  apply List.filter_congr
  intro i _
  cases x.testBit i <;> cases y.testBit i <;> rfl

/-- The record theorem: a valid code witnesses `A(n,d,w) ≥ L.length`. -/
theorem atLeast_of_code {n d w : Nat} {L : List Nat} (h : IsCWCode n d w L) :
    AtLeast n d w L.length := ⟨L, h, rfl⟩

/-- The usual "any two distinct codewords" reading follows from `IsCWCode`. -/
theorem IsCWCode.dist_ge {n d w : Nat} {L : List Nat} (h : IsCWCode n d w L)
    {x y : Nat} (hx : x ∈ L) (hy : y ∈ L) (hxy : x ≠ y) : d ≤ dist n x y := by
  have hp := h.2.2
  have key : ∀ (M : List Nat), M.Pairwise (fun x y => d ≤ dist n x y) →
      ∀ x ∈ M, ∀ y ∈ M, x ≠ y → d ≤ dist n x y := by
    intro M hM
    induction M with
    | nil => intro x hx; simp at hx
    | cons a t ih =>
      rw [List.pairwise_cons] at hM
      intro x hx y hy hxy
      simp only [List.mem_cons] at hx hy
      rcases hx with rfl | hx <;> rcases hy with rfl | hy
      · exact absurd rfl hxy
      · exact hM.1 y hy
      · rw [dist_comm]; exact hM.1 x hx
      · exact ih hM.2 x hx y hy hxy
  exact key L hp x hx y hy hxy

end CW
