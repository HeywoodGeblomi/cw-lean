#!/usr/bin/env python3
"""Rebuild the A(31,12,14) >= 510 witness (bch31_14_510.txt).

C = dual of the 2-error-correcting binary BCH code of length 31, written as the
trace code {(Tr(a*x^j + b*x^(3j)))_j : a, b in GF(32)}, GF(32) = GF(2)[x]/(x^5+x^2+1).
C has weights 0, 12, 16, 20, so any two words of a coset v + C are at distance >= 12.
The coset v = 0x0B000124 has weight enumerator 2x^6 + 82x^10 + 510x^14 + 390x^18 + 40x^22;
its 510 words of weight 14 form a (31,12,14) constant-weight code.
Bit j of a word (j = 0..30) is coordinate j. Words are written sorted, one hex word per line.

Usage: gen_bch31_14.py OUT.txt
"""
import sys
exp = [0] * 31; x = 1
for i in range(31):
    exp[i] = x; x <<= 1
    if x & 32: x ^= 0b100101
log = {exp[i]: i for i in range(31)}
def mul(a, b):
    return 0 if a == 0 or b == 0 else exp[(log[a] + log[b]) % 31]
def tr(a):
    s = 0; y = a
    for _ in range(5): s ^= y; y = mul(y, y)
    return s
C = set()
for a in range(32):
    for b in range(32):
        w = 0
        for j in range(31):
            if tr(mul(a, exp[j]) ^ mul(b, exp[(3 * j) % 31])): w |= 1 << j
        C.add(w)
assert len(C) == 1024
v = 0x0B000124
words = sorted(c ^ v for c in C if bin(c ^ v).count('1') == 14)
assert len(words) == 510
with open(sys.argv[1], 'w') as f:
    f.write('# A(31,12,14) >= 510: weight-14 words of the coset v + C, C = dual of the 2-error-correcting\n')
    f.write('# binary BCH code of length 31 (trace code {Tr(a x^j + b x^(3j))}, GF(32) via x^5+x^2+1),\n')
    f.write('# v = 0x0B000124 (bit j = coordinate j). Construction as in [CXY] / Brouwer table.\n')
    for w in words: f.write('%08X\n' % w)
print(f'{sys.argv[1]}: {len(words)} words')
