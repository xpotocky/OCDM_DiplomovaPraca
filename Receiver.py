import numpy as np
from qam_utils import qamdemod


def Receiver(M, Block_Num, N, C, Equal, Symbols1, H0, SNR):
    # 1=ZF, 2=MMSE
    P = N + C
    R = np.hstack([np.zeros((N, P - N)), np.eye(N)])
    Symbols2 = np.zeros((N, 1, Block_Num), dtype=complex)
    ## Remove Cyclic Prefix
    for a in range(1, Block_Num + 1):
        Symbols2[:, :, a - 1] = R @ Symbols1[:, :, a - 1]
    ## Construct and Apply DFT matrix
    IFFT = np.zeros((N, N), dtype=complex)
    for a in range(1, N + 1):
        for b in range(1, N + 1):
            IFFT[a - 1, b - 1] = np.exp(1j * 2 * np.pi * (a - 1) * (b - 1) / N)
    IFFT = IFFT * 1 / np.sqrt(N)
    FFT = np.conj(IFFT)
    Symbols3 = np.zeros(Symbols2.shape, dtype=complex)
    # IDFT matrix normalised by 1/sqrt(N)
    for count in range(1, Block_Num + 1):
        sample = FFT @ Symbols2[:, :, count - 1]
        Symbols3[:, :, count - 1] = sample
    ## Construct and Compensate Zadoff-Chu Sequence
    Y = np.zeros((N, N), dtype=complex)
    if N % 2 == 0:
        for k in range(1, N + 1):
            Y[N - k, N - k] = np.exp(-1j * np.pi * k ** 2 / N)          # MATLAB: Y(N-k+1,N-k+1)
    if N % 2 == 1:
        for k in range(1, N + 1):
            Y[N - k, N - k] = np.exp(-1j * np.pi * k * (k + 1) / N)
    ## Construct Equalization matrix
    S = np.eye(N)
    T = np.vstack([S[2 * N - P:N, :], S])
    H = R @ H0 @ T
    D = FFT @ H @ IFFT  ## Diagonal Matrix
    if Equal == 1:
        G = np.linalg.inv(D)
    if Equal == 2:
        A = D.conj().T
        B = D @ D.conj().T + np.eye(N) / SNR
        G = np.linalg.solve(B.T, A.T).T
    ## Equalization
    Symbols4 = np.zeros(Symbols3.shape, dtype=complex)

    for count in range(1, Block_Num + 1):
        Symbols4[:, :, count - 1] = G @ Y @ Symbols3[:, :, count - 1]

    ## Apply IDFT
    Symbols5 = np.zeros(Symbols4.shape, dtype=complex)
    for count in range(1, Block_Num + 1):
        Symbols5[:, :, count - 1] = IFFT @ Symbols4[:, :, count - 1]
    ## Demodulation
    if M == 4:
        Symbols6 = qamdemod(Symbols5 / np.sqrt(1 / 2), M)
    if M == 16:
        Symbols6 = qamdemod(Symbols5 / np.sqrt(1 / 10), M)
    if M == 64:
        Symbols6 = qamdemod(Symbols5 / np.sqrt(1 / 42), M)
    Bitsre = np.zeros(N * Block_Num * int(np.log2(M)))
    start = 1
    for count in range(1, Block_Num + 1):
        for k in range(1, N + 1):
            dec = np.binary_repr(int(Symbols6[k - 1, 0, count - 1]), width=int(np.log2(M)))  # dec2bin(x,log2(M))
            for n in range(1, len(dec) + 1):
                Bitsre[start - 1] = float(dec[n - 1])  # str2double
                start = start + 1
    return Bitsre