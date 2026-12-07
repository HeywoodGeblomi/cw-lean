import CWLean.Checker
import CWLean.Data.Best646
/-!
# Record: A(32,12,15) ≥ 646, witnessed by best646

The Boolean check is evaluated by `native_decide`, i.e. compiled code.
This trusts the Lean compiler and runtime: `#print axioms` shows the auxiliary axiom
`CW.best646_check._native.native_decide.ax_1_1`. This is NOT a certificate. For the kernel-checked certificate cite
`CW.K.best646.atLeast` in module `CWKernel.Best646.Main`.
-/
namespace CW
open CW.Data

theorem best646_check : checkCW 32 12 15 best646 = true := by native_decide

theorem best646_valid_native : IsCWCode 32 12 15 best646 := checkCW_sound best646_check

theorem best646_length : best646.length = 646 := by decide +kernel

theorem A_32_12_15_ge_646_native : AtLeast 32 12 15 646 :=
  best646_length ▸ atLeast_of_code best646_valid_native

end CW
