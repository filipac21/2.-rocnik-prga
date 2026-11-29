# neuron.py — šest neuronů se 64 vstupy hádají kostku (zatím bez učení)
#
# JAK TO FUNGUJE — přečti si to dřív, než začneš opisovat
# ------------------------------------------------------
# V PRGA-07 měl neuron jeden vstup: y = sigmoid(w * x + b). Dnes má 64
# vstupů (políčka mřížky), takže vážený součet je
#     z = w[0]*x[0] + w[1]*x[1] + … + w[63]*x[63] + b
# a to se píše cyklem for. Neuronů je šest, jeden pro každé číslo na
# kostce: neuron pro 1 má říct „ano“ (y blízko 1) jen u jedničky.
# Odpověď sítě je číslo toho neuronu, který říká „ano“ nejvíc.
# Váhy jsou dnes náhodné, takže síť hádá. Učení je v uc.py.
#
# Spuštění:  python neuron.py 3.bmp
#
# >>> KÓD — tohle opisuješ
import math
import random
import sys
import obrazek

if len(sys.argv) > 1:
    soubor = sys.argv[1]
else:
    soubor = input("soubor (např. 3.bmp): ")

x = obrazek.mrizka(soubor)            # 64 vstupů: 0 nebo 1
obrazek.ukaz(x)

w = []                                # váhy: 6 neuronů, každý 64 náhodných čísel
b = []                                # posuny: 6 čísel
for k in range(6):
    vahy = []
    for i in range(64):
        vahy.append(random.uniform(-1, 1))
    w.append(vahy)
    b.append(0)

nejlepsi = 0                          # který neuron zatím vede
nejvetsi_y = -1                       # a jak moc říká „ano“
for k in range(6):
    z = b[k]
    for i in range(64):
        # DOPLŇ 1 (jeden řádek): k z přičti součin váhy a vstupu, w[k][i] * x[i]
        pass  # ← smaž pass a napiš sem řádek DOPLŇ 1
    y = 1 / (1 + math.exp(-z))        # sigmoid: z → číslo mezi 0 a 1
    print(f"neuron pro {k + 1}:  z = {z:7.2f}   y = {y:.3f}   " + "#" * round(20 * y))
    if y > nejvetsi_y:                # vede ten, kdo říká „ano“ nejvíc
        nejvetsi_y = y
        nejlepsi = k + 1
print("Tip sítě:", nejlepsi, "  (váhy jsou náhodné, takže hádá)")
# <<< KÓD
#
# VYSVĚTLENÍ KAŽDÉHO ŘÁDKU — pro toho, kdo programuje poprvé
# ------------------------------------------------------------
# w = [] … w.append(vahy)
#     w je seznam šesti seznamů: w[0] jsou váhy neuronu pro jedničku
#     (64 čísel), w[5] neuronu pro šestku. w[k][i] je i-tá váha k-tého
#     neuronu. random.uniform(-1, 1) dá náhodné desetinné číslo.
#
# z = b[k]  /  for i in range(64):  z = z + w[k][i] * x[i]
#     Vážený součet: začni posunem, pak 64× přičti váha krát vstup.
#     Stejný vzor jako s = s + x v PRGA-07. Bílé políčko (x[i] = 0)
#     nepřidá nic, ať je váha jakákoli.
#
# y = 1 / (1 + math.exp(-z))
#     Sigmoid z PRGA-07: velké z → y blízko 1 („ano“), záporné z → blízko 0.
#
# "#" * round(20 * y)
#     Sloupec z mřížek jako v PRGA-07: y = 1 dá 20 mřížek.
#
# if y > nejvetsi_y:
#     Hledání největšího: nejvetsi_y začíná na −1, takže první neuron vždy
#     vyhraje a další ho musí překonat. Po cyklu je v nejlepsi číslo
#     neuronu s největším y. Totéž dělá max(), ale tohle vidíš.
#
# Zkus: spusť třikrát. Pokaždé jiný tip, protože váhy jsou pokaždé jiné.
# Zkus: w[k][i] = 0 pro všechny → všechna y jsou 0,5 → vyhraje neuron 1.
