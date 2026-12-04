import numpy as np
from qam_utils import qamdemod

def FresnelRe(M, Block_Num, N, C, unused, Symbols0, H0, unused1):
    P = N + C;
    R = np.hstack([np.zeros((N, P - N)), np.eye(N)])
    Symbols2 = np.zeros((N, 1, Block_Num)); 
    for a in range(1, Block_Num + 1):
        Symbols2[:, :, a - 1] = R @ Symbols0[:, :, a - 1]

    IFFT = np.zeros((N, N), dtype=complex)
    for a in range(1, N + 1):
        for b in range(1, N + 1):
            IFFT[a - 1, b - 1] = np.exp(1j * 2 * np.pi * (a - 1) * (b - 1) / N)

    IFFT = IFFT / np.sqrt(N);
    FFT = np.conj(IFFT.T);
    ## DFnT
    DFnT0 = np.zeros((N, N), dtype=complex)
    DFnT1 = np.zeros((N, N), dtype=complex)
    if N % 2 == 0:
        for m in range(1, N + 1):
            for n in range(1, N + 1):
                DFnT0[m - 1, n - 1] = np.sqrt(1 / N) * np.exp(-1j * np.pi / 4) * np.exp(1j * np.pi * (m - n) ** 2 / N)
    if N % 2 == 1:
        for m in range(1, N + 1):
            for n in range(1, N + 1):
                DFnT1[m - 1, n - 1] = np.sqrt(1 / N) * np.exp(-1j * np.pi / 4) * np.exp(1j * np.pi * (m - n + 0.5) ** 2 / N)
    Symbols3 = np.zeros((N, 1, Block_Num), dtype=complex)
    for count in range(1, Block_Num + 1):
        Symbols3[:, :, count - 1] = DFnT0 @ Symbols2[:, :, count - 1]
    ## Equalization
    S = np.eye(N)
    T = np.vstack([S[2 * N - P:N, :], S])
    H = R @ H0 @ T
    D = FFT @ H @ IFFT
    Symbols4 = np.zeros((N, 1, Block_Num), dtype=complex)
    for count in range(1, Block_Num + 1):
        Symbols4[:, :, count - 1] = Symbols3[:, :, count - 1] / np.diag(D).reshape(-1, 1)
    ## Demodulation
    if M == 4:
        Symbols5 = qamdemod(Symbols4 / np.sqrt(1 / 2), M)
    if M == 16:
        Symbols5 = qamdemod(Symbols4 / np.sqrt(1 / 10), M)
    if M == 64:
        Symbols5 = qamdemod(Symbols4 / np.sqrt(1 / 42), M)
    Bitsre = np.zeros(N * Block_Num * int(np.log2(M)))
    start = 1
    for count in range(1, Block_Num + 1):
        for k in range(1, N + 1):
            # Rovnako ako v origináli: dec2bin bez šírky a "start" sa nikdy neinkrementuje
            dec = np.binary_repr(int(Symbols5[k - 1, 0, count - 1]))
            for n in range(1, len(dec) + 1):
                Bitsre[start - 1] = float(dec[n - 1])
    return Bitsre
