"""
kana_data.py — Données kana hardcodées (Hiragana + Katakana)
"""

# Format : {nom_groupe: [(kana, romaji), ...]}

HIRAGANA: dict[str, list[tuple[str,str]]] = {
    "Voyelles":  [("あ","a"),("い","i"),("う","u"),("え","e"),("お","o")],
    "K":         [("か","ka"),("き","ki"),("く","ku"),("け","ke"),("こ","ko")],
    "S":         [("さ","sa"),("し","shi"),("す","su"),("せ","se"),("そ","so")],
    "T":         [("た","ta"),("ち","chi"),("つ","tsu"),("て","te"),("と","to")],
    "N":         [("な","na"),("に","ni"),("ぬ","nu"),("ね","ne"),("の","no")],
    "H":         [("は","ha"),("ひ","hi"),("ふ","fu"),("へ","he"),("ほ","ho")],
    "M":         [("ま","ma"),("み","mi"),("む","mu"),("め","me"),("も","mo")],
    "Y":         [("や","ya"),("ゆ","yu"),("よ","yo")],
    "R":         [("ら","ra"),("り","ri"),("る","ru"),("れ","re"),("ろ","ro")],
    "W":         [("わ","wa"),("を","wo")],
    "N (seul)":  [("ん","n")],
    # Dakuten (voix)
    "G (dakuten)":[("が","ga"),("ぎ","gi"),("ぐ","gu"),("げ","ge"),("ご","go")],
    "Z (dakuten)":[("ざ","za"),("じ","ji"),("ず","zu"),("ぜ","ze"),("ぞ","zo")],
    "D (dakuten)":[("だ","da"),("で","de"),("ど","do")],
    "B (dakuten)":[("ば","ba"),("び","bi"),("ぶ","bu"),("べ","be"),("ぼ","bo")],
    # Handakuten
    "P (handak)":[("ぱ","pa"),("ぴ","pi"),("ぷ","pu"),("ぺ","pe"),("ぽ","po")],
    # Yoon
    "KY (yoon)": [("きゃ","kya"),("きゅ","kyu"),("きょ","kyo")],
    "SH (yoon)": [("しゃ","sha"),("しゅ","shu"),("しょ","sho")],
    "CH (yoon)": [("ちゃ","cha"),("ちゅ","chu"),("ちょ","cho")],
    "NY (yoon)": [("にゃ","nya"),("にゅ","nyu"),("にょ","nyo")],
    "HY (yoon)": [("ひゃ","hya"),("ひゅ","hyu"),("ひょ","hyo")],
    "MY (yoon)": [("みゃ","mya"),("みゅ","myu"),("みょ","myo")],
    "RY (yoon)": [("りゃ","rya"),("りゅ","ryu"),("りょ","ryo")],
    "GY (yoon)": [("ぎゃ","gya"),("ぎゅ","gyu"),("ぎょ","gyo")],
    "JY (yoon)": [("じゃ","ja"),("じゅ","ju"),("じょ","jo")],
    "BY (yoon)": [("びゃ","bya"),("びゅ","byu"),("びょ","byo")],
    "PY (yoon)": [("ぴゃ","pya"),("ぴゅ","pyu"),("ぴょ","pyo")],
}

KATAKANA: dict[str, list[tuple[str,str]]] = {
    "Voyelles":  [("ア","a"),("イ","i"),("ウ","u"),("エ","e"),("オ","o")],
    "K":         [("カ","ka"),("キ","ki"),("ク","ku"),("ケ","ke"),("コ","ko")],
    "S":         [("サ","sa"),("シ","shi"),("ス","su"),("セ","se"),("ソ","so")],
    "T":         [("タ","ta"),("チ","chi"),("ツ","tsu"),("テ","te"),("ト","to")],
    "N":         [("ナ","na"),("ニ","ni"),("ヌ","nu"),("ネ","ne"),("ノ","no")],
    "H":         [("ハ","ha"),("ヒ","hi"),("フ","fu"),("ヘ","he"),("ホ","ho")],
    "M":         [("マ","ma"),("ミ","mi"),("ム","mu"),("メ","me"),("モ","mo")],
    "Y":         [("ヤ","ya"),("ユ","yu"),("ヨ","yo")],
    "R":         [("ラ","ra"),("リ","ri"),("ル","ru"),("レ","re"),("ロ","ro")],
    "W":         [("ワ","wa"),("ヲ","wo")],
    "N (seul)":  [("ン","n")],
    "G (dakuten)":[("ガ","ga"),("ギ","gi"),("グ","gu"),("ゲ","ge"),("ゴ","go")],
    "Z (dakuten)":[("ザ","za"),("ジ","ji"),("ズ","zu"),("ゼ","ze"),("ゾ","zo")],
    "D (dakuten)":[("ダ","da"),("デ","de"),("ド","do")],
    "B (dakuten)":[("バ","ba"),("ビ","bi"),("ブ","bu"),("ベ","be"),("ボ","bo")],
    "P (handak)": [("パ","pa"),("ピ","pi"),("プ","pu"),("ペ","pe"),("ポ","po")],
    "KY (yoon)":  [("キャ","kya"),("キュ","kyu"),("キョ","kyo")],
    "SH (yoon)":  [("シャ","sha"),("シュ","shu"),("ショ","sho")],
    "CH (yoon)":  [("チャ","cha"),("チュ","chu"),("チョ","cho")],
    "NY (yoon)":  [("ニャ","nya"),("ニュ","nyu"),("ニョ","nyo")],
    "HY (yoon)":  [("ヒャ","hya"),("ヒュ","hyu"),("ヒョ","hyo")],
    "MY (yoon)":  [("ミャ","mya"),("ミュ","myu"),("ミョ","myo")],
    "RY (yoon)":  [("リャ","rya"),("リュ","ryu"),("リョ","ryo")],
    "GY (yoon)":  [("ギャ","gya"),("ギュ","gyu"),("ギョ","gyo")],
    "JY (yoon)":  [("ジャ","ja"),("ジュ","ju"),("ジョ","jo")],
    "BY (yoon)":  [("ビャ","bya"),("ビュ","byu"),("ビョ","byo")],
    "PY (yoon)":  [("ピャ","pya"),("ピュ","pyu"),("ピョ","pyo")],
}

BASIC_GROUPS    = ["Voyelles","K","S","T","N","H","M","Y","R","W","N (seul)"]
DAKUTEN_GROUPS  = ["G (dakuten)","Z (dakuten)","D (dakuten)","B (dakuten)","P (handak)"]
YOON_GROUPS     = ["KY (yoon)","SH (yoon)","CH (yoon)","NY (yoon)","HY (yoon)",
                   "MY (yoon)","RY (yoon)","GY (yoon)","JY (yoon)","BY (yoon)","PY (yoon)"]


def get_all_kana(script: str = "hiragana") -> list[tuple[str,str]]:
    """Retourne tous les kana d'un script sous forme de liste plate."""
    data = HIRAGANA if script == "hiragana" else KATAKANA
    result = []
    for pairs in data.values():
        result.extend(pairs)
    return result


def get_kana_for_groups(groups: list[str], script: str = "hiragana") -> list[tuple[str,str]]:
    """Retourne les kana des groupes sélectionnés."""
    data = HIRAGANA if script == "hiragana" else KATAKANA
    result = []
    for g in groups:
        result.extend(data.get(g, []))
    return result


# Romaji alternatifs acceptés (tolérance à la saisie)
ROMAJI_ALTS: dict[str, list[str]] = {
    "shi": ["si"],
    "chi": ["ti"],
    "tsu": ["tu"],
    "fu":  ["hu"],
    "ji":  ["zi","dzi"],
    "sha": ["sya"],
    "shi": ["si"],
    "shu": ["syu"],
    "sho": ["syo"],
    "cha": ["tya","cya"],
    "chu": ["tyu","cyu"],
    "cho": ["tyo","cyo"],
    "ja":  ["jya","zya"],
    "ju":  ["jyu","zyu"],
    "jo":  ["jyo","zyo"],
}

def normalize_romaji(r: str) -> str:
    """Normalise un romaji (minuscule, strip)."""
    return r.lower().strip()

def check_romaji(typed: str, correct: str) -> bool:
    """Vérifie si la réponse tapée est correcte (avec tolérance)."""
    t = normalize_romaji(typed)
    c = normalize_romaji(correct)
    if t == c:
        return True
    # Chercher les alternatives
    alts = ROMAJI_ALTS.get(c, [])
    if t in alts:
        return True
    # Chercher si c est une alternative de quelque chose
    for canonical, alt_list in ROMAJI_ALTS.items():
        if c == canonical and t in alt_list:
            return True
    return False
