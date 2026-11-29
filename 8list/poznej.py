# poznej.py — naučená síť pozná kostku z tvého obrázku
#
# JAK TO FUNGUJE — přečti si to dřív, než začneš opisovat
# ------------------------------------------------------
# Načte váhy z vahy.txt (udělal je uc.py), z obrázku udělá mřížku 8×8
# a spočítá šest y jako v neuron.py. Vypíše tip a u každého neuronu
# sloupec, jak moc říká „ano“: vidíš, kdo vyhrál a kdo byl druhý.
#
# Spuštění:  python poznej.py 5.bmp          (i víc souborů najednou)
#            python poznej.py 1.bmp 2.bmp 3.bmp 4.bmp 5.bmp 6.bmp
#
# >>> KÓD — tohle opisuješ
import math
import sys
import obrazek

w, b = obrazek.nacti_vahy("vahy.txt")

if len(sys.argv) > 1:
    soubory = sys.argv[1:]
else:
    soubory = [input("soubor (např. 5.bmp): ")]

for soubor in soubory:
    x = obrazek.mrizka(soubor)
    print("\n" + soubor)
    obrazek.ukaz(x)
    nejlepsi = 0
    nejvetsi_y = -1
    for k in range(6):
        z = b[k]
        for i in range(64):
            z = z + w[k][i] * x[i]
        y = 1 / (1 + math.exp(-z))
        print(f"   neuron pro {k + 1}: {y:.3f}  " + "#" * round(20 * y))
        if y > nejvetsi_y:
            nejvetsi_y = y
            nejlepsi = k + 1
    print(f"   TIP: {nejlepsi}")
# <<< KÓD
#
# VYSVĚTLENÍ — pro toho, kdo programuje poprvé
# --------------------------------------------
# obrazek.nacti_vahy("vahy.txt")
#     Vrátí dvojici (w, b) uloženou v uc.py. Když vahy.txt chybí, spusť
#     nejdřív python uc.py.
#
# for soubor in soubory:
#     Všechny soubory z příkazové řádky za sebou. Zbytek je neuron.py
#     bez náhodných vah: stejný vážený součet, stejný sigmoid, stejné
#     hledání největšího y.
#
# Co sledovat: u správně poznané kostky má vítěz y blízko 1 a ostatní
# blízko 0. Když jsou dva neurony blízko sebe (třeba 3 a 5 kolem 0,5),
# síť váhá: podívej se na mřížku, proč.
