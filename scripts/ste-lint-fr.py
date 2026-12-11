#!/usr/bin/env python3
"""Linter déterministe pour les règles structurelles du français technique simplifié.

Adaptation française de scripts/ste-lint.py du dépôt
https://github.com/danyuchn/asd-ste100-skill (licence MIT).

Il vérifie : point-virgule, locutions verbales floues, anglicismes de sens,
remplissage, tournures nominales, adjectifs marketing, longueur des phrases,
rotation de synonymes, conjonctions pendantes en fin d'élément de liste
(règles bloquantes), voix passive, « on » impersonnel et temps composés
(règles indicatives).

Il ne signale jamais les précautions ni la modalité (peut, pourrait,
peut-être, conditionnel) : la confiance de l'auteur fait partie du contenu.

Lit l'entrée standard si aucun FICHIER n'est donné. Renvoie le code 1 quand
les infractions bloquantes dépassent --baseline (0 par défaut).
Bibliothèque standard Python seulement.
"""

import argparse
import json
import re
import sys

BLOQUANT = "bloquant"
INDICATIF = "indicatif"

MAX_WORDS = 25  # limite des descriptions. Celle des instructions (20) demande le contexte.

# Normalisation caractère pour caractère : les colonnes restent justes.
NORMALIZE = str.maketrans({
    "’": "'", "ʼ": "'", " ": " ", " ": " ",
    " ": " ", " ": " ", " ": " ",
})

LETTER = r"[^\W\d_]"
NOT_WORD_BEFORE = r"(?<![^\W_])"
NOT_WORD_AFTER = r"(?![^\W_])"


def _w(pattern):
    """Entoure un motif de limites de mots compatibles avec les lettres accentuées."""
    return NOT_WORD_BEFORE + "(?:" + pattern + ")" + NOT_WORD_AFTER


# --- Formes verbales utiles -------------------------------------------------

METTRE = r"(?:mett\w*|met|mets|mis|mise|mises)"
FAIRE = r"(?:fai\w*|fera\w*|ferai\w*|feron\w*|ferez|fasse\w*|font|fit)"
ETRE = (r"(?:est|sont|était|étaient|été|être|sera|seront|serait|seraient"
        r"|soit|soient|fut|furent|étant)")
ADVERBS = (r"(?:pas|plus|jamais|déjà|toujours|souvent|bien|mal|aussi|encore|ensuite"
           r"|parfois|enfin|alors|ainsi|désormais|très|trop|peu|tout|\w+ment)")

# Participes passés irréguliers ou en -i, -u, -is, -it, -ert (sans l'accord).
IRREGULAR_PP = (
    "fait|dit|écrit|produit|construit|détruit|traduit|réduit|introduit|conduit|instruit|cuit"
    "|pris|compris|appris|repris|surpris|mis|permis|transmis|soumis|admis|omis|promis|émis|remis"
    "|acquis|requis|conquis|assis|inclus|exclu|conclu|joint|atteint|éteint|peint|craint|contraint"
    "|ouvert|offert|couvert|découvert|souffert"
    "|reçu|vu|lu|connu|perdu|rendu|vendu|attendu|entendu|répondu|descendu|défendu|étendu|fondu"
    "|tendu|suspendu|interrompu|corrompu|rompu|battu|débattu|abattu|combattu|résolu|dissous"
    "|obtenu|tenu|maintenu|contenu|retenu|soutenu|venu|devenu|survenu|prévu|revu|pourvu|voulu"
    "|fini|défini|choisi|rempli|établi|garanti|saisi|servi|suivi|fourni|réuni|bâti|uni|puni"
    "|investi|converti|réussi|agi|réagi|enrichi|élargi|ralenti|réfléchi|rafraîchi|parti|sorti"
)
PP_REGULAR = LETTER + r"+(?:é|ée|és|ées)"
PP_PASSIVE = r"(?:" + PP_REGULAR + r"|(?:" + IRREGULAR_PP + r")(?:es|e|s)?)"
PP_ANY = r"(?:" + PP_REGULAR + r"|(?:" + IRREGULAR_PP + r"|été|eu|pu|su|dû|bu|cru|plu|valu|fallu|mort|né)(?:es|e|s)?)"

# Verbes conjugués avec « être » au passé composé : leur participe n'est pas un passif.
_MOVEMENT_BASES = (
    "arrivé allé venu parti entré sorti monté descendu né mort resté tombé retourné devenu"
    " revenu passé décédé apparu intervenu parvenu survenu rentré reparti redevenu ressorti"
    " remonté redescendu retombé censé"
).split()
MOVEMENT_FORMS = {b + suffix for b in _MOVEMENT_BASES for suffix in ("", "e", "s", "es")}
MOVEMENT_PP = "|".join(sorted(MOVEMENT_FORMS, key=len, reverse=True))

NOUN_ACTION = LETTER + r"+(?:tion|sion|ment|age|ure|ance|ence|yse|ise)s?"
NOUN_ACTION_STRICT = LETTER + r"+(?:tion|sion|yse|ment)s?"
DETERMINER = r"(?:la\s+|l'\s*|une\s+|un\s+|le\s+|les\s+|des\s+)"

# --- Règles par expression régulière ------------------------------------------
# (identifiant, niveau, motif, message)

RULES = [
    ("point-virgule", BLOQUANT, re.compile(r";"),
     "STE interdit le point-virgule (règle 8.1). Écrivez des phrases séparées."),

    # Locutions verbales floues (adaptation de la règle 9.3)
    ("locution-verbale", BLOQUANT, re.compile(_w(METTRE + r"\s+en\s+place"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (installer, créer, organiser)."),
    ("locution-verbale", BLOQUANT, re.compile(_w(METTRE + r"\s+en\s+(?:œ|oe)uvre"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (appliquer, réaliser)."),
    ("locution-verbale", BLOQUANT, re.compile(_w(FAIRE + r"\s+appel\s+(?:à|au|aux)"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (utiliser, appeler)."),
    ("locution-verbale", BLOQUANT, re.compile(_w(FAIRE + r"\s+en\s+sorte\s+(?:que|qu')"), re.I),
     "Locution verbale floue. Nommez l'action directement."),
    ("locution-verbale", BLOQUANT,
     re.compile(_w(r"(?:se|me|te|nous|vous)\s+pench\w*\s+sur"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (étudier, examiner)."),
    ("locution-verbale", BLOQUANT,
     re.compile(_w(r"jet\w*\s+un\s+(?:coup\s+d'\s*)?(?:œ|oe)il"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (lire, examiner)."),
    ("locution-verbale", BLOQUANT,
     re.compile(_w(r"(?:reven\w*|revien\w*|reviendr\w*)\s+vers"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (répondre à, recontacter)."),
    ("locution-verbale", BLOQUANT,
     re.compile(_w(r"(?:prend\w*|pri[st]e?s?|prenn\w*)\s+contact\s+avec"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (contacter)."),
    ("locution-verbale", BLOQUANT, re.compile(_w(r"donn\w*\s+suite\s+(?:à|au|aux)"), re.I),
     "Locution verbale floue. Utilisez un verbe simple (répondre à, traiter)."),

    # Anglicismes de sens
    ("anglicisme", BLOQUANT,
     re.compile(_w(r"impact(?:er|e|es|ons|ez|ent|é|ée|és|ées|ait|aient|ant|era\w*|erai\w*|eron\w*)"), re.I),
     "Anglicisme (« impacter »). Écrivez « modifier », « toucher » ou « avoir un effet sur »."),
    ("anglicisme", BLOQUANT,
     re.compile(_w(r"adress\w*\s+(?:le|la|les|ce|cet|cette|ces|un|une|des|du|son|sa|ses|leur|leurs)\s+"
                   r"(?:problèmes?|questions?|sujets?|points?|besoins?|risques?|bugs?|tickets?)"), re.I),
     "Anglicisme (« adresser un problème »). Écrivez « traiter » ou « résoudre »."),
    ("anglicisme", BLOQUANT, re.compile(_w(FAIRE + r"\s+sens"), re.I),
     "Anglicisme (« faire sens »). Écrivez « avoir du sens » ou donnez la raison."),
    ("anglicisme", BLOQUANT,
     re.compile(_w(r"(?:est|sont|suis|es|êtes|sommes|être|était|étaient|sera|seront|serait)"
                   r"\s+en\s+charge\s+(?:de|du|des|d')"), re.I),
     "Anglicisme (« être en charge de »). Écrivez « être responsable de »."),
    ("anglicisme", BLOQUANT, re.compile(_w(r"check(?:er|é|ée|és|ées|ez|ons)"), re.I),
     "Anglicisme (« checker »). Écrivez « vérifier »."),
    ("anglicisme", BLOQUANT, re.compile(_w(r"updat(?:er|é|ée|és|ées|ez)"), re.I),
     "Anglicisme (« updater »). Écrivez « mettre à jour »."),

    # Remplissage
    ("remplissage", BLOQUANT, re.compile(_w(r"afin\s+(?:de|d')"), re.I),
     "Remplissage. Écrivez « pour »."),
    ("remplissage", BLOQUANT, re.compile(_w(r"afin\s+(?:que|qu')"), re.I),
     "Remplissage. Écrivez « pour que »."),
    ("remplissage", BLOQUANT, re.compile(_w(r"(?:dans\s+le|au)\s+cas\s+(?:où|d')"), re.I),
     "Remplissage. Écrivez « si »."),
    ("remplissage", BLOQUANT,
     re.compile(_w(r"il\s+(?:convient\s+de|est\s+à|est\s+important\s+de|faut)\s+noter\s+(?:que|qu')"
                   r"|notons\s+(?:que|qu')"), re.I),
     "Remplissage. Supprimez l'expression et énoncez le fait."),
    ("remplissage", BLOQUANT, re.compile(_w(r"au\s+niveau\s+(?:de|du|des|d')"), re.I),
     "Remplissage. Écrivez la préposition exacte (dans, pour, sur)."),
    ("remplissage", BLOQUANT, re.compile(_w(r"en\s+termes\s+(?:de|d')"), re.I),
     "Remplissage. Écrivez la préposition exacte (pour, en)."),
    ("remplissage", BLOQUANT, re.compile(_w(r"à\s+l'heure\s+actuelle"), re.I),
     "Remplissage. Écrivez « maintenant » ou donnez la date."),
    ("remplissage", BLOQUANT,
     re.compile(r"(?<!donner )(?<!donnez )(?<!donne )(?<!donnent )(?<!donné )(?<!donnons )"
                + _w(r"suite\s+(?:à|au|aux)"), re.I),
     "Remplissage. Écrivez « après »."),
    ("remplissage", BLOQUANT, re.compile(_w(r"préalablement\s+(?:à|au|aux)"), re.I),
     "Remplissage. Écrivez « avant »."),
    ("remplissage", BLOQUANT,
     re.compile(_w(r"de\s+(?:manière|façon)\s+à|en\s+vue\s+(?:de|d')|dans\s+le\s+but\s+(?:de|d')"), re.I),
     "Remplissage. Écrivez « pour »."),
    ("remplissage", BLOQUANT, re.compile(_w(r"à\s+l'aide\s+(?:de|du|des|d')"), re.I),
     "Remplissage. Écrivez « avec »."),
    ("remplissage", BLOQUANT, re.compile(_w(r"par\s+le\s+biais\s+(?:de|du|des|d')"), re.I),
     "Remplissage. Écrivez « par » ou « avec »."),
    ("remplissage", BLOQUANT, re.compile(_w(r"en\s+ce\s+qui\s+concerne"), re.I),
     "Remplissage. Écrivez « pour » ou « sur »."),

    # Tournures nominales (règle 3.7)
    ("nominalisation", BLOQUANT,
     re.compile(_w(r"proc[éè]d\w*\s+(?:à\s+(?:la\s+|l'\s*|une\s+|un\s+)|au\s+|aux\s+)" + NOUN_ACTION), re.I),
     "Action figée en nom. Utilisez le verbe (vérifier, pas procéder à la vérification)."),
    ("nominalisation", BLOQUANT,
     re.compile(_w(r"(?:effectu\w*|réalis\w*|opér\w*)\s+" + DETERMINER + NOUN_ACTION), re.I),
     "Action figée en nom. Utilisez le verbe (analyser, pas effectuer une analyse)."),
    ("nominalisation", BLOQUANT,
     re.compile(_w(FAIRE + r"\s+" + DETERMINER + NOUN_ACTION_STRICT), re.I),
     "Action figée en nom. Utilisez le verbe (vérifier, pas faire une vérification)."),

    # Adjectifs marketing
    ("adjectif-marketing", BLOQUANT,
     re.compile(_w(r"robuste(?:s|ment)?|puissante?s?|innovante?s?|révolutionnaires?|de\s+pointe"
                   r"|fluides?|fluidement|de\s+manière\s+fluide|sans\s+effort|ultra[- ]?rapides?"
                   r"|intuitifs?|intuitives?|intuitivement|clés?\s+en\s+main|haut\s+de\s+gamme"
                   r"|dernier\s+cri|incontournables?|performante?s?|de\s+classe\s+mondiale"
                   r"|à\s+l'état\s+de\s+l'art|seamless(?:ly)?|cutting-edge|best-in-class|world-class"
                   r"|next-gen|game-chang(?:ing|er)"), re.I),
     "Adjectif marketing. Supprimez-le, ou remplacez-le par la mesure qui justifie l'affirmation."),

    # Voix passive (indicatif)
    ("voix-passive", INDICATIF,
     re.compile(r"(?<!-)(?<!s')(?<!s' )(?<!se )(?<!me )(?<!te )"
                + _w(ETRE + r"(?:\s+" + ADVERBS + r"){0,2}\s+(?!(?:" + MOVEMENT_PP + r")"
                     + NOT_WORD_AFTER + r")" + PP_PASSIVE), re.I),
     "Voix passive possible. Nommez l'acteur et utilisez un verbe actif, sauf si l'acteur est "
     "inconnu ou sans importance."),
    ("on-impersonnel", INDICATIF,
     re.compile(NOT_WORD_BEFORE + r"(?<!-)[Oo]n(?=\s+(?:ne\s+|n'\s*)?" + LETTER + ")"),
     "« On » cache l'acteur. Nommez qui agit, sauf si l'acteur est inconnu ou sans importance."),

    # Temps composés (indicatif). Le passé composé est permis. Le conditionnel passé
    # (« aurait échoué ») et le modal + infinitif passé (« peut avoir échoué ») sont
    # des précautions protégées : aucun motif ci-dessous ne les touche.
    ("temps-compose", INDICATIF,
     re.compile(_w(r"(?:avais|avait|avions|aviez|avaient)(?:\s+" + ADVERBS + r"){0,2}\s+" + PP_ANY), re.I),
     "Plus-que-parfait. Utilisez le passé composé, sauf si l'ordre entre deux faits passés compte "
     "(alors gardez-le et signalez-le)."),
    ("temps-compose", INDICATIF,
     re.compile(_w(r"(?:étais|était|étions|étiez|étaient)(?:\s+" + ADVERBS + r"){0,2}\s+(?:"
                   + MOVEMENT_PP + r")"), re.I),
     "Plus-que-parfait. Utilisez le passé composé, sauf si l'ordre entre deux faits passés compte "
     "(alors gardez-le et signalez-le)."),
    ("temps-compose", INDICATIF,
     re.compile(_w(r"(?:aurai|auras|aura|aurons|aurez|auront)(?:\s+" + ADVERBS + r"){0,2}\s+" + PP_ANY
                   + r"|(?:serai|seras|sera|serons|serez|seront)(?:\s+" + ADVERBS + r"){0,2}\s+(?:"
                   + MOVEMENT_PP + r")"), re.I),
     "Futur antérieur. Utilisez le futur simple ou le présent (« quand le job a terminé »)."),
    ("temps-compose", INDICATIF,
     re.compile(_w(r"(?:eus|eut|eûmes|eûtes|eurent)\s+" + PP_ANY
                   + r"|fut|furent|firent|devint|devinrent"), re.I),
     "Passé simple ou passé antérieur. Utilisez le passé composé."),
]

# Un mot, un sens : verbes souvent alternés pour la même action.
# Les formes qui sont aussi des noms ou des adjectifs courants (« le contrôle »,
# « une adresse valide », « un employé ») sont exclues.
_ER_ENDINGS = ("er", "e", "es", "ons", "ez", "ent", "é", "ée", "és", "ées", "ant", "era",
               "erai", "eras", "erons", "erez", "eront", "ait", "aient", "ais", "erait",
               "eraient", "ions", "iez")


def _er(stem, exclude=(), extra=()):
    forms = {stem + e for e in _ER_ENDINGS} | set(extra)
    return forms - set(exclude)


def _accent_er(stem_e, stem_é):
    """Verbes en -érer / -éter : récupère, récupérons."""
    forms = {stem_é + e for e in _ER_ENDINGS if not e.startswith("e") or e.startswith("er")}
    forms |= {stem_e + e for e in ("e", "es", "ent")}
    forms |= {stem_é + e for e in ("er", "era", "erai", "eras", "erons", "erez", "eront",
                                    "erait", "eraient")}
    return forms


SYNONYM_GROUPS = [
    (("vérifier", _er("vérifi")),
     ("contrôler", _er("contrôl", exclude=("contrôle", "contrôles"))),
     ("valider", _er("valid", exclude=("valide", "valides"))),
     ("confirmer", _er("confirm"))),
    (("supprimer", _er("supprim")),
     ("effacer", _er("effac", extra=("effaçons", "effaçant", "effaçait", "effaçaient"))),
     ("retirer", _er("retir"))),
    (("démarrer", _er("démarr")),
     ("lancer", _er("lanc", exclude=("lance",),
                    extra=("lance", "lançons", "lançant", "lançait", "lançaient"))),
     ("commencer", _er("commenc", extra=("commençons", "commençant", "commençait", "commençaient")))),
    (("arrêter", _er("arrêt", exclude=("arrêt",))),
     ("stopper", _er("stopp")),
     ("interrompre", {"interrompre", "interromps", "interrompt", "interrompons", "interrompez",
                      "interrompent", "interrompu", "interrompue", "interrompus", "interrompues",
                      "interrompant", "interrompra", "interromprai", "interrompront",
                      "interrompait", "interrompaient"})),
    (("afficher", _er("affich", exclude=("affiche", "affiches"))),
     ("montrer", _er("montr"))),
    (("utiliser", _er("utilis")),
     ("employer", {"employer", "emploie", "emploies", "emploient", "employons", "employez",
                   "employant", "emploiera", "emploieront", "employait", "employaient"}),
     ("exploiter", _er("exploit"))),
    (("corriger", _er("corrig", extra=("corrigeons", "corrigeant", "corrigeait", "corrigeaient"))),
     ("réparer", _er("répar"))),
    (("envoyer", {"envoyer", "envoie", "envoies", "envoient", "envoyons", "envoyez", "envoyé",
                  "envoyée", "envoyés", "envoyées", "envoyant", "enverra", "enverrai",
                  "enverront", "envoyait", "envoyaient"}),
     ("transmettre", {"transmettre", "transmet", "transmets", "transmettons", "transmettez",
                      "transmettent", "transmis", "transmise", "transmises", "transmettant",
                      "transmettra", "transmettront", "transmettait", "transmettaient"})),
    (("obtenir", {"obtenir", "obtiens", "obtient", "obtenons", "obtenez", "obtiennent",
                  "obtenu", "obtenue", "obtenus", "obtenues", "obtenant", "obtiendra",
                  "obtiendront", "obtenait", "obtenaient"}),
     ("récupérer", _accent_er("récupèr", "récupér"))),
    (("modifier", _er("modifi")),
     ("changer", _er("chang", extra=("changeons", "changeant", "changeait", "changeaient")))),
]

WORD_RE = re.compile(LETTER + r"(?:[^\W_]|-(?=[^\W_]))*")
SYNONYM_INDEX = {}
for _gi, _group in enumerate(SYNONYM_GROUPS):
    for _base, _forms in _group:
        for _form in _forms:
            SYNONYM_INDEX[_form] = (_gi, _base)

ALL_RULE_IDS = sorted({r[0] for r in RULES} | {"phrase-longue", "rotation-synonymes",
                                               "conjonction-pendante"})

# --- Analyse du Markdown -------------------------------------------------------

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
BLOCKQUOTE = re.compile(r"^ {0,3}(?:> ?)+")
LIST_ITEM = re.compile(r"^( {0,3})([-*+]|\d{1,9}[.)])( +|$)")
HEADING = re.compile(r"^ {0,3}#{1,6}(?:\s|$)")
THEMATIC = re.compile(r"^ {0,3}(?:(?:-\s*){3,}|(?:\*\s*){3,}|(?:_\s*){3,}|(?:=\s*){3,})$")
TABLE_SEPARATOR_CELL = re.compile(r"^\s*:?-+:?\s*$")
LINK_TARGET = re.compile(r"\]\([^)\s]*(?:\s+\"[^\"]*\")?\)")
AUTOLINK = re.compile(r"<[A-Za-z][\w+.-]*:[^>\s]*>")
BARE_URL = re.compile(r"https?://\S+")
HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
CONJUNCTION_END = re.compile(NOT_WORD_BEFORE + r"(?:et|ou)\s*$", re.I)

SENTENCE_END = re.compile(r"[.!?…]+[»\"'”)\]*_]*(?=\s|$)")
ABBREVIATIONS = {"p.", "ex.", "cf.", "env.", "etc.", "m.", "mme.", "mlle.", "fig.", "vol.",
                 "art.", "chap.", "n°.", "resp.", "min.", "max.", "c.-à-d.", "c.à.d.", "vs.",
                 "approx.", "éd.", "dr.", "pr."}


def _mask(text, start, end):
    return text[:start] + " " * (end - start) + text[end:]


def _mask_all(text, pattern):
    for m in pattern.finditer(text):
        text = _mask(text, m.start(), m.end())
    return text


def _mask_inline(line, state):
    """Masque le code en ligne, les commentaires HTML, les liens et les balises.

    La chaîne rendue a la même longueur que LINE, donc les colonnes restent justes.
    STATE garde un commentaire HTML ouvert d'une ligne à l'autre.
    """
    out = line
    pos = 0
    if state.get("comment"):
        end = out.find("-->")
        if end < 0:
            return " " * len(out)
        out = _mask(out, 0, end + 3)
        state["comment"] = False
        pos = end + 3
    while True:
        start = out.find("<!--", pos)
        if start < 0:
            break
        end = out.find("-->", start + 4)
        if end < 0:
            out = _mask(out, start, len(out))
            state["comment"] = True
            break
        out = _mask(out, start, end + 3)
        pos = end + 3
    # code en ligne : une suite de N accents graves se ferme sur une suite de N
    runs = list(re.finditer(r"`+", out))
    i = 0
    while i < len(runs):
        opening = runs[i]
        for j in range(i + 1, len(runs)):
            if len(runs[j].group()) == len(opening.group()):
                out = _mask(out, opening.start(), runs[j].end())
                i = j
                break
        i += 1
    out = _mask_all(out, LINK_TARGET)
    out = _mask_all(out, AUTOLINK)
    out = _mask_all(out, BARE_URL)
    out = _mask_all(out, HTML_TAG)
    out = re.sub(r"!?\[|\]", lambda m: " " * len(m.group()), out)
    return out


def _count_words(text):
    return sum(1 for token in text.split() if re.search(r"[^\W_]", token))


def _sentence_spans(text):
    """Découpe TEXT en phrases. Rend des couples (début, fin)."""
    spans, start = [], 0
    for m in SENTENCE_END.finditer(text):
        before = text[:m.start() + 1].split()
        token = (before[-1] if before else "").lower().strip("«\"'(")
        if token in ABBREVIATIONS or re.fullmatch(r"(?:[^\W\d_]\.){1,}", token):
            following = re.match(r"\s*(\S)", text[m.end():])
            if not following or not following.group(1).isupper():
                continue
            if token in {"p.", "ex.", "cf.", "c.-à-d.", "m.", "mme.", "dr.", "pr."}:
                continue
        following = re.match(r"\s*(\S)", text[m.end():])
        if following and following.group(1).islower():
            continue
        spans.append((start, m.end()))
        start = m.end()
    if text[start:].strip():
        spans.append((start, len(text)))
    return spans


class Block:
    """Un bloc de prose : paragraphe, titre, élément de liste ou cellule de tableau."""

    def __init__(self, kind, lineno=0, col=0):
        self.kind = kind
        self.lineno = lineno
        self.col = col
        self.pieces = []  # (lineno, colonne de départ, texte masqué)

    def add(self, lineno, col, text):
        self.pieces.append((lineno, col, text))


def _block_findings(block, filename):
    findings = []
    if not block.pieces:
        return findings
    offsets, joined, position = [], [], 0
    for lineno, col, text in block.pieces:
        offsets.append((position, lineno, col))
        joined.append(text)
        position += len(text) + 1
    text = " ".join(joined)
    for start, end in _sentence_spans(text):
        sentence = text[start:end]
        lead = len(sentence) - len(sentence.lstrip())
        n = _count_words(sentence)
        if n <= MAX_WORDS:
            continue
        absolute = start + lead
        base, lineno, col = offsets[0]
        for offset in offsets:
            if offset[0] <= absolute:
                base, lineno, col = offset
        findings.append({"file": filename, "line": lineno, "col": col + absolute - base + 1,
                         "rule": "phrase-longue", "level": BLOQUANT, "match": f"{n} mots",
                         "message": f"La phrase compte {n} mots (limite {MAX_WORDS}). Coupez-la."})
    if block.kind == "item":
        last = text.rstrip()
        if CONJUNCTION_END.search(last):
            findings.append({"file": filename, "line": block.lineno, "col": block.col + 1,
                             "rule": "conjonction-pendante", "level": BLOQUANT,
                             "match": last.split()[-1],
                             "message": "L'élément de liste finit par une conjonction. Terminez "
                                        "la phrase ou fusionnez l'élément avec le suivant."})
    return findings


def lint(text, filename="<stdin>"):
    findings = []
    words_total = 0
    seen_synonyms = {}
    lines = text.splitlines()
    fence = None
    state = {}
    block = None
    blocks = []
    previous_quoted = False

    def flush():
        nonlocal block
        if block is not None:
            blocks.append(block)
        block = None

    start = 0
    if lines and lines[0].strip() == "---":  # en-tête YAML
        for k in range(1, len(lines)):
            if lines[k].strip() in ("---", "..."):
                start = k + 1
                break

    for index in range(start, len(lines)):
        lineno = index + 1
        raw = lines[index].translate(NORMALIZE)
        quote = BLOCKQUOTE.match(raw)
        skip = quote.end() if quote else 0
        rest = raw[skip:]
        if bool(quote) != previous_quoted:
            flush()  # une citation commence ou finit : nouveau bloc
        previous_quoted = bool(quote)
        marker = LIST_ITEM.match(rest)
        after_marker = rest[marker.end():] if marker else rest

        fence_match = FENCE.match(rest) or (marker and FENCE.match(after_marker))
        if fence is not None:
            closing = FENCE.match(rest)
            if (closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence)
                    and not rest[closing.end():].strip()):
                fence = None
            continue
        if fence_match:
            flush()
            fence = fence_match.group(1)
            continue

        if not rest.strip():
            flush()
            continue
        if THEMATIC.match(rest):
            flush()
            continue

        masked = _mask_inline(raw, state)
        masked = _mask(masked, 0, skip)
        if marker:
            masked = _mask(masked, skip, skip + marker.end())

        stripped = rest.strip()
        is_table = stripped.startswith("|") and stripped.count("|") >= 2
        if is_table:
            flush()
            cells = [c for c in stripped.strip("|").split("|")]
            if all(TABLE_SEPARATOR_CELL.match(c) for c in cells if c.strip()):
                continue
            # une cellule = un bloc
            positions = [m.start() for m in re.finditer(r"(?<!\\)\|", masked)]
            for left, right in zip(positions, positions[1:]):
                cell = Block("cell", lineno, left + 1)
                cell.add(lineno, left + 1, masked[left + 1:right])
                blocks.append(cell)
        elif HEADING.match(rest):
            flush()
            heading_mark = re.match(r"\s*#+", masked)
            masked = _mask(masked, 0, heading_mark.end()) if heading_mark else masked
            heading = Block("heading", lineno, 0)
            heading.add(lineno, 0, masked)
            blocks.append(heading)
        elif marker:
            flush()
            block = Block("item", lineno, skip + len(marker.group(1)))
            block.add(lineno, 0, masked)
        else:
            if block is None:
                block = Block("paragraph", lineno, 0)
            block.add(lineno, 0, masked)

        words_total += _count_words(masked)

        for rule_id, level, pattern, message in RULES:
            for m in pattern.finditer(masked):
                findings.append({"file": filename, "line": lineno, "col": m.start() + 1,
                                 "rule": rule_id, "level": level,
                                 "match": lines[index][m.start():m.end()], "message": message})
        for m in WORD_RE.finditer(masked):
            key = SYNONYM_INDEX.get(m.group().lower())
            if key and key not in seen_synonyms:
                seen_synonyms[key] = (lineno, m.start() + 1, m.group())
    flush()

    for b in blocks:
        findings.extend(_block_findings(b, filename))

    for gi, group in enumerate(SYNONYM_GROUPS):
        present = sorted((seen_synonyms[(gi, base)], base) for base, _ in group
                         if (gi, base) in seen_synonyms)
        if len(present) > 1:
            first_base = present[0][1]
            for (lineno, col, match), base in present[1:]:
                findings.append({"file": filename, "line": lineno, "col": col,
                                 "rule": "rotation-synonymes", "level": BLOQUANT, "match": match,
                                 "message": f"« {base} » et « {first_base} » nomment la même action. "
                                            "Choisissez un verbe et gardez-le partout."})

    findings.sort(key=lambda f: (f["line"], f["col"], f["rule"]))
    return findings, words_total


def report(findings, words_total, as_json, hard_count, baseline):
    rate = round(len(findings) * 100 / words_total, 1) if words_total else 0.0
    if as_json:
        print(json.dumps({"violations": findings, "count": len(findings),
                          "hard_count": hard_count, "baseline": baseline,
                          "words": words_total, "per_100_words": rate},
                         indent=2, ensure_ascii=False))
        return
    for f in findings:
        print(f"{f['file']}:{f['line']}:{f['col']} {f['rule']}: {f['message']} [{f['match']}]")
    print(f"\n{len(findings)} infractions ({hard_count} bloquantes, baseline {baseline}), "
          f"{words_total} mots, {rate} pour 100 mots")
    print("Les précautions et la modalité (peut, pourrait, peut-être) ne sont jamais "
          "signalées : la confiance fait partie du contenu.")


# --- Tests intégrés ------------------------------------------------------------

def _rules(text):
    return [f["rule"] for f in lint(text)[0]]


def selftest():
    bad = ("Le panneau est retiré ; mettez en place le job. "
           "Effectuez une analyse du journal robuste. "
           "Nous avions reçu le rapport. "
           "Ce changement impacte l'API. "
           "Redémarrez afin de valider.")
    rules = set(_rules(bad))
    for expected in ("point-virgule", "locution-verbale", "nominalisation", "adjectif-marketing",
                     "voix-passive", "temps-compose", "anglicisme", "remplissage"):
        assert expected in rules, (expected, lint(bad)[0])

    # Les précautions ne sont jamais signalées.
    for hedge in ("La requête a peut-être échoué.",
                  "La requête aurait échoué.",
                  "La requête peut avoir échoué.",
                  "Le délai pourrait venir du cache.",
                  "Le serveur devrait répondre en deux secondes."):
        assert _rules(hedge) == [], (hedge, lint(hedge)[0])

    # Le passé composé est permis, avec avoir et avec être.
    for ok in ("Nous avons reçu le rapport.", "Le job est arrivé à la fin.",
               "Le job est parti hier.", "Une erreur s'est produite.",
               "Les fichiers se sont copiés."):
        assert _rules(ok) == [], (ok, lint(ok)[0])

    # Voix passive avec adverbe et négation.
    assert "voix-passive" in _rules("Le fichier n'est pas supprimé automatiquement.")
    assert "voix-passive" in _rules("La clé a été générée par le serveur.")
    assert "voix-passive" in _rules("Le module doit être configuré.")
    assert "voix-passive" in _rules("Le fichier est mis en cache.")

    # Temps composés évités.
    assert "temps-compose" in _rules("Le job aura terminé avant midi.")
    assert "temps-compose" in _rules("Le job était parti avant la panne.")
    assert "temps-compose" in _rules("Le serveur fut redémarré.")

    # Point-virgule avec espace insécable (typographie française) : une seule alerte.
    findings, _ = lint("Lancez le job ; attendez.")
    assert [f["rule"] for f in findings] == ["point-virgule"], findings
    assert findings[0]["col"] == 15, findings

    # Code en ligne, blocs de code, liens et commentaires ne sont pas de la prose.
    assert _rules("Lancez `a; b` maintenant.") == []
    assert _rules("```\nx = 1; y = 2\n```") == []
    assert _rules("~~~sh\nmettre en place;\n~~~") == []
    assert _rules("Voir [la doc](https://exemple.fr/a;b).") == []
    assert _rules("<!-- note ; interne -->\nTexte.") == []
    assert _rules("<!-- début\nmettez en place ; ici\nfin -->\nTexte.") == []

    # Longueur : la ponctuation isolée de la typographie française ne compte pas.
    sentence = " ".join(["mot"] * 25) + " « » : !"
    assert "phrase-longue" not in _rules(sentence + "."), lint(sentence)[0]
    long_sentence = " ".join(["mot"] * 26) + "."
    findings, _ = lint(long_sentence)
    assert [f["rule"] for f in findings] == ["phrase-longue"], findings
    assert findings[0]["match"] == "26 mots"

    # Une phrase coupée sur deux lignes compte une fois.
    wrapped = " ".join(["mot"] * 15) + "\n" + " ".join(["mot"] * 15) + "."
    findings, _ = lint(wrapped)
    assert [(f["rule"], f["line"], f["col"]) for f in findings] == [("phrase-longue", 1, 1)], findings

    # Les abréviations et « etc. » suivis d'une minuscule ne coupent pas la phrase.
    abbreviated = ("Il lit les fichiers, p. ex. les journaux, etc. et il écrit un résumé "
                   "court pour chaque service du groupe principal de la grande plateforme interne.")
    assert "phrase-longue" in _rules(abbreviated), lint(abbreviated)[0]

    # Chaque cellule de tableau est un bloc à part.
    row = "| " + " ".join(["mot"] * 20) + ". | " + " ".join(["mot"] * 20) + ". |"
    assert "phrase-longue" not in _rules(row)

    # Rotation de synonymes : signalée au premier emploi du second verbe.
    findings, _ = lint("Vérifiez le fichier.\n\nContrôlez la clé.")
    rotation = [f for f in findings if f["rule"] == "rotation-synonymes"]
    assert len(rotation) == 1 and rotation[0]["line"] == 3, findings
    # Les homographes noms ou adjectifs ne comptent pas.
    assert "rotation-synonymes" not in _rules("Vérifiez le fichier. Le contrôle est rapide.")
    assert "rotation-synonymes" not in _rules("Vérifiez que l'adresse est valide.")
    assert "rotation-synonymes" not in _rules("Utilisez la clé. Un employé la garde.")

    # « donner suite à » est une locution, pas du remplissage.
    assert _rules("Nous allons donner suite à la demande.") == ["locution-verbale"]

    # « prise en charge » n'est pas l'anglicisme « être en charge de ».
    assert _rules("La prise en charge de UTF-8 est complète.") == []

    # Conjonction pendante dans les éléments de liste, pas dans le code.
    fixture = ("- Réglez la cible et\n- Notez le résultat ou\n\n~~~\n- Cette ligne finit par et\n~~~\n")
    dangling = [f for f in lint(fixture)[0] if f["rule"] == "conjonction-pendante"]
    assert [(f["line"], f["col"]) for f in dangling] == [(1, 1), (2, 1)], dangling
    continued = "- Réglez la cible et\n  notez le résultat.\n"
    assert "conjonction-pendante" not in _rules(continued)

    # Une citation qui suit une ligne de texte commence un nouveau bloc.
    quoted = "**Avant :**\n> " + " ".join(["mot"] * 25) + "."
    assert "phrase-longue" not in _rules(quoted), lint(quoted)[0]

    # Le résultat JSON garde le format du linter d'origine.
    findings, words = lint("Texte ; court.")
    assert words == 2 and findings[0]["level"] == BLOQUANT
    print("selftest: OK")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(
        description="Linter déterministe pour les règles structurelles du français technique "
                    "simplifié. Lit l'entrée standard si aucun FICHIER n'est donné.")
    parser.add_argument("files", nargs="*", metavar="FICHIER")
    parser.add_argument("--json", action="store_true", help="sortie en JSON")
    parser.add_argument("--baseline", type=int, default=0, metavar="N",
                        help="réussit si les infractions bloquantes ne dépassent pas N (0 par défaut)")
    parser.add_argument("--disable", action="append", default=[], metavar="REGLES",
                        help="identifiants de règles à désactiver, séparés par des virgules ; "
                             "option répétable. Règles : " + ", ".join(ALL_RULE_IDS))
    parser.add_argument("--selftest", action="store_true", help="lance les tests intégrés")
    args = parser.parse_args(argv)

    if args.selftest:
        selftest()
        return 0

    disabled = {r.strip() for item in args.disable for r in item.split(",") if r.strip()}
    unknown = disabled - set(ALL_RULE_IDS)
    if unknown:
        parser.error("règle inconnue : " + ", ".join(sorted(unknown)))

    findings, words_total = [], 0
    if args.files:
        for path in args.files:
            with open(path, encoding="utf-8") as handle:
                found, words = lint(handle.read(), path)
            findings.extend(found)
            words_total += words
    else:
        try:
            sys.stdin.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
        findings, words_total = lint(sys.stdin.read())

    findings = [f for f in findings if f["rule"] not in disabled]
    hard_count = sum(1 for f in findings if f["level"] == BLOQUANT)
    report(findings, words_total, args.json, hard_count, args.baseline)
    return 1 if hard_count > args.baseline else 0


if __name__ == "__main__":
    sys.exit(main())
