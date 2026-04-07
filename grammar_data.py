"""
grammar_data.py — Fiches de grammaire japonaise + quiz
"""

LESSONS = [
    {
        "id": "particles_wa_ga",
        "title": "は (wa) et が (ga)",
        "category": "Particules",
        "content": """
## は (wa) — Particule de thème
Marque le **thème** de la phrase (ce dont on parle).

**Exemples :**
- わたし**は** がくせいです → Je **suis** étudiant (en parlant de moi)
- きょう**は** あついです → Aujourd'hui il fait chaud

## が (ga) — Particule de sujet
Marque le **sujet** grammatical, souvent pour une info nouvelle ou une emphase.

**Exemples :**
- だれ**が** きましたか？ → Qui est venu ?
- ねこ**が** います → Il y a un chat

## 💡 Astuce
- **は** = "En ce qui concerne X..." (thème connu)
- **が** = "C'est X qui..." (info nouvelle, emphase)
""",
        "quiz": [
            {"q": "わたし___がくせいです (Je suis étudiant)", "a": "は", "choices": ["は","が","を","に"]},
            {"q": "だれ___きましたか (Qui est venu ?)", "a": "が", "choices": ["は","が","を","で"]},
            {"q": "きょう___いいてんきです (Aujourd'hui il fait beau)", "a": "は", "choices": ["は","が","に","で"]},
        ]
    },
    {
        "id": "particles_wo_ni_de",
        "title": "を (wo), に (ni), で (de)",
        "category": "Particules",
        "content": """
## を (wo) — Complément d'objet direct
Marque l'objet de l'action (ce qui est fait).

- パン**を** たべます → Je mange **du pain**
- ほん**を** よみます → Je lis **un livre**

## に (ni) — Direction / Lieu / Temps
- がっこう**に** いきます → Je vais **à** l'école (direction)
- 7じ**に** おきます → Je me lève **à** 7h (temps)
- いえ**に** います → Je suis **à** la maison (existence)

## で (de) — Lieu d'action / Moyen
- レストラン**で** たべます → Je mange **au** restaurant (lieu d'action)
- バス**で** いきます → J'y vais **en** bus (moyen)
""",
        "quiz": [
            {"q": "パン___たべます (Je mange du pain)", "a": "を", "choices": ["を","に","で","が"]},
            {"q": "がっこう___いきます (Je vais à l'école)", "a": "に", "choices": ["を","に","で","は"]},
            {"q": "レストラン___たべます (Je mange au restaurant)", "a": "で", "choices": ["を","に","で","が"]},
            {"q": "バス___いきます (J'y vais en bus)", "a": "で", "choices": ["を","に","で","は"]},
        ]
    },
    {
        "id": "particles_no_mo_ka",
        "title": "の (no), も (mo), か (ka)",
        "category": "Particules",
        "content": """
## の (no) — Possession / Lien
Lie deux noms (comme « de » en français).

- わたし**の** ほん → **Mon** livre
- にほん**の** たべもの → La nourriture **du** Japon

## も (mo) — Aussi / Non plus
Remplace は/が pour dire "aussi".

- わたし**も** がくせいです → Moi **aussi** je suis étudiant

## か (ka) — Question
Se place en fin de phrase pour poser une question.

- がくせいです**か** → Êtes-vous étudiant **?**
- なにをたべます**か** → Que mangez-vous **?**
""",
        "quiz": [
            {"q": "わたし___ほん (Mon livre)", "a": "の", "choices": ["の","も","か","は"]},
            {"q": "わたし___がくせいです (Moi aussi je suis étudiant)", "a": "も", "choices": ["は","が","も","の"]},
            {"q": "がくせいです___ (question)", "a": "か", "choices": ["か","の","も","ね"]},
        ]
    },
    {
        "id": "verb_masu",
        "title": "Forme ます (masu)",
        "category": "Conjugaison",
        "content": """
## La forme ます — Forme polie

C'est la forme la plus utilisée en conversation polie.

| Forme | Signification | Exemple |
|-------|--------------|---------|
| ～ます | Présent affirmatif | たべ**ます** (je mange) |
| ～ません | Présent négatif | たべ**ません** (je ne mange pas) |
| ～ました | Passé affirmatif | たべ**ました** (j'ai mangé) |
| ～ませんでした | Passé négatif | たべ**ませんでした** (je n'ai pas mangé) |

## Exemples
- いきます → je vais
- いきません → je ne vais pas
- いきました → je suis allé
- いきませんでした → je ne suis pas allé
""",
        "quiz": [
            {"q": "たべます → négatif présent ?", "a": "たべません", "choices": ["たべません","たべました","たべませんでした","たべて"]},
            {"q": "いきます → passé affirmatif ?", "a": "いきました", "choices": ["いきません","いきました","いきませんでした","いって"]},
            {"q": "のみます → passé négatif ?", "a": "のみませんでした", "choices": ["のみません","のみました","のみませんでした","のんで"]},
        ]
    },
    {
        "id": "verb_te",
        "title": "Forme て (te)",
        "category": "Conjugaison",
        "content": """
## La forme て — Connexion et demandes

Utilisée pour : enchaîner des actions, faire des demandes, et construire des formes grammaticales.

## Règles de transformation (Groupe 1 - Godan)
| Terminaison | → Forme て | Exemple |
|------------|-----------|---------|
| う, つ, る | → って | かう → か**って** |
| む, ぶ, ぬ | → んで | のむ → の**んで** |
| く | → いて | かく → か**いて** |
| ぐ | → いで | およぐ → およ**いで** |
| す | → して | はなす → はな**して** |

## Groupe 2 (Ichidan) : る → て
- たべる → たべ**て**
- みる → み**て**

## Irréguliers
- する → **して**
- くる → **きて**

## Usages
- ～てください = S'il vous plaît (faites...)
- ～ています = Être en train de...
""",
        "quiz": [
            {"q": "たべる → forme て ?", "a": "たべて", "choices": ["たべて","たべって","たべんで","たべいて"]},
            {"q": "のむ → forme て ?", "a": "のんで", "choices": ["のんで","のって","のいて","のして"]},
            {"q": "かく → forme て ?", "a": "かいて", "choices": ["かいて","かって","かんで","かして"]},
            {"q": "する → forme て ?", "a": "して", "choices": ["して","すって","すんで","すいて"]},
        ]
    },
    {
        "id": "adjectives",
        "title": "Adjectifs い et な",
        "category": "Adjectifs",
        "content": """
## Adjectifs en い (i-adjectives)
Se conjuguent directement.

| Forme | Règle | Exemple (おおきい) |
|-------|-------|-------------------|
| Affirmatif | そのまま | おおき**い** (grand) |
| Négatif | い → くない | おおき**くない** (pas grand) |
| Passé | い → かった | おおき**かった** (était grand) |
| Passé nég. | い → くなかった | おおき**くなかった** |

⚠️ **いい** (bon) est irrégulier : よくない, よかった, よくなかった

## Adjectifs en な (na-adjectives)
Se comportent comme des noms + です.

| Forme | Exemple (しずか) |
|-------|-----------------|
| Affirmatif | しずか**です** |
| Négatif | しずか**じゃないです** |
| Passé | しずか**でした** |
| Passé nég. | しずか**じゃなかったです** |
""",
        "quiz": [
            {"q": "おおきい → négatif ?", "a": "おおきくない", "choices": ["おおきくない","おおきじゃない","おおきません","おおきない"]},
            {"q": "いい → passé ?", "a": "よかった", "choices": ["よかった","いかった","いいでした","よいかった"]},
            {"q": "しずか → négatif poli ?", "a": "しずかじゃないです", "choices": ["しずかじゃないです","しずかくない","しずかません","しずかないです"]},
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
