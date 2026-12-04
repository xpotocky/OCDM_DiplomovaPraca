# Simulácia OCDM v Pythone

Simulácia bitovej chybovosti (BER) modulácie OCDM vo frekvenčne selektívnom
Rayleighovom kanáli. Porovnáva ekvalizéry ZF a MMSE pre 4-QAM, 16-QAM a 64-QAM
pri SNR od 0 do 40 dB. Ide o prepis simulácie z MATLABu so zachovanou štruktúrou
(praktická časť diplomovej práce).

## Spustenie

Potrebný je Python 3 s knižnicami numpy a matplotlib:

```
pip install numpy matplotlib
python ocdm.py
```

Skript priebežne vypisuje výsledky pre každý bod SNR a na konci vykreslí graf BER.

## Súbory

- `ocdm.py` – hlavný skript; v každom bode SNR beží, kým nenazbiera aspoň
  100 chybných bitov a 10 realizácií kanála s chybou
- `Transmitter.py` – vysielač: náhodné bity, QAM, IDFnT, cyklický prefix
- `Channel.py` – Rayleighov viaccestný kanál (4 cesty) a šum
- `Receiver.py` – prijímač: odstránenie prefixu, ekvalizácia ZF/MMSE, demodulácia
- `qam_utils.py` – QAM modulácia a demodulácia (náhrada funkcií qammod/qamdemod z MATLABu)
- `FresnelRe.py` – variant prijímača z pôvodného MATLAB kódu, hlavný skript ho nepoužíva
- `ocdm_100_chyb.py` – staršia verzia hlavného skriptu, ktorá sa zastaví už po 100 chybných bitoch
