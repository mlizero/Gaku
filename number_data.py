"""
number_data.py — Système de numérotation japonais
"""

# Chiffres de base (0-10)
BASIC_NUMBERS = {
    0: ("ゼロ / れい", "zero / rei"),
    1: ("いち", "ichi"), 2: ("に", "ni"), 3: ("さん", "san"),
    4: ("し / よん", "shi / yon"), 5: ("ご", "go"), 6: ("ろく", "roku"),
    7: ("しち / なな", "shichi / nana"), 8: ("はち", "hachi"),
    9: ("きゅう / く", "kyuu / ku"), 10: ("じゅう", "juu"),
}

# Dizaines, centaines, milliers
POWERS = {
    10: ("じゅう", "juu"), 100: ("ひゃく", "hyaku"),
    1000: ("せん", "sen"), 10000: ("まん", "man"),
}

# Exceptions de prononciation pour les centaines
HYAKU_EXCEPTIONS = {
    300: ("さんびゃく", "sanbyaku"), 600: ("ろっぴゃく", "roppyaku"),
    800: ("はっぴゃく", "happyaku"),
}
SEN_EXCEPTIONS = {
    3000: ("さんぜん", "sanzen"), 8000: ("はっせん", "hassen"),
}

def number_to_japanese(n: int) -> tuple[str, str]:
    """Retourne (kana, romaji) pour un nombre 0-99999."""
    if n in BASIC_NUMBERS:
        return BASIC_NUMBERS[n]
    if n < 0 or n > 99999:
        return ("?", "?")
    parts_k, parts_r = [], []
    if n >= 10000:
        man = n // 10000
        if man > 1:
            k, r = BASIC_NUMBERS[man]
            parts_k.append(k.split(" / ")[0]); parts_r.append(r.split(" / ")[0])
        parts_k.append("まん"); parts_r.append("man")
        n %= 10000
    if n >= 1000:
        sen = n // 1000
        full = sen * 1000
        if full in SEN_EXCEPTIONS:
            k, r = SEN_EXCEPTIONS[full]
            parts_k.append(k); parts_r.append(r)
        else:
            if sen > 1:
                k, r = BASIC_NUMBERS[sen]
                parts_k.append(k.split(" / ")[0]); parts_r.append(r.split(" / ")[0])
            parts_k.append("せん"); parts_r.append("sen")
        n %= 1000
    if n >= 100:
        hyaku = n // 100
        full = hyaku * 100
        if full in HYAKU_EXCEPTIONS:
            k, r = HYAKU_EXCEPTIONS[full]
            parts_k.append(k); parts_r.append(r)
        else:
            if hyaku > 1:
                k, r = BASIC_NUMBERS[hyaku]
                parts_k.append(k.split(" / ")[0]); parts_r.append(r.split(" / ")[0])
            parts_k.append("ひゃく"); parts_r.append("hyaku")
        n %= 100
    if n >= 10:
        juu = n // 10
        if juu > 1:
            k, r = BASIC_NUMBERS[juu]
            parts_k.append(k.split(" / ")[0]); parts_r.append(r.split(" / ")[0])
        parts_k.append("じゅう"); parts_r.append("juu")
        n %= 10
    if n > 0:
        k, r = BASIC_NUMBERS[n]
        parts_k.append(k.split(" / ")[0]); parts_r.append(r.split(" / ")[0])
    return ("".join(parts_k), "".join(parts_r))

# Compteurs courants
COUNTERS = {
    "つ (objets génériques)": [
        (1,"ひとつ","hitotsu"),(2,"ふたつ","futatsu"),(3,"みっつ","mittsu"),
        (4,"よっつ","yottsu"),(5,"いつつ","itsutsu"),(6,"むっつ","muttsu"),
        (7,"ななつ","nanatsu"),(8,"やっつ","yattsu"),(9,"ここのつ","kokonotsu"),
        (10,"とお","too"),
    ],
    "人 (personnes)": [
        (1,"ひとり","hitori"),(2,"ふたり","futari"),(3,"さんにん","sannin"),
        (4,"よにん","yonin"),(5,"ごにん","gonin"),
    ],
    "本 (objets longs)": [
        (1,"いっぽん","ippon"),(2,"にほん","nihon"),(3,"さんぼん","sanbon"),
        (4,"よんほん","yonhon"),(5,"ごほん","gohon"),
    ],
    "枚 (objets plats)": [
        (1,"いちまい","ichimai"),(2,"にまい","nimai"),(3,"さんまい","sanmai"),
    ],
}

COURSE_TEXT = """
# 📐 Les Nombres en Japonais

## Chiffres de base (0-10)
| Chiffre | Kana | Romaji |
|---------|------|--------|
| 0 | ゼロ / れい | zero / rei |
| 1 | いち | ichi |
| 2 | に | ni |
| 3 | さん | san |
| 4 | し / よん | shi / yon |
| 5 | ご | go |
| 6 | ろく | roku |
| 7 | しち / なな | shichi / nana |
| 8 | はち | hachi |
| 9 | きゅう / く | kyuu / ku |
| 10 | じゅう | juu |

## Construction des nombres
- **11-19** : じゅう + chiffre → じゅういち (11), じゅうに (12)...
- **20-90** : chiffre + じゅう → にじゅう (20), さんじゅう (30)...
- **100** : ひゃく (hyaku)
- **1 000** : せん (sen)
- **10 000** : まん (man)

## ⚠️ Exceptions de prononciation
- 300 = さん**びゃく** (sanbyaku) et non さんひゃく
- 600 = ろっ**ぴゃく** (roppyaku)
- 800 = はっ**ぴゃく** (happyaku)
- 3000 = さん**ぜん** (sanzen) et non さんせん
- 8000 = は**っせん** (hassen)
"""
