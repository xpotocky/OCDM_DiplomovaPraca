# Simulácia OCDM v Pythone a GNU Radio

Simulácia bitovej chybovosti (BER) modulácie OCDM vo frekvenčne selektívnom
Rayleighovom kanáli. Porovnáva ekvalizéry ZF a MMSE pre 4-QAM, 16-QAM a 64-QAM
pri SNR od 0 do 40 dB. Ide o prepis simulácie z MATLABu so zachovanou štruktúrou
(praktická časť diplomovej práce). Rovnaká simulácia je pripravená aj ako
flowgraph pre GNU Radio Companion.

## Spustenie v Pythone

Potrebný je Python 3 s knižnicami numpy a matplotlib:

```
pip install numpy matplotlib
python ocdm.py
```

Skript priebežne vypisuje výsledky pre každý bod SNR a na konci vykreslí graf BER.

## Simulácia v GNU Radio

Súbor `OCDM_ZF_MMSE.grc` je flowgraph pre GNU Radio 3.10. Vysielač, kanál
a prijímač sú v ňom vlastné bloky typu Embedded Python Block prepísané zo súborov
`Transmitter.py`, `Channel.py` a `Receiver.py`. Ich kód je uložený priamo
v .grc súbore, takže flowgraph nepotrebuje ďalšie súbory z repozitára.

Spustenie: otvoriť súbor v GNU Radio Companion a kliknúť na Run, alebo z terminálu:

```
grcc OCDM_ZF_MMSE.grc
python3 OCDM_ZF_MMSE.py
```

Grafické rozhranie obsahuje:
- posuvník SNR (0 až 40 dB) a prepínač ekvalizéra ZF/MMSE, oba sa dajú meniť počas behu,
- tlačidlo Reset Error Counters, ktoré vynuluje počítadlá chýb,
- počítadlá Bit Errors, BER a Total Bits,
- konšteláciu prijatých symbolov po ekvalizácii,
- spektrum vysielaného signálu.

Poznámky:
- po každej zmene SNR alebo ekvalizéra treba stlačiť Reset Error Counters,
  inak sa výsledky z rôznych nastavení zmiešajú,
- kanál sa mení každých 100 blokov a chyby prichádzajú v dávkach, preto je
  hodnota BER orientačná; presné krivky BER dáva `ocdm.py`,
- rád modulácie (4, 16 alebo 64) sa nastavuje v premennej `M` a jeho zmena
  vyžaduje reštart flowgraphu,
- prijímač dostáva frekvenčnú odozvu kanála priamo z bloku kanála,
  teda pozná kanál dokonale.

## Súbory

- `ocdm.py` – hlavný skript; v každom bode SNR beží, kým nenazbiera aspoň
  100 chybných bitov a 10 realizácií kanála s chybou
- `Transmitter.py` – vysielač: náhodné bity, QAM, IDFnT, cyklický prefix
- `Channel.py` – Rayleighov viaccestný kanál (4 cesty) a šum
- `Receiver.py` – prijímač: odstránenie prefixu, ekvalizácia ZF/MMSE, demodulácia
- `qam_utils.py` – QAM modulácia a demodulácia (náhrada funkcií qammod/qamdemod z MATLABu)
- `FresnelRe.py` – variant prijímača z pôvodného MATLAB kódu, hlavný skript ho nepoužíva
- `ocdm_100_chyb.py` – staršia verzia hlavného skriptu, ktorá sa zastaví už po 100 chybných bitoch
- `OCDM_ZF_MMSE.grc` – flowgraph tej istej simulácie pre GNU Radio Companion
