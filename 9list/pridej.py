# pridej.py — přidej svoje kostky do trénovacích dat (kostky.txt)
#
# JAK TO FUNGUJE
# --------------
# Každý obrázek z příkazové řádky převede na mřížku 8×8 a připíše ho na
# konec kostky.txt ve stejném formátu, jaký tam je (číslo, 8 řádků,
# prázdný řádek). Číslo bere z první číslice v názvu souboru: 3.bmp,
# 3_velka.bmp i kostka3.bmp je trojka. Pak spusť znovu python uc.py — síť
# se naučí i z tvých kreseb.
#
# Spuštění:  python pridej.py 1.bmp 2.bmp 3.bmp 4.bmp 5.bmp 6.bmp
#
# >>> KÓD
import sys
import obrazek

if len(sys.argv) < 2:
    print("použití: python pridej.py 1.bmp 2.bmp … (číslo = první číslice v názvu)")
    sys.exit()

pridano = 0
with open("kostky.txt", "a", encoding="utf-8") as f:   # a = append, připiš na konec
    for soubor in sys.argv[1:]:
        cislo = ""
        for znak in soubor:                  # první číslice 1–6 v názvu souboru
            if znak in "123456" and cislo == "":
                cislo = znak
        if cislo == "":
            cislo = input(f"{soubor}: jaké číslo je na kostce (1–6)? ")
        x = obrazek.mrizka(soubor)
        f.write(cislo + "\n")
        for r in range(8):
            radek = ""
            for c in range(8):
                if x[r * 8 + c] == 1:
                    radek += "#"
                else:
                    radek += "."
            f.write(radek + "\n")
        f.write("\n")
        pridano += 1
        print(f"přidáno: {soubor} jako {cislo}")

print(f"hotovo, {pridano} obrázků. Teď: python uc.py")
# <<< KÓD
#
# VYSVĚTLENÍ
# ----------
# open("kostky.txt", "a")
#     "a" = append: zapisuje na konec, nic nemaže. ("w" by soubor smazal!)
#     with … as f: soubor se po skončení bloku sám zavře.
#
# for znak in soubor:
#     Cyklus po znacích textu (text je taky posloupnost, jako seznam).
#     První znak, který je číslice 1–6, je číslo kostky. Když v názvu
#     žádná není, program se zeptá.
#
# Zkus: otevři kostky.txt v Poznámkovém bloku a najdi svoje kostky na konci.
