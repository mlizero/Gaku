# grammar_data.py — Fiches de grammaire japonaise + quiz enrichi

LESSONS = [
    {
        "id": "particles_wa_ga",
        "title": "は (wa) et が (ga)",
        "category": "Particules",
        "content": """
        <h2 style="color:#00b4d8; margin-top:5px; margin-bottom:5px;">は (wa) — Particule de thème</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Marque le <b>thème</b> de la phrase (ce dont on parle).</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>わたし<b>は</b> がくせいです → Je suis étudiant (en parlant de moi)</li>
            <li>きょう<b>は</b> あついです → Aujourd'hui il fait chaud</li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">が (ga) — Particule de sujet</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Marque le <b>sujet</b> grammatical, souvent pour une info nouvelle ou une emphase.</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>だれ<b>が</b> きましたか？ → Qui est venu ?</li>
            <li>ねこ<b>が</b> います → Il y a un chat</li>
        </ul>
        
        <h3 style="color:#ffd700; margin-top:15px; margin-bottom:5px;">💡 Astuce</h3>
        <ul style="font-size:16px; line-height:1.6; margin-top:0;">
            <li><b>は</b> = "En ce qui concerne X..." (thème connu)</li>
            <li><b>が</b> = "C'est X qui..." (info nouvelle, emphase)</li>
        </ul>
        """,
        "quiz": [
            {"q": "わたし___がくせいです (Je suis étudiant)", "romaji": "watashi ___ gakusei desu", "a": "は", "choices": ["は","が","を","に"]},
            {"q": "だれ___きましたか (Qui est venu ?)", "romaji": "dare ___ kimashita ka", "a": "が", "choices": ["は","が","を","で"]},
            {"q": "きょう___いいてんきです (Aujourd'hui il fait beau)", "romaji": "kyou ___ ii tenki desu", "a": "は", "choices": ["は","が","に","で"]},
            {"q": "これ___おいしいです (Ça, c'est délicieux)", "romaji": "kore ___ oishii desu", "a": "は", "choices": ["は","が","を","で"]},
            {"q": "あめ___ふっています (Il pleut)", "romaji": "ame ___ futte imasu", "a": "が", "choices": ["が","は","を","に"]},
            {"q": "すずきさん___いますか (Est-ce que M. Suzuki est là ?)", "romaji": "suzuki-san ___ imasu ka", "a": "が", "choices": ["が","は","を","で"]},
            {"q": "えいが___すきです (J'aime les films)", "romaji": "eiga ___ suki desu", "a": "が", "choices": ["が","は","を","に"]},
            {"q": "あした___やすみです (Demain, c'est un jour de repos)", "romaji": "ashita ___ yasumi desu", "a": "は", "choices": ["は","が","を","で"]}
        ]
    },
    {
        "id": "particles_wo_ni_de",
        "title": "を (wo), に (ni), で (de)",
        "category": "Particules",
        "content": """
        <h2 style="color:#00b4d8; margin-top:5px; margin-bottom:5px;">を (wo) — Complément d'objet direct</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">S'écrit <i>wo</i> mais se prononce souvent <b>o</b>. Marque l'objet qui subit l'action d'un verbe.</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>パン<b>を</b> たべます → Je mange <b>du pain</b></li>
            <li>ほん<b>を</b> よみます → Je lis <b>un livre</b></li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">に (ni) — Direction / Lieu statique / Temps</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Indique un point précis dans le temps ou l'espace.</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>がっこう<b>に</b> いきます → Je vais <b>à</b> l'école (direction)</li>
            <li>7じ<b>に</b> おきます → Je me lève <b>à</b> 7h (temps)</li>
            <li>とうきょう<b>に</b> すんでいます → J'habite <b>à</b> Tokyo (existence)</li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">で (de) — Lieu d'action / Moyen</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Marque le lieu où se déroule une <b>action active</b>, ou le moyen/outil utilisé.</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0;">
            <li>レストラン<b>で</b> たべます → Je mange <b>au</b> restaurant (lieu d'action)</li>
            <li>バス<b>で</b> いきます → J'y vais <b>en</b> bus (moyen)</li>
        </ul>
        """,
        "quiz": [
            {"q": "パン___たべます (Je mange du pain)", "romaji": "pan ___ tabemasu", "a": "を", "choices": ["を","に","で","が"]},
            {"q": "がっこう___いきます (Je vais à l'école)", "romaji": "gakkou ___ ikimasu", "a": "に", "choices": ["に","を","で","は"]},
            {"q": "レストラン___たべます (Je mange au restaurant)", "romaji": "resutoran ___ tabemasu", "a": "で", "choices": ["で","を","に","が"]},
            {"q": "バス___いきます (J'y vais en bus)", "romaji": "basu ___ ikimasu", "a": "で", "choices": ["で","を","に","は"]},
            {"q": "みず___のみます (Je bois de l'eau)", "romaji": "mizu ___ nomimasu", "a": "を", "choices": ["を","に","で","が"]},
            {"q": "ともだち___あいます (Je rencontre un ami)", "romaji": "tomodachi ___ aimasu", "a": "に", "choices": ["に","を","で","は"]},
            {"q": "くるま___かえります (Je rentre en voiture)", "romaji": "kuruma ___ kaerimasu", "a": "で", "choices": ["で","を","に","が"]},
            {"q": "としょかん___べんきょうします (J'étudie à la bibliothèque)", "romaji": "toshokan ___ benkyou shimasu", "a": "で", "choices": ["で","に","を","は"]},
            {"q": "えいが___みます (Je regarde un film)", "romaji": "eiga ___ mimasu", "a": "を", "choices": ["を","に","で","が"]},
            {"q": "くじ___ねます (Je dors à 9 heures)", "romaji": "kuji ___ nemasu", "a": "に", "choices": ["に","で","を","は"]}
        ]
    },
    {
        "id": "particles_no_mo_ka_e",
        "title": "の (no), も (mo), か (ka), へ (e)",
        "category": "Particules",
        "content": """
        <h2 style="color:#00b4d8; margin-top:5px; margin-bottom:5px;">の (no) — Possession / Lien</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Lie deux noms (comme « de » en français).</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>わたし<b>の</b> ほん → <b>Mon</b> livre</li>
            <li>にほん<b>の</b> たべもの → La nourriture <b>du</b> Japon</li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">も (mo) — Aussi / Non plus</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Remplace は/が pour dire "aussi".</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>わたし<b>も</b> がくせいです → Moi <b>aussi</b> je suis étudiant</li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">か (ka) — Question</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Se place en fin de phrase pour poser une question.</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>がくせいです<b>か</b> → Êtes-vous étudiant <b>?</b></li>
            <li>なにをたべます<b>か</b> → Que mangez-vous <b>?</b></li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">へ (e) — Direction</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">S'écrit <i>he</i> mais se prononce <b>e</b>. Insiste sur la direction, le "vers".</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0;">
            <li>にほん<b>へ</b> いきます → Je vais <b>vers le</b> Japon.</li>
        </ul>
        """,
        "quiz": [
            {"q": "わたし___ほん (Mon livre)", "romaji": "watashi ___ hon", "a": "の", "choices": ["の","も","か","へ"]},
            {"q": "わたし___がくせいです (Moi aussi je suis étudiant)", "romaji": "watashi ___ gakusei desu", "a": "も", "choices": ["も","が","の","か"]},
            {"q": "がくせいです___ (question)", "romaji": "gakusei desu ___", "a": "か", "choices": ["か","の","も","へ"]},
            {"q": "にほん___いきます (Je vais vers le Japon)", "romaji": "nihon ___ ikimasu", "a": "へ", "choices": ["へ","を","も","の"]},
            {"q": "これ___わたしのペンです (Ça aussi, c'est mon stylo)", "romaji": "kore ___ watashi no pen desu", "a": "も", "choices": ["も","の","へ","か"]},
            {"q": "せんせい___くるま (La voiture du professeur)", "romaji": "sensei ___ kuruma", "a": "の", "choices": ["の","も","へ","か"]},
            {"q": "だれです___ (Qui est-ce ?)", "romaji": "dare desu ___", "a": "か", "choices": ["か","も","の","へ"]},
            {"q": "フランス___かえります (Je rentre vers la France)", "romaji": "furansu ___ kaerimasu", "a": "へ", "choices": ["へ","も","の","か"]}
        ]
    },
    {
        "id": "verb_masu",
        "title": "Forme ます (masu) & Forme négative",
        "category": "Conjugaison",
        "content": """
        <h2 style="color:#00b4d8; margin-top:5px; margin-bottom:5px;">La forme ます — Forme polie</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">C'est la forme la plus utilisée en conversation polie.</p>
        <table width="100%" border="1" cellspacing="0" cellpadding="8" style="border-collapse:collapse; border-color:#252540; background-color:#13132b; margin-top:5px; margin-bottom:15px; font-size:16px;">
            <tr bgcolor="#1a1a3e">
                <th align="left" style="color:#00b4d8;">Forme</th>
                <th align="left" style="color:#00b4d8;">Signification</th>
                <th align="left" style="color:#00b4d8;">Exemple</th>
            </tr>
            <tr><td>～ます (-masu)</td><td>Présent affirmatif</td><td>たべ<b>ます</b> (je mange)</td></tr>
            <tr><td>～ません (-masen)</td><td>Présent négatif</td><td>たべ<b>ません</b> (je ne mange pas)</td></tr>
            <tr><td>～ました (-mashita)</td><td>Passé affirmatif</td><td>たべ<b>ました</b> (j'ai mangé)</td></tr>
            <tr><td>～ませんでした (-masen deshita)</td><td>Passé négatif</td><td>たべ<b>ませんでした</b> (je n'ai pas mangé)</td></tr>
        </table>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">Exemples</h2>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>いきます → je vais</li>
            <li>いきません → je ne vais pas</li>
            <li>いきました → je suis allé</li>
            <li>いきませんでした → je ne suis pas allé</li>
        </ul>
        
        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">Négation de "Être" (Desu)</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Pour la copule です (desu - "être"), le négatif n'utilise pas -masen, mais <b style="color:#e94560;">じゃありません (ja arimasen)</b>.</p>
        <ul style="font-size:16px; line-height:1.6; margin-top:0;">
            <li>がくせい<b>です</b> (Je suis étudiant) → がくせい<b>じゃありません</b> (Je ne suis pas étudiant)</li>
        </ul>
        """,
        "quiz": [
            {"q": "たべます (manger) → négatif présent ?", "romaji": "tabemasu", "a": "たべません", "choices": ["たべません","たべました","たべませんでした","たべて"]},
            {"q": "いきます (aller) → passé affirmatif ?", "romaji": "ikimasu", "a": "いきました", "choices": ["いきました","いきません","いきませんでした","いって"]},
            {"q": "のみます (boire) → passé négatif ?", "romaji": "nomimasu", "a": "のみませんでした", "choices": ["のみませんでした","のみません","のみました","のんで"]},
            {"q": "がくせいです (Je suis étudiant) → négatif ?", "romaji": "gakusei desu", "a": "じゃありません", "choices": ["じゃありません","じゃないです","ません","でした"]},
            {"q": "します (faire) → négatif présent ?", "romaji": "shimasu", "a": "しません", "choices": ["しません","しました","しませんでした","して"]},
            {"q": "きます (venir) → passé affirmatif ?", "romaji": "kimasu", "a": "きました", "choices": ["きました","きません","きませんでした","きて"]},
            {"q": "よみます (lire) → passé négatif ?", "romaji": "nomimasu", "a": "よみませんでした", "choices": ["よみませんでした","よみません","よみました","よんで"]},
            {"q": "せんせいです (Je suis prof) → négatif ?", "romaji": "sensei desu", "a": "じゃありません", "choices": ["じゃありません","じゃないです","ません","でした"]}
        ]
    },
    {
        "id": "verb_te",
        "title": "Forme て (te)",
        "category": "Conjugaison",
        "content": """
        <h2 style="color:#00b4d8; margin-top:5px; margin-bottom:5px;">La forme て — Connexion et demandes</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Utilisée pour : enchaîner des actions, faire des demandes, et construire des formes grammaticales.</p>

        <h3 style="color:#e94560; margin-top:15px; margin-bottom:5px;">Règles de transformation (Groupe 1 - Godan)</h3>
        <table width="100%" border="1" cellspacing="0" cellpadding="8" style="border-collapse:collapse; border-color:#252540; background-color:#13132b; margin-top:5px; margin-bottom:10px; font-size:16px;">
            <tr bgcolor="#1a1a3e">
                <th align="left" style="color:#00b4d8;">Terminaison</th>
                <th align="left" style="color:#00b4d8;">→ Forme て</th>
                <th align="left" style="color:#00b4d8;">Exemple</th>
            </tr>
            <tr><td>う, つ, る</td><td>→ って (tte)</td><td>かう → か<b>って</b></td></tr>
            <tr><td>む, ぶ, ぬ</td><td>→ んで (nde)</td><td>のむ → の<b>んで</b></td></tr>
            <tr><td>く</td><td>→ いて (ite)</td><td>かく → か<b>いて</b></td></tr>
            <tr><td>ぐ</td><td>→ いで (ide)</td><td>およぐ → およ<b>いで</b></td></tr>
            <tr><td>す</td><td>→ して (shite)</td><td>はなす → はな<b>して</b></td></tr>
        </table>

        <h3 style="color:#e94560; margin-top:15px; margin-bottom:5px;">Groupe 2 (Ichidan) : る → て</h3>
        <ul style="font-size:16px; line-height:1.6; margin-top:0; margin-bottom:10px;">
            <li>たべる → たべ<b>て</b></li>
            <li>みる → み<b>て</b></li>
        </ul>

        <h3 style="color:#ffd700; margin-top:15px; margin-bottom:5px;">Irréguliers</h3>
        <ul style="font-size:16px; line-height:1.6; margin-top:0;">
            <li>する → <b>して</b></li>
            <li>くる → <b>きて</b></li>
        </ul>
        """,
        "quiz": [
            {"q": "たべる (manger) → forme て ?", "romaji": "taberu", "a": "たべて", "choices": ["たべて","たべって","たべんで","たべいて"]},
            {"q": "のむ (boire) → forme て ?", "romaji": "nomu", "a": "のんで", "choices": ["のんで","のって","のいて","のして"]},
            {"q": "かく (écrire) → forme て ?", "romaji": "kaku", "a": "かいて", "choices": ["かいて","かって","かんで","かして"]},
            {"q": "する (faire) → forme て ?", "romaji": "suru", "a": "して", "choices": ["して","すって","すんで","すいて"]},
            {"q": "かう (acheter) → forme て ?", "romaji": "kau", "a": "かって", "choices": ["かって","かいて","かんで","かして"]},
            {"q": "はなす (parler) → forme て ?", "romaji": "hanasu", "a": "はなして", "choices": ["はなして","はなって","はなんで","はないて"]},
            {"q": "およぐ (nager) → forme て ?", "romaji": "oyogu", "a": "およいで", "choices": ["およいで","およって","およんで","およして"]},
            {"q": "くる (venir) → forme て ?", "romaji": "kuru", "a": "きて", "choices": ["きて","くって","くんで","くいて"]},
            {"q": "よむ (lire) → forme て ?", "romaji": "yomu", "a": "よんで", "choices": ["よんで","よって","よいて","よして"]}
        ]
    },
    {
        "id": "adjectives",
        "title": "Adjectifs い et な",
        "category": "Adjectifs",
        "content": """
        <h2 style="color:#00b4d8; margin-top:5px; margin-bottom:5px;">Adjectifs en い (i-adjectives)</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Se conjuguent directement comme des verbes.</p>
        <table width="100%" border="1" cellspacing="0" cellpadding="8" style="border-collapse:collapse; border-color:#252540; background-color:#13132b; margin-top:5px; margin-bottom:10px; font-size:16px;">
            <tr bgcolor="#1a1a3e">
                <th align="left" style="color:#00b4d8;">Forme</th>
                <th align="left" style="color:#00b4d8;">Règle</th>
                <th align="left" style="color:#00b4d8;">Exemple (おおきい - grand)</th>
            </tr>
            <tr><td>Affirmatif</td><td>そのまま (tel quel)</td><td>おおき<b>い</b> (grand)</td></tr>
            <tr><td>Négatif</td><td>い → くない</td><td>おおき<b>くない</b> (pas grand)</td></tr>
            <tr><td>Passé</td><td>い → かった</td><td>おおき<b>かった</b> (était grand)</td></tr>
            <tr><td>Passé nég.</td><td>い → くなかった</td><td>おおき<b>くなかった</b> (n'était pas grand)</td></tr>
        </table>
        <p style="font-size:16px; color:#ffd700; margin-top:0; margin-bottom:15px;">⚠️ <b>いい (bon)</b> est irrégulier : よくない, よかった, よくなかった</p>

        <h2 style="color:#00b4d8; margin-top:15px; margin-bottom:5px;">Adjectifs en な (na-adjectives)</h2>
        <p style="font-size:16px; line-height:1.4; margin-top:0;">Se comportent comme des noms, on utilise <b>です</b>.</p>
        <table width="100%" border="1" cellspacing="0" cellpadding="8" style="border-collapse:collapse; border-color:#252540; background-color:#13132b; margin-top:5px; margin-bottom:0; font-size:16px;">
            <tr bgcolor="#1a1a3e">
                <th align="left" style="color:#00b4d8;">Forme</th>
                <th align="left" style="color:#00b4d8;">Exemple (しずか - calme)</th>
            </tr>
            <tr><td>Affirmatif</td><td>しずか<b>です</b></td></tr>
            <tr><td>Négatif</td><td>しずか<b>じゃないです</b></td></tr>
            <tr><td>Passé</td><td>しずか<b>でした</b></td></tr>
            <tr><td>Passé nég.</td><td>しずか<b>じゃなかったです</b></td></tr>
        </table>
        """,
        "quiz": [
            {"q": "おおきい (grand) → négatif ?", "romaji": "ookii", "a": "おおきくない", "choices": ["おおきくない","おおきじゃない","おおきません","おおきない"]},
            {"q": "いい (bon) → passé ?", "romaji": "ii", "a": "よかった", "choices": ["よかった","いかった","いいでした","よいかった"]},
            {"q": "しずか (calme) → négatif poli ?", "romaji": "shizuka", "a": "しずかじゃないです", "choices": ["しずかじゃないです","しずかくない","しずかません","しずかないです"]},
            {"q": "おいしい (délicieux) → passé ?", "romaji": "oishii", "a": "おいしかった", "choices": ["おいしかった","おいしいでした","おいしくない","おいしかったです"]},
            {"q": "げんき (en forme) → passé ?", "romaji": "genki", "a": "げんきでした", "choices": ["げんきでした","げんきかった","げんきじゃなかった","げんきです"]},
            {"q": "あつい (chaud) → passé négatif ?", "romaji": "atsui", "a": "あつくなかった", "choices": ["あつくなかった","あついくなかった","あついじゃなかった","あつくない"]},
            {"q": "ひま (libre/disponible) → négatif poli ?", "romaji": "hima", "a": "ひまじゃないです", "choices": ["ひまじゃないです","ひまくない","ひまません","ひまないです"]},
            {"q": "わるい (mauvais) → passé ?", "romaji": "warui", "a": "わるかった", "choices": ["わるかった","わるいでした","わるくなかった","わるいです"]}
        ]
    },
]

def get_lesson_ids():
    return [l["id"] for l in LESSONS]

def get_lesson(lesson_id):
    for l in LESSONS:
        if l["id"] == lesson_id:
            return l
    return None

def get_categories():
    cats = []
    for l in LESSONS:
        if l["category"] not in cats:
            cats.append(l["category"])
    return cats

def get_lessons_by_category():
    result = {}
    for l in LESSONS:
        cat = l["category"]
        if cat not in result:
            result[cat] = []
        result[cat].append(l)
    return result