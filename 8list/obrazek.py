# obrazek.py — čtečka obrázků pro PRGA-08 (hotový modul: voláš ho, nepřepisuješ)
#
# JAK TO FUNGUJE
# --------------
# Obrázek z Malování (BMP 24 bitů; umí i PNG) přečte z bajtů, zjistí, kde
# jsou černé pixely, vyřízne vnitřek kostky (u šablony kostka.bmp přesně
# uvnitř rámečku, u jiného obrázku podle nejkrajnějších černých pixelů)
# a rozdělí ho na mřížku 8×8. Políčko je 1 (černé), když je v něm aspoň
# 2 % černých pixelů, jinak 0. Výsledek je seznam 64 čísel: to jsou
# vstupy neuronu. Kromě toho umí načíst trénovací soubor kostky.txt,
# uložit a načíst váhy a vytisknout mřížku nebo mapu vah do terminálu.
#
# Co se používá:
#   obrazek.mrizka("3.bmp")          → seznam 64 čísel 0/1
#   obrazek.ukaz(x)                  → vytiskne mřížku z # a .
#   obrazek.nacti_data("kostky.txt") → seznam dvojic (x, cislo)
#   obrazek.uloz_vahy / nacti_vahy   → vahy.txt
#   obrazek.mapa_vah(w[k])           → vytiskne, kde má neuron kladné a záporné váhy
#
# Soubor .txt místo obrázku: 8 řádků po 8 znacích (# = černá, . = bílá).
# Hodí se, když není Malování: kostku „nakreslíš“ v Poznámkovém bloku.

import zlib

N = 8            # mřížka N×N
PRAH = 0.02      # políčko je černé, když má aspoň 2 % černých pixelů
TMAVY = 600      # pixel je „inkoust“, když r + g + b < 600 (bílá je 765)
SABLONA = 240    # kostka.bmp je 240×240
VNITREK = 18     # u šablony vyřízni od 18. do 222. pixelu (rámeček je 10–13)


# ---------------------------------------------------------------- BMP
def _bmp(data):
    """Z bajtů BMP udělá (šířka, výška, řádky), řádek = seznam 0/1 (inkoust)."""
    zacatek = int.from_bytes(data[10:14], "little")     # kde začínají pixely
    hlavicka = int.from_bytes(data[14:18], "little")    # délka DIB hlavičky
    if hlavicka == 12:                                   # starý OS/2 formát
        sirka = int.from_bytes(data[18:20], "little")
        vyska = int.from_bytes(data[20:22], "little", signed=True)
        bitu = int.from_bytes(data[24:26], "little")
        komprese = 0
        paleta_od, paleta_krok = 14 + hlavicka, 3
    else:
        sirka = int.from_bytes(data[18:22], "little", signed=True)
        vyska = int.from_bytes(data[22:26], "little", signed=True)
        bitu = int.from_bytes(data[28:30], "little")
        komprese = int.from_bytes(data[30:34], "little")
        paleta_od, paleta_krok = 14 + hlavicka, 4
    if komprese not in (0, 3) or bitu not in (1, 4, 8, 24, 32):
        raise ValueError("BMP %d bitů s kompresí %d neumím — ulož jako BMP 24 bitů"
                         % (bitu, komprese))
    odspodu = vyska > 0            # kladná výška = řádky jsou uložené odspodu
    vyska = abs(vyska)
    stride = (sirka * bitu + 31) // 32 * 4   # délka řádku zaokrouhlená na 4 bajty
    paleta = []
    if bitu <= 8:
        pocet = int.from_bytes(data[46:50], "little") if hlavicka >= 40 else 0
        pocet = pocet or 2 ** bitu
        for i in range(pocet):
            p = paleta_od + i * paleta_krok
            paleta.append(1 if data[p] + data[p + 1] + data[p + 2] < TMAVY else 0)
    radky = []
    for r in range(vyska):
        kde = zacatek + (vyska - 1 - r if odspodu else r) * stride
        radek = []
        if bitu >= 24:
            krok = bitu // 8
            for s in range(sirka):
                p = kde + s * krok
                radek.append(1 if data[p] + data[p + 1] + data[p + 2] < TMAVY else 0)
        else:
            na_bajt = 8 // bitu
            maska = (1 << bitu) - 1
            for s in range(sirka):
                bajt = data[kde + s // na_bajt]
                posun = 8 - bitu * (s % na_bajt + 1)
                radek.append(paleta[(bajt >> posun) & maska])
        radky.append(radek)
    return sirka, vyska, radky


# ---------------------------------------------------------------- PNG
def _png(data):
    """PNG: rozbalí zlib, odfiltruje řádky, vrátí (šířka, výška, řádky 0/1)."""
    pozice = 8
    idat = b""
    paleta = []
    sirka = vyska = hloubka = typ = prokladani = None
    while pozice < len(data):
        delka = int.from_bytes(data[pozice:pozice + 4], "big")
        jmeno = data[pozice + 4:pozice + 8]
        obsah = data[pozice + 8:pozice + 8 + delka]
        pozice += 12 + delka
        if jmeno == b"IHDR":
            sirka = int.from_bytes(obsah[0:4], "big")
            vyska = int.from_bytes(obsah[4:8], "big")
            hloubka, typ, prokladani = obsah[8], obsah[9], obsah[12]
        elif jmeno == b"PLTE":
            for i in range(0, len(obsah), 3):
                paleta.append(1 if obsah[i] + obsah[i + 1] + obsah[i + 2] < TMAVY else 0)
        elif jmeno == b"IDAT":
            idat += obsah
        elif jmeno == b"IEND":
            break
    kanaly = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(typ)
    if kanaly is None or prokladani or hloubka not in (1, 2, 4, 8):
        raise ValueError("tenhle PNG neumím (typ %s, %s bitů) — ulož jako BMP 24 bitů"
                         % (typ, hloubka))
    surove = zlib.decompress(idat)
    bpp = max(1, kanaly * hloubka // 8)              # bajtů na pixel (pro filtry)
    stride = (sirka * kanaly * hloubka + 7) // 8
    radky = []
    predchozi = bytearray(stride)
    pozice = 0
    for r in range(vyska):
        filtr = surove[pozice]
        radek = bytearray(surove[pozice + 1:pozice + 1 + stride])
        pozice += 1 + stride
        for i in range(stride):
            a = radek[i - bpp] if i >= bpp else 0
            b = predchozi[i]
            c = predchozi[i - bpp] if i >= bpp else 0
            if filtr == 1:
                radek[i] = (radek[i] + a) & 255
            elif filtr == 2:
                radek[i] = (radek[i] + b) & 255
            elif filtr == 3:
                radek[i] = (radek[i] + (a + b) // 2) & 255
            elif filtr == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                if pa <= pb and pa <= pc:
                    radek[i] = (radek[i] + a) & 255
                elif pb <= pc:
                    radek[i] = (radek[i] + b) & 255
                else:
                    radek[i] = (radek[i] + c) & 255
        predchozi = radek
        pixely = []
        if hloubka == 8:
            for s in range(sirka):
                p = s * kanaly
                if typ == 0:
                    pixely.append(1 if radek[p] * 3 < TMAVY else 0)
                elif typ == 2:
                    pixely.append(1 if radek[p] + radek[p + 1] + radek[p + 2] < TMAVY else 0)
                elif typ == 3:
                    pixely.append(paleta[radek[p]])
                elif typ == 4:
                    pixely.append(1 if radek[p + 1] >= 128 and radek[p] * 3 < TMAVY else 0)
                else:
                    pixely.append(1 if radek[p + 3] >= 128
                                  and radek[p] + radek[p + 1] + radek[p + 2] < TMAVY else 0)
        else:                                         # 1, 2 nebo 4 bity: šedá / paleta
            na_bajt = 8 // hloubka
            maska = (1 << hloubka) - 1
            for s in range(sirka):
                hodnota = (radek[s // na_bajt] >> (8 - hloubka * (s % na_bajt + 1))) & maska
                if typ == 3:
                    pixely.append(paleta[hodnota])
                else:
                    pixely.append(1 if hodnota * 255 // maska * 3 < TMAVY else 0)
        radky.append(pixely)
    return sirka, vyska, radky


# --------------------------------------------------------------- text
def _text(soubor):
    """Kostka napsaná v textu: 8 řádků, # = černá, . = bílá."""
    radky = []
    for radek in open(soubor, encoding="utf-8"):
        radek = radek.strip()
        if radek and not radek.startswith("#" * 9) and set(radek) <= set("#.X1 0"):
            radky.append([1 if z in "#X1" else 0 for z in radek if z != " "])
    return len(radky[0]), len(radky), radky


# ------------------------------------------------------------ veřejné
def nacti_pixely(soubor):
    """(šířka, výška, řádky) — řádek je seznam 0/1: 1 = tmavý pixel (inkoust)."""
    if soubor.lower().endswith(".txt"):
        return _text(soubor)
    data = open(soubor, "rb").read()          # rb = čti bajty, ne text
    if data[:2] == b"BM":
        return _bmp(data)
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return _png(data)
    raise ValueError("%s: neznámý formát (začíná %r). V Malování: Uložit jako → BMP 24 bitů."
                     % (soubor, bytes(data[:4])))


def mrizka(soubor, n=N):
    """Obrázek → seznam n*n čísel 0/1 (po řádcích, zleva doprava, shora dolů)."""
    sirka, vyska, radky = nacti_pixely(soubor)
    if soubor.lower().endswith(".txt") and sirka == n and vyska == n:
        return [v for radek in radky for v in radek]
    if sirka == SABLONA and vyska == SABLONA:
        x0, y0, x1, y1 = VNITREK, VNITREK, SABLONA - VNITREK, SABLONA - VNITREK
    else:                                      # bez šablony: podle černých pixelů
        ys = [r for r in range(vyska) if 1 in radky[r]]
        if not ys:
            return [0] * (n * n)
        xs = [s for s in range(sirka) if any(radky[r][s] for r in ys)]
        y0, y1, x0, x1 = min(ys), max(ys) + 1, min(xs), max(xs) + 1
        dy, dx = int((y1 - y0) * 0.08), int((x1 - x0) * 0.08)   # schovej rámeček
        y0, y1, x0, x1 = y0 + dy, max(y0 + dy + 1, y1 - dy), x0 + dx, max(x0 + dx + 1, x1 - dx)
    vysledek = []
    for r in range(n):
        ya = y0 + (y1 - y0) * r // n
        yb = max(ya + 1, y0 + (y1 - y0) * (r + 1) // n)
        for c in range(n):
            xa = x0 + (x1 - x0) * c // n
            xb = max(xa + 1, x0 + (x1 - x0) * (c + 1) // n)
            cernych = 0
            for y in range(ya, yb):
                cernych += sum(radky[y][xa:xb])
            podil = cernych / ((yb - ya) * (xb - xa))
            vysledek.append(1 if podil > PRAH else 0)
    return vysledek


def ukaz(x, n=N):
    """Vytiskne mřížku: # = černé políčko, . = bílé."""
    for r in range(n):
        radek = ""
        for c in range(n):
            radek += "# " if x[r * n + c] else ". "
        print("   " + radek)


def nacti_data(soubor="kostky.txt", n=N):
    """kostky.txt → seznam dvojic (x, cislo). Formát: řádek s číslem 1–6,
    pod ním n řádků kresby (# a .), prázdný řádek. Řádky s # na začátku
    (celé mřížky) jsou komentáře jen tehdy, když nejsou dlouhé přesně n znaků."""
    data = []
    cislo = None
    kresba = []
    for radek in open(soubor, encoding="utf-8"):
        radek = radek.strip()
        if radek in ("1", "2", "3", "4", "5", "6"):
            cislo = int(radek)
            kresba = []
        elif cislo is not None and len(radek) == n and set(radek) <= set("#."):
            kresba.append(radek)
            if len(kresba) == n:
                data.append(([1 if z == "#" else 0 for r in kresba for z in r], cislo))
                cislo = None
    return data


def uloz_vahy(soubor, w, b):
    """vahy.txt: řádek na neuron — nejdřív b, pak 64 vah."""
    with open(soubor, "w", encoding="utf-8") as f:
        for k in range(len(w)):
            f.write(" ".join(["%.4f" % b[k]] + ["%.4f" % v for v in w[k]]) + "\n")


def nacti_vahy(soubor="vahy.txt"):
    """vahy.txt → (w, b): w je seznam seznamů, b seznam."""
    w, b = [], []
    for radek in open(soubor, encoding="utf-8"):
        cisla = [float(c) for c in radek.split()]
        if cisla:
            b.append(cisla[0])
            w.append(cisla[1:])
    return w, b


def mapa_vah(vahy, n=N):
    """Kde má neuron velké kladné (##), malé kladné (+), nulové (.),
    malé záporné (-) a velké záporné (mezera) váhy."""
    m = max(abs(v) for v in vahy) or 1
    for r in range(n):
        radek = ""
        for c in range(n):
            v = vahy[r * n + c] / m
            if v > 0.5:
                radek += "# "
            elif v > 0.15:
                radek += "+ "
            elif v > -0.15:
                radek += ". "
            elif v > -0.5:
                radek += "- "
            else:
                radek += "  "
        print("   " + radek)
