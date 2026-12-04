import numpy as np


def Channel(Symbols0, L, N, Block_Num, SNR):
    P = N + L
    ## Construct Channel Matrix
    h = (1 / np.sqrt(2 * L)) * (np.random.randn(L) + 1j * np.random.randn(L))
    H0 = np.zeros((P, P), dtype=complex)  # Preallocating for speed, H0 is the P by P matrix have the (i,j)th entry h(i-j)
    H1 = np.zeros((P, P), dtype=complex)  # Preallocating for speed, H1 is the P by P matrix have the (i,j)th entry h(P+i-j)
    a = 1
    while a < P + 1:  # generate the channel matrces
        b = 1
        while b < P + 1:
            if a - b < 0 or a - b > L - 1:
                H0[a - 1, b - 1] = 0
            else:
                H0[a - 1, b - 1] = h[a - b]          # MATLAB: h(a-b+1)
            if P + a - b < 0 or P + a - b > L - 1:
                H1[a - 1, b - 1] = 0
            else:
                H1[a - 1, b - 1] = h[P + a - b]      # MATLAB: h(P+a-b+1)
            b = b + 1
        a = a + 1
    nr = np.random.randn(P, 1, Block_Num)
    ni = np.random.randn(P, 1, Block_Num)
    Noise = (np.sqrt(2) / 2) * (nr + 1j * ni)

    Symbols1 = np.zeros((P, 1, Block_Num), dtype=complex)
    for a in range(1, Block_Num + 1):
        Insertion1 = Symbols0[:, :, a - 1]
        if a == 1:
            Insertion2 = np.zeros((P, 1), dtype=complex)
        else:
            Insertion2 = Symbols0[:, :, a - 2]
        Symbols1[:, :, a - 1] = H0 @ Insertion1 + H1 @ Insertion2 + (1 / np.sqrt(SNR)) * Noise[:, :, a - 1]
    return H0, Symbols1