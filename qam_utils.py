import numpy as np
# Náhrada MATLAB funkcií qammod / qamdemod (Communications Toolbox).
# Rovnaká konštelácia ako v MATLABe: štvorcová M-QAM, Gray kódovanie,
# bez normalizácie výkonu (body ±1, ±3, ±5, ±7).
# Napr. qammod([0,1,2,3],4) = [-1+1j, -1-1j, 1+1j, 1-1j], čo zodpovedá MATLABu.


def _gray2bin(g):
    b = g.copy()
    shift = g >> 1
    while np.any(shift):
        b ^= shift
        shift >>= 1
    return b


def qammod(x, M):
    x = np.asarray(x).astype(int)
    k = int(np.log2(M))
    sq = int(np.sqrt(M))
    kh = k // 2
    msb = x >> kh            # horné bity -> I (stĺpec)
    lsb = x & (sq - 1)       # dolné bity -> Q (riadok)
    col = _gray2bin(msb)
    row = _gray2bin(lsb)
    return (2 * col - (sq - 1)) + 1j * ((sq - 1) - 2 * row)


def qamdemod(y, M):
    y = np.asarray(y)
    k = int(np.log2(M))
    sq = int(np.sqrt(M))
    kh = k // 2
    col = np.clip(np.round((y.real + (sq - 1)) / 2), 0, sq - 1).astype(int)
    row = np.clip(np.round(((sq - 1) - y.imag) / 2), 0, sq - 1).astype(int)
    return ((col ^ (col >> 1)) << kh) | (row ^ (row >> 1))