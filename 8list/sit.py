# sit.py — síť se skrytou vrstvou: když jeden neuron na číslo nestačí
#
# JAK TO FUNGUJE
# --------------
# V uc.py je na každé číslo jeden neuron = jedna šablona. Dvojka
# s diagonálou zleva shora a dvojka s diagonálou zprava shora jsou dvě
# různé šablony a jeden neuron umí jen jednu z nich (když se naučí obě,
# plete si dvojku se čtyřkou, protože čtyřka má obě diagonály).
# Řešení: mezi vstupy a šest výstupních neuronů vložit vrstvu 12 „skrytých“
# neuronů. Každý skrytý neuron se naučí poznávat něco (jednu diagonálu,
# střed, sloupec…) a výstupní neurony jejich odpovědi skládají: dvojka =
# „levá diagonála NEBO pravá diagonála, a NE střed“. Učení je stejné
# (chyba × vstup), jen se chyba výstupu nejdřív rozpočítá mezi skryté
# neurony — tomu se říká backpropagation (zpětné šíření chyby).
#
# Tenhle soubor neopisuješ, jen spouštíš. Učení trvá pár sekund.
#
# Spuštění:  python sit.py kostky2.txt 2_naopak.bmp
#            (první soubor = data, další = obrázky k poznání; bez
#             argumentů se učí z kostky.txt a jen vypíše úspěšnost)
#
# >>> KÓD
import math
import random
import sys
import obrazek

soubor_dat = "kostky.txt"
obrazky = []
for arg in sys.argv[1:]:
    if arg.endswith(".txt") and not obrazky:
        soubor_dat = arg
    else:
        obrazky.append(arg)

data = obrazek.nacti_data(soubor_dat)
print("obrázků k učení:", len(data), "ze souboru", soubor_dat)

SKRYTYCH = 12
lr = 0.3
epochy = 200
random.seed(1)


def sigmoid(z):
    if z < -500:
        return 0.0
    return 1 / (1 + math.exp(-z))


def vpred(x):
    """Vstup → skrytá vrstva h (12 čísel) → výstup y (6 čísel)."""
    h = []
    for j in range(SKRYTYCH):
        z = b1[j]
        for i in range(64):
            z = z + w1[j][i] * x[i]
        h.append(sigmoid(z))
    y = []
    for k in range(6):
        z = b2[k]
        for j in range(SKRYTYCH):
            z = z + w2[k][j] * h[j]
        y.append(sigmoid(z))
    return h, y


def tip(y):
    nejlepsi = 0
    for k in range(6):
        if y[k] > y[nejlepsi]:
            nejlepsi = k
    return nejlepsi + 1


# váhy: vstupy → skryté (12 × 64), skryté → výstupy (6 × 12), malá náhodná čísla
w1 = [[random.uniform(-0.5, 0.5) for i in range(64)] for j in range(SKRYTYCH)]
b1 = [0.0] * SKRYTYCH
w2 = [[random.uniform(-0.5, 0.5) for j in range(SKRYTYCH)] for k in range(6)]
b2 = [0.0] * 6

for epocha in range(epochy):
    random.shuffle(data)
    spravne = 0
    for x, cislo in data:
        h, y = vpred(x)
        if tip(y) == cislo:
            spravne += 1
        # chyba výstupních neuronů (jako v uc.py)
        chyba2 = []
        for k in range(6):
            cil = 1 if cislo == k + 1 else 0
            chyba2.append(cil - y[k])
        # chyba skrytých neuronů: kolik z chyby výstupů jde na jejich účet
        chyba1 = []
        for j in range(SKRYTYCH):
            soucet = 0
            for k in range(6):
                soucet = soucet + w2[k][j] * chyba2[k]
            chyba1.append(h[j] * (1 - h[j]) * soucet)
        # posun vah: chyba × vstup, v obou vrstvách
        for k in range(6):
            for j in range(SKRYTYCH):
                w2[k][j] = w2[k][j] + lr * chyba2[k] * h[j]
            b2[k] = b2[k] + lr * chyba2[k]
        for j in range(SKRYTYCH):
            if chyba1[j] != 0:
                for i in range(64):
                    w1[j][i] = w1[j][i] + lr * chyba1[j] * x[i]
                b1[j] = b1[j] + lr * chyba1[j]
    if (epocha + 1) % 25 == 0 or epocha == 0:
        print(f"epocha {epocha + 1:3}:  správně {spravne:3} z {len(data)}   ({100 * spravne / len(data):.0f} %)")

for soubor in obrazky:
    x = obrazek.mrizka(soubor)
    h, y = vpred(x)
    print("\n" + soubor)
    obrazek.ukaz(x)
    for k in range(6):
        print(f"   neuron pro {k + 1}: {y[k]:.3f}  " + "#" * round(20 * y[k]))
    print(f"   TIP: {tip(y)}")
# <<< KÓD
#
# VYSVĚTLENÍ — jen pro zvědavé
# ---------------------------
# def vpred(x):
#     Vlastní funkce (leden): dva vážené součty za sebou. Nejdřív 12
#     skrytých neuronů ze 64 vstupů, pak 6 výstupních z 12 skrytých.
#
# chyba1
#     Skrytý neuron j nese část chyby každého výstupu, úměrnou váze
#     w2[k][j], kterou na něj výstup spoléhá. h * (1 − h) je sklon
#     sigmoidu: neuron, který je „rozhodnutý“ (h blízko 0 nebo 1), se
#     už skoro nemění.
#
# [[… for i in range(64)] for j in range(SKRYTYCH)]
#     Generátorový zápis seznamu (prosinec): totéž co dva vnořené for
#     s append, na jeden řádek.
#
# Zkus: SKRYTYCH = 2 (nestačí) a 30 (stačí, ale pomalejší). epochy = 50.
