#spustanie= python ocdm.py
import numpy as np
import matplotlib.pyplot as plt
from Transmitter import Transmitter
from Channel import Channel
from Receiver import Receiver

N = 64; #Number of Subcarrier
L = 4; #Channel Length
Block_Num = 100; #Block Number
#M = 4; %Modulation QAM
C = 4; #Len Cyclic Prefix 
P = N + C;
loop_Num = 100;
S = np.eye(N);

T = np.vstack([S[2 * N - P:N, :], S]);
R = np.hstack([np.zeros((N, P - N)), np.eye(N)]);

# Simulacia v kazdom bode SNR bezi, kym sa nenazbiera aspon min_errors chybnych bitov
# a zaroven aspon min_bad realizacii kanala s chybou. Vsetkych Block_Num blokov jedneho
# behu ma rovnaky kanal, takze pri vysokom SNR prichadzaju chyby v davkach (jeden zly
# kanal pokazi naraz tisice bitov) a presnost urcuje hlavne pocet kanalov s chybou.
min_errors = 100     # pozadovany pocet chybnych bitov na bod
min_bad = 10         # pozadovany pocet realizacii kanala s aspon jednou chybou
min_loop = loop_Num  # minimalny pocet realizacii kanala na bod
max_loop = 5000      # maximalny pocet realizacii kanala na bod (poistka pri vysokom SNR)

errors = np.zeros((1, 11, 6))   # pocet chybnych bitov
bits = np.zeros((1, 11, 6))     # pocet prenesenych bitov
bad = np.zeros((1, 11, 6))      # pocet realizacii kanala s chybou
done = np.zeros(6, dtype=bool)  # krivka nemala ziadnu chybu -> vyssie SNR sa preskoci
names = ['ZF 4QAM', 'ZF 16QAM', 'ZF 64QAM', 'MMSE 4QAM', 'MMSE 16QAM', 'MMSE 64QAM']

for dB in range(0, 41, 4):
    SNR = 10 ** (dB / 10)
    count = 1
    for Equal in range(1, 3):
        for U in range(1, 4):
            M = 4 ** U
            if not done[count - 1]:
                loop = 0
                while (loop < min_loop or errors[0, dB // 4, count - 1] < min_errors
                       or bad[0, dB // 4, count - 1] < min_bad) and loop < max_loop:
                    Bits, Symbols0 = Transmitter(M, Block_Num, N, C)
                    H0, Symbols1 = Channel(Symbols0, L, N, Block_Num, SNR)
                    Bitsre = Receiver(M, Block_Num, N, C, Equal, Symbols1, H0, SNR)
                    chyby = np.sum(Bits != Bitsre)
                    errors[0, dB // 4, count - 1] += chyby
                    bits[0, dB // 4, count - 1] += len(Bits)
                    if chyby > 0:
                        bad[0, dB // 4, count - 1] += 1
                    loop = loop + 1
                    if loop % 1000 == 0:   # priebezny vypis pri dlhych bodoch
                        print(f'        ... {loop} realizacii, s chybou: {int(bad[0, dB // 4, count - 1])}',
                              flush=True)
                e = int(errors[0, dB // 4, count - 1])
                k = int(bad[0, dB // 4, count - 1])
                if e == 0:
                    done[count - 1] = True
                poznamka = '' if (e >= min_errors and k >= min_bad) else '  <- malo chyb (dosiahnuty max_loop)'
                print(f'{dB:2d} dB  {names[count - 1]:10s}  realizacii: {loop:5d}  s chybou: {k:4d}  '
                      f'chyb: {e:8d}  BER: {e / bits[0, dB // 4, count - 1]:.2e}{poznamka}', flush=True)
            count = count + 1

total = np.full((1, 11, 6), np.nan)   # body bez chyb ostanu NaN a nevykreslia sa
nonzero = errors > 0
total[nonzero] = errors[nonzero] / bits[nonzero]

plt.figure()
x = np.arange(0, 41, 4)
plt.plot(x, total[0, :, 0], 'bx-')
plt.plot(x, total[0, :, 1], 'rx-')
plt.plot(x, total[0, :, 2], 'gx-')
plt.plot(x, total[0, :, 3], 'b-')
plt.plot(x, total[0, :, 4], 'r-')
plt.plot(x, total[0, :, 5], 'g-')
plt.yscale('log')
plt.ylim([10 ** np.floor(np.log10(np.nanmin(total))), 1])  # spodna hranica podla najmensej BER
plt.xlabel('SNR(dB)')
plt.ylabel('Ber')
plt.legend(['OCDM/ZF 4QAM', 'OCDM/ZF 16QAM', 'OCDM/ZF 64QAM', 'OCDM/MMSE 4QAM', 'OCDM/MMSE 16QAM', 'OCDM/MMSE 64QAM'])
plt.box(True)
plt.show()