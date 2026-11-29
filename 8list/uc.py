# uc.py — učení: síť si váhy najde sama z obrázků v kostky.txt
#
# JAK TO FUNGUJE — přečti si to dřív, než začneš opisovat
# ------------------------------------------------------
# Trénovací data: kostky.txt, každý obrázek jako mřížka 8×8 a správné
# číslo. Síť začíná s nulovými vahami. Pak pořád dokola (epochy):
#   1. vezmi obrázek, spočítej všech šest y (jako v neuron.py),
#   2. každý neuron měl říct cíl: 1, když je to jeho číslo, jinak 0,
#   3. chyba = cil − y  (kladná = měl říct víc, záporná = měl říct míň),
#   4. každou váhu posuň o lr * chyba * x[i]: u černých políček (x = 1)
#      směrem k cíli, bílá políčka (x = 0) se nehnou; posun b o lr * chyba.
# To je celé učení. lr (learning rate) říká, jak velký krok udělat.
# Po každé epoše program vypíše, kolik obrázků síť trefila. Na konci
# uloží váhy do vahy.txt (čte je poznej.py) a vytiskne mapu vah:
# kde má každý neuron kladné váhy (tam čeká tečky) a kde záporné.
#
# Spuštění:  python uc.py              (učí se z kostky.txt)
#            python uc.py kostky2.txt  (jiný soubor s daty)
#
# >>> KÓD — tohle opisuješ
import math
import random
import sys
import obrazek

if len(sys.argv) > 1:
    soubor = sys.argv[1]
else:
    soubor = "kostky.txt"

data = obrazek.nacti_data(soubor)     # seznam dvojic (x, cislo)
print("obrázků k učení:", len(data), "ze souboru", soubor)

lr = 0.1                              # rychlost učení (zkus 0.01 a 1)
epochy = 30                           # kolikrát projít všechna data
random.seed(1)                        # ať je pořadí pro všechny stejné

w = []                                # 6 neuronů × 64 vah, na začátku nuly
b = []
for k in range(6):
    w.append([0.0] * 64)
    b.append(0.0)

for epocha in range(epochy):
    random.shuffle(data)              # zamíchat pořadí obrázků
    spravne = 0
    for x, cislo in data:             # x = mřížka (64 čísel), cislo = správná odpověď
        nejlepsi = 0
        nejvetsi_y = -1
        for k in range(6):
            z = b[k]
            for i in range(64):
                z = z + w[k][i] * x[i]
            y = 1 / (1 + math.exp(-z))
            if y > nejvetsi_y:
                nejvetsi_y = y
                nejlepsi = k + 1
            if cislo == k + 1:        # co měl tenhle neuron říct?
                cil = 1
            else:
                cil = 0
            chyba = cil - y
            for i in range(64):
                # DOPLŇ 2 (jeden řádek): posuň váhu w[k][i] o lr krát chyba krát x[i]
                pass  # ← smaž pass a napiš sem řádek DOPLŇ 2
            # DOPLŇ 3 (jeden řádek): posuň b[k] o lr krát chyba
            pass  # ← smaž pass a napiš sem řádek DOPLŇ 3
        if nejlepsi == cislo:
            spravne = spravne + 1
    print(f"epocha {epocha + 1:3}:  správně {spravne:3} z {len(data)}   ({100 * spravne / len(data):.0f} %)")

obrazek.uloz_vahy("vahy.txt", w, b)
print("\nváhy uloženy do vahy.txt (čte je poznej.py)")

# Kontrola po učení: projdi data ještě jednou bez učení a spočítej záměny
zameny = {}
spravne = 0
for x, cislo in data:
    nejlepsi = 0
    nejvetsi_y = -1
    for k in range(6):
        z = b[k]
        for i in range(64):
            z = z + w[k][i] * x[i]
        y = 1 / (1 + math.exp(-z))
        if y > nejvetsi_y:
            nejvetsi_y = y
            nejlepsi = k + 1
    if nejlepsi == cislo:
        spravne = spravne + 1
    else:
        klic = f"{cislo} → {nejlepsi}"
        zameny[klic] = zameny.get(klic, 0) + 1
print(f"po učení: správně {spravne} z {len(data)}")
for klic in sorted(zameny, key=zameny.get, reverse=True):
    print(f"   záměna {klic}: {zameny[klic]}×")

print("\nmapa vah (# silně pro, + pro, . nezáleží, - proti, mezera silně proti):")
for k in range(6):
    print(f"\nneuron pro {k + 1}:")
    obrazek.mapa_vah(w[k])
# <<< KÓD
#
# VYSVĚTLENÍ KAŽDÉHO ŘÁDKU — pro toho, kdo programuje poprvé
# ------------------------------------------------------------
# data = obrazek.nacti_data(soubor)
#     Seznam dvojic. for x, cislo in data: rozbalí dvojici do dvou
#     proměnných (x je seznam 64 čísel, cislo je 1–6).
#
# w.append([0.0] * 64)
#     [0.0] * 64 je seznam 64 nul (opakování seznamu, jako "#" * 3).
#     Začínáme z nuly: všechna y jsou 0,5, síť neví nic.
#
# random.shuffle(data)
#     Zamíchá pořadí. Kdyby šly všechny jedničky, pak všechny dvojky…,
#     síť by se učila jen to poslední. random.seed(1) dělá míchání
#     pokaždé stejné, ať máte všichni stejná čísla; změň na seed(2).
#
# cil / chyba = cil - y
#     Neuron pro trojku má u trojky cíl 1, u všeho ostatního 0. Chyba
#     je rozdíl: y = 0,2 u cíle 1 dá chybu +0,8 (málo!), y = 0,9 u cíle
#     0 dá −0,9 (moc!).
#
# w[k][i] = w[k][i] + lr * chyba * x[i]
#     Jediný řádek, kterým se síť učí. Kladná chyba zvedne váhy u
#     černých políček (příště řekne víc), záporná je sníží. Bílé
#     políčko má x[i] = 0, součin je 0, váha se nehne: neuron se učí
#     jen z toho, co na obrázku bylo. lr = 0,1 znamená desetinu kroku.
#
# b[k] = b[k] + lr * chyba
#     Posun se učí stejně, jen bez x (je to „váha u vstupu, který je
#     vždycky 1“).
#
# print(f"epocha …")
#     Kolik obrázků síť trefila, než se z nich poučila. V první epoše
#     je to náhoda (kolem 17 % = jedna šestina), pak to roste.
#
# zameny
#     Slovník (prosinec): klíč „3 → 5“, hodnota kolikrát. Ukáže, co si
#     síť plete; u kostek s diagonálou na obě strany tu bude 3 → 5 a 2 → 4.
#
# obrazek.mapa_vah(w[k])
#     Váhy jsou 64 čísel, mapa je ukáže jako obrázek: kde neuron čeká
#     černou (#, +) a kde mu černá vadí (-, mezera). Neuron pro 6 má
#     dva sloupce, neuron pro 1 má střed.
#
# Zkus: lr = 1 (skáče), lr = 0.01 (pomalu), epochy = 3 (nedoučí se).
