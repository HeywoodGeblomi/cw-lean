-- Run: lake env lean scripts/print_kernel_axioms.lean
-- Expected: every theorem depends only on [propext, Quot.sound].
import CWKernel.Bch31_14_510.Main
import CWKernel.Best646.Main
import CWKernel.C646_ktl5k37.Main
import CWKernel.C646_r2l5k39.Main
import CWKernel.C646_r2l5k310.Main
import CWKernel.C646_r2l5k311.Main

#print axioms CW.K.bch31_14_510.atLeast
#print axioms CW.K.best646.atLeast
#print axioms CW.K.c646_ktl5k3_7.atLeast
#print axioms CW.K.c646_r2l5k3_9.atLeast
#print axioms CW.K.c646_r2l5k3_10.atLeast
#print axioms CW.K.c646_r2l5k3_11.atLeast
