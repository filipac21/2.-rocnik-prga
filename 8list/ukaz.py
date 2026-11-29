# ukaz.py — obrázek jsou jen bajty: přečti je a ukaž mřížku 8×8
#
# JAK TO FUNGUJE — přečti si to dřív, než začneš opisovat
# ------------------------------------------------------
# Soubor BMP z Malování má na začátku hlavičku (54 bajtů: co to je, jak
# je obrázek velký, kde začínají pixely) a za ní pixely, každý jako tři
# bajty: modrá, zelená, červená (0 = nic, 255 = plná). Řádky jsou uložené
# odspodu. 240 × 240 pixelů × 3 bajty = 172 800 bajtů, plus hlavička.
# Program ty bajty přečte, vypíše pár čísel z hlavičky a první pixel,
# a pak nechá modul obrazek udělat z obrázku mřížku 8×8.
#
# Spuštění:  python ukaz.py 3.bmp      (soubor musí být ve stejné složce)
#
# >>> KÓD — tohle opisuješ
import sys
import obrazek

if len(sys.argv) > 1:                 # název souboru za názvem programu
    soubor = sys.argv[1]
else:
    soubor = input("soubor (např. 3.bmp): ")

data = open(soubor, "rb").read()      # rb = čti bajty, ne text
print("soubor:", soubor, "   bajtů:", len(data))
print("prvních 16 bajtů:", data[:16])
print("první dva bajty jako text:", data[:2])

if data[:2] == b"BM":
    sirka = int.from_bytes(data[18:22], "little")
    vyska = int.from_bytes(data[22:26], "little")
    bitu = int.from_bytes(data[28:30], "little")
    zacatek = int.from_bytes(data[10:14], "little")
    print(f"BMP: {sirka} × {vyska} pixelů, {bitu} bitů na pixel, pixely od bajtu {zacatek}")
    print("první pixel (levý DOLNÍ roh) = modrá, zelená, červená:",
          data[zacatek], data[zacatek + 1], data[zacatek + 2])
    print("pixelů:", sirka * vyska, "   bajtů na pixely:", sirka * vyska * bitu // 8)
else:
    print("Tohle není BMP (PNG je komprimované, pixely v něm přímo nenajdeš).")

x = obrazek.mrizka(soubor)            # 64 čísel 0/1
print("\nmřížka 8×8 (1 = v políčku je černá):")
obrazek.ukaz(x)
print("políček:", len(x), "   černých:", sum(x))
print("jako seznam:", x)
# <<< KÓD
#
# VYSVĚTLENÍ KAŽDÉHO ŘÁDKU — pro toho, kdo programuje poprvé
# ------------------------------------------------------------
# import sys / sys.argv
#     sys.argv je seznam slov z příkazové řádky: sys.argv[0] je název
#     programu, sys.argv[1] první slovo za ním. Když tam nic není, program
#     se zeptá input().
#
# open(soubor, "rb").read()
#     "r" = čtení, "b" = bajty. Bez b by Python zkoušel dekódovat text
#     a u obrázku by spadl. Výsledek je typ bytes: posloupnost čísel 0–255.
#     data[0] je první bajt (číslo), data[:2] první dva (b'BM').
#
# int.from_bytes(data[18:22], "little")
#     Šířka obrázku je číslo uložené ve 4 bajtech od 18. bajtu. "little"
#     = nejnižší bajt první (Intel). 240 je uložené jako F0 00 00 00.
#
# data[zacatek], data[zacatek + 1], data[zacatek + 2]
#     Tři bajty prvního pixelu. BMP je ukládá v pořadí modrá, zelená,
#     červená (BGR) a od spodního řádku. Bílá = 255 255 255, černá = 0 0 0.
#
# obrazek.mrizka(soubor)
#     Hotová funkce z obrazek.py: vyřízne vnitřek kostky, rozdělí na 8×8
#     políček a každé ohodnotí 1 (je v něm černá) nebo 0. Vrátí seznam
#     64 čísel. Tomu se v strojovém učení říká příznaky (features): z
#     172 800 bajtů zbylo 64 čísel, která stačí k poznání kostky.
#
# sum(x)
#     Součet seznamu = počet jedniček = počet černých políček.
#
# Zkus: python ukaz.py kostka.bmp (prázdná šablona): kolik je černých?
# Zkus: ulož kostku jako PNG a spusť na ni: první bajty nejsou BM.
