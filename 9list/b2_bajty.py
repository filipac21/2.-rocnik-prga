# b2_bajty.py — soubor je seznam čísel 0–255: prvních šestnáct, hlavička BMP, kolik je nul
#
# JAK TO FUNGUJE
# --------------
# open(…, "rb").read() přečte soubor jako bajty: posloupnost čísel 0 až 255.
# Chová se jako seznam: data[0] je první číslo, len(data) počet, for projde
# všechny. BMP má v hlavičce šířku (bajty 18–21) a výšku (22–25).
#
# Spuštění:  python b2_bajty.py cara.bmp
#
# >>> KÓD — tohle opisuješ
import sys

if len(sys.argv) > 1:
    soubor = sys.argv[1]
else:
    soubor = input("soubor (např. cara.bmp): ")

data = open(soubor, "rb").read()           # bajty, ne text
print("bajtů v souboru:", len(data))

for i in range(16):                        # prvních šestnáct bajtů, každý na řádek
    print(i, data[i])

print("první dva jako text:", data[:2])    # b'BM' = Bitmap
sirka = data[18] + data[19] * 256          # číslo ze dvou bajtů: nižší + vyšší × 256
vyska = data[22] + data[23] * 256
print("šířka:", sirka, " výška:", vyska)
print("totéž hotovou funkcí:", int.from_bytes(data[18:22], "little"))

nul = 0
bilych = 0
for b in data:                             # projde všech 172 854 čísel
    if b == 0:
        nul = nul + 1
    if b == 255:
        bilych = bilych + 1
print("bajtů 0 (černá):", nul, "  bajtů 255 (bílá):", bilych)
print("černých pixelů asi:", nul // 3, "  (tři bajty na pixel)")
# <<< KÓD
#
# VYSVĚTLENÍ
# ----------
# data[18] + data[19] * 256
#     Šířka 240 je uložená jako 240, 0, 0, 0 ("little": nejnižší bajt
#     první). 240 + 0·256 = 240. Kdyby byla šířka 300: 44, 1, 0, 0 → 44 + 256 = 300.
#     int.from_bytes dělá totéž pro všechny čtyři bajty.
# for b in data:
#     Stejný cyklus jako přes seznam teplot, jen 172 854×. Trvá zlomek sekundy.
# nul // 3
#     Černý pixel = tři nuly (modrá, zelená, červená). Hlavička má taky pár
#     nul, proto „asi“.
#
# Zkus: spusť na kostka.bmp (prázdná šablona) a na svoji kostku z Malování.
# Zkus: spočítej, kolik bajtů je mezi 1 a 254 (ani černá, ani bílá): šedé okraje čar.
