import numpy as np
from qam_utils import qammod


def Transmitter(M, Block_Num, N, C):
    P = N + C
    ## Initalize Symbols, Unit Power
    Bits = np.random.randint(0, 2, N * Block_Num * int(np.log2(M)))
    k_bits = int(np.log2(M))
    Bits2 = np.zeros(len(Bits) // k_bits, dtype=int)
    for i in range(1, len(Bits) + 1, k_bits):
        Bits2[(i - 1) // k_bits] = int(''.join(str(x) for x in Bits[i - 1:i - 1 + k_bits]), 2)  # bin2dec(num2str(...))
    if M == 4:
        Bits3 = qammod(Bits2, M) * np.sqrt(0.5)
    if M == 16:
        Bits3 = qammod(Bits2, M) * np.sqrt(1 / 10)
    if M == 64:
        Bits3 = qammod(Bits2, M) * np.sqrt(1 / 42)
    ## Discrete Fresnel Transform at Transmitter
    # Construct Fresnel Matrix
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
    IDFnT0 = DFnT0.conj().T   # MATLAB: DFnT0'
    IDFnT1 = DFnT1.conj().T
    ## IDFnT
    Symbols = np.zeros((N, 1, Block_Num), dtype=complex)
    Block = 1
    if N % 2 == 0:
        for k in range(1, len(Bits3) + 1, N):
            Symbols[:, :, Block - 1] = IDFnT0 @ Bits3[k - 1:k - 1 + N].reshape(-1, 1)  # .' -> stĺpec
            Block = Block + 1
    if N % 2 == 1:
        for k in range(1, len(Bits3) + 1, N):
            Symbols[:, :, Block - 1] = IDFnT1 @ Bits3[k - 1:k - 1 + N].reshape(-1, 1)
            Block = Block + 1
    ## Cyclic Prefix
    S = np.eye(N)
    T = np.vstack([S[2 * N - P:N, :], S])   # MATLAB: [S(2*N-P+1:N,:);S]
    Symbols0 = np.zeros((P, 1, Block_Num), dtype=complex)
    for a in range(1, Block_Num + 1):
        Symbols0[:, :, a - 1] = T @ Symbols[:, :, a - 1]
    return Bits, Symbols0