# ASD-STE100 en français — Français technique simplifié pour les sorties d'agents

> **Origine du projet.** Ce dépôt est l'adaptation française du skill [**danyuchn/asd-ste100-skill**](https://github.com/danyuchn/asd-ste100-skill), créé par Dustin Yuchen Teng (danyuchn) et publié sous licence MIT. Il fait la même chose, avec la même méthode, les mêmes modes et le même format de sortie, mais pour des textes en **français**. Les règles qui dépendent de la grammaire anglaise sont transposées au français. Le linter est réécrit pour le français. Tout le mérite de la conception revient au projet d'origine.
>
> Version d'origine suivie : **0.4.1**.

Un skill pour Claude Code qui réécrit un français dense et ambigu en suivant les principes d'[ASD-STE100 Simplified Technical English](https://www.asd-ste100.org/) (STE). STE est la langue contrôlée que l'industrie aéronautique et de défense a créée pour que personne ne puisse mal lire une consigne de maintenance d'avion.

Ce skill applique la même discipline à un autre lecteur : un **agent IA** qui lit la sortie d'un autre agent, une description d'outil, un message d'erreur ou une consigne entre agents, sans humain pour lever une ambiguïté.

**Attention :** ASD-STE100 définit l'anglais seulement. Les règles françaises de ce skill sont une adaptation, pas une norme officielle.

## Pourquoi STE, et pourquoi pour des agents

STE existe parce qu'une consigne mal lue sur un avion peut tuer des gens. Ses lecteurs étaient souvent non anglophones, sans auteur à appeler pour une précision. La solution de la norme : un sens par mot, la voix active, des temps simples, une instruction par phrase, des phrases courtes, aucun mot supprimé.

Un agent qui lit la sortie d'un autre agent est dans une situation très proche : il ne peut pas demander « tu voulais dire X ou Y ? ». Les règles qui empêchent un mécanicien de mal lire une valeur de couple empêchent aussi un agent de mal lire une description d'outil ou un message.

## Avant / après

| Avant | Après |
|---|---|
| « Cet outil va tenter de synchroniser l'état entre les différents backends qui ont été configurés, et si un conflit est détecté il pourra le résoudre automatiquement en fonction de la stratégie qui a été définie, ou à défaut il remontera le conflit pour une revue manuelle. » | « L'outil essaie de synchroniser l'état entre les backends configurés. S'il trouve un conflit, il lit la stratégie configurée. Si la stratégie permet une résolution automatique, l'outil peut résoudre le conflit sans utilisateur. Si l'outil ne résout pas le conflit, il signale le conflit pour une revue manuelle. » |
| « Une erreur pourrait s'être produite lors du traitement de votre requête en raison d'une possible incohérence au niveau du format de données attendu, laquelle pourrait être causée par une version obsolète du client. » | « Votre requête a peut-être échoué. La cause peut être un format de données différent du format attendu par le serveur. Une version obsolète du client peut causer cette différence. Vérifiez la version de votre client. » |

D'autres exemples, avec des illustrations des règles STE, sont dans [`examples/avant-apres.md`](examples/avant-apres.md).

## Ce que fait ce skill

1. Il choisit un mode. **Strict** couvre les procédures, les messages d'erreur et les descriptions d'outils. **Souple** couvre les README, les descriptions de PR et la prose explicative. Le mode Souple garde la discipline des phrases, mais pas le verrouillage du vocabulaire.
2. Il lit le texte pour en comprendre le sens.
3. Il repère chaque infraction, phrase par phrase : mot ambigu, temps composé inutile, voix passive sans acteur clair, plusieurs instructions dans une phrase, groupe nominal trop long, mots supprimés, phrase trop longue, locution verbale floue, anglicisme, tournure nominale, point-virgule, précautions empilées, remplissage et adjectifs marketing.
4. Il réécrit chaque phrase repérée **sans perdre aucun fait, aucune condition ni aucune limite de portée**. Si une forme plus courte fait perdre une précision nécessaire, il garde la forme longue et signale le compromis.
5. Il rend le texte réécrit seul : pas de préambule, pas d'annonce de mode, pas de résumé des changements. Il ajoute seulement une ligne `Conservé tel quel :` quand il a volontairement gardé une forme longue.

Demandez le raisonnement (« montre le diff », « quelles règles sont enfreintes ») pour obtenir un tableau avant/après qui nomme chaque règle.

**Il garde toujours les précautions.** « La requête a peut-être échoué » ne devient jamais « La requête a échoué ». Le conditionnel de précaution (« aurait échoué ») reste intact. La confiance de l'auteur fait partie du contenu.

## Ce qui change par rapport au skill anglais

| Skill anglais | Ce dépôt |
|---|---|
| Pas de *present perfect* | Passé composé permis (c'est le passé courant du français). Plus-que-parfait, futur antérieur et passé simple évités. |
| Pas de *phrasal verbs* (« spin up », « reach out ») | Pas de locutions verbales floues (« mettre en place », « revenir vers ») ni d'anglicismes de sens (« impacter », « adresser un problème »). |
| *Noun clusters* de 3 mots au plus | Groupes nominaux de 3 noms au plus, comptés à travers « de », « du », « des ». |
| Voix passive | Voix passive, plus « on » et la forme pronominale passive. |
| — | Règles ajoutées : condition avant l'action, un seul registre pour les instructions, remplissage (« afin de », « au niveau de »). |
| — | Règles propres au français : négations trompeuses (« ne… que », « ne » explétif, « tous… ne… pas »), références floues (« il », « celui-ci »), gérondif, quantités et bornes, force de l'obligation (« il faut », « il faudrait »), connecteurs à deux sens (« alors que »), faux amis, formats (dates, nombres, valeurs littérales). |
| Ligne `Conservé tel quel :` | Plus une ligne `À confirmer :` pour les passages que seul l'auteur peut trancher. |
| `scripts/ste-lint.py` (anglais) | `scripts/ste-lint-fr.py` (français, réécrit). |

Le détail est dans [`SKILL.md`](SKILL.md), section « Adaptations au français ». La spécification complète des règles propres au français, avec la raison de chaque règle, des exemples et les mesures du linter sur 100 000 mots de documentation technique, est dans [`references/specificites-francais.md`](references/specificites-francais.md).

## Le linter

`scripts/ste-lint-fr.py` est un linter déterministe, sans dépendance (bibliothèque standard Python seulement). Il vérifie les motifs structurels :

| Règle | Niveau | Exemple repéré |
|---|---|---|
| `point-virgule` | bloquant | « Lancez le job ; attendez. » |
| `phrase-longue` | bloquant | une phrase de plus de 25 mots |
| `locution-verbale` | bloquant | « mettre en place », « faire appel à », « revenir vers » |
| `anglicisme` | bloquant | « impacter », « adresser un problème », « être en charge de » |
| `remplissage` | bloquant | « afin de », « dans le cas où », « au niveau de » |
| `nominalisation` | bloquant | « procéder à la vérification », « effectuer une analyse » |
| `adjectif-marketing` | bloquant | « robuste », « innovant », « de manière fluide » |
| `rotation-synonymes` | bloquant | « Vérifiez » puis « Contrôlez » dans le même fichier |
| `conjonction-pendante` | bloquant | un élément de liste qui finit par « et » ou « ou » |
| `voix-passive` | indicatif | « Le fichier est supprimé. » |
| `on-impersonnel` | indicatif | « On redémarre le service. » |
| `temps-compose` | indicatif | « Le job avait terminé. », « Le job aura terminé. » |
| `restriction-ne-que` | bloquant | « L'outil ne lit que les PDF. » (restriction, pas négation) |
| `portee-negation` | bloquant | « Tous les fichiers ne sont pas copiés. », « ne contient plus de 100 entrées » |
| `negation-incomplete` | bloquant | « C'est pas grave. » |
| `et-ou` | bloquant | « un e-mail et/ou un SMS » |
| `ne-expletif` | indicatif | « avant que le job ne termine » |
| `pronom-ambigu` | indicatif | « celui-ci », « ce dernier » |
| `tournure-impersonnelle` | indicatif | « Il faut redémarrer. » |
| `conditionnel-politesse` | indicatif | « Il faudrait vider le cache. », « Pourriez-vous… » |
| `connecteur-ambigu` | indicatif | « alors que », « Comme » en tête de phrase |
| `enumeration-ouverte` | indicatif | « etc. » |
| `faux-ami` | indicatif | « éventuellement », « librairie » |
| `format-ambigu` | indicatif | « 1.500 », « 03/04/2026 » |
| `valeur-litterale` | indicatif | « config/app.yaml » entre guillemets français au lieu d'accents graves |
| `point-median` | indicatif | « utilisateur·rice·s » |

Utilisation :

```bash
python scripts/ste-lint-fr.py docs/*.md              # un ou plusieurs fichiers
echo "Mettez en place le cache ; ensuite relancez." | python scripts/ste-lint-fr.py
python scripts/ste-lint-fr.py --json README.md       # sortie structurée
python scripts/ste-lint-fr.py --baseline 10 doc.md   # tolère 10 infractions bloquantes
python scripts/ste-lint-fr.py --disable rotation-synonymes,on-impersonnel doc.md
python scripts/ste-lint-fr.py --selftest             # tests intégrés
```

Le script renvoie le code 1 quand les infractions bloquantes dépassent `--baseline` (0 par défaut). Les infractions indicatives ne font jamais échouer le contrôle. Le format JSON reprend celui du linter d'origine (`violations`, `count`, `hard_count`, `baseline`, `words`, `per_100_words`). Les niveaux s'appellent `bloquant` et `indicatif`.

Ce que le linter **ne fait pas** :

- Il ne signale jamais les précautions ni la modalité (« peut », « pourrait », « peut-être », conditionnel).
- Il ne compare pas un original et une réécriture, et il ne prouve pas que le sens est gardé.
- Il ne compte pas la longueur des groupes nominaux et ne vérifie pas l'ordre condition/action, les pronoms personnels, les relatives, le gérondif ni la force de l'obligation : ces règles demandent une analyse grammaticale.
- Il ne connaît que les locutions et les anglicismes de sa liste.
- La détection de la voix passive est une heuristique : un participe employé comme adjectif (« le service est désactivé ») peut la déclencher. C'est pourquoi elle est seulement indicative.

Il ignore les blocs de code, le code en ligne, les liens, les commentaires HTML et l'en-tête YAML. Chaque cellule de tableau compte comme un bloc séparé. Un mot est un élément séparé par des espaces qui contient au moins une lettre ou un chiffre : la ponctuation isolée de la typographie française (« : », « ; », « « ») ne compte pas.

Le fichier [`examples/cas-limites-linter.md`](examples/cas-limites-linter.md) contient volontairement deux éléments de liste incomplets. Lancez `python scripts/ste-lint-fr.py examples/cas-limites-linter.md` pour vérifier que le linter rend exactement ces deux alertes.

La prose de ce dépôt ne passe pas le linter sans alerte : les tableaux de règles citent les motifs qu'ils interdisent. Lisez ces alertes comme des exemples, pas comme des défauts.

## Installation

### Installation rapide (npx skills)

Depuis la racine de votre projet :

```bash
npx skills add Canfrixe/asd-ste100-fr
```

Le skill est installé dans `.claude/skills/` du projet. Vous pouvez le committer pour toute l'équipe. Mise à jour : `npx skills update`. L'outil envoie une télémétrie d'installation anonyme. Définissez `DISABLE_TELEMETRY=1` pour la désactiver.

### Clonage (tous vos projets)

```bash
git clone https://github.com/Canfrixe/asd-ste100-fr ~/.claude/skills/asd-ste100-fr
```

Le skill devient disponible dans tous vos projets Claude Code. Mise à jour : `git pull`.

### Plugin Claude Code

```
/plugin marketplace add Canfrixe/asd-ste100-fr
/plugin install asd-ste100-fr@asd-ste100-fr
```

### Avec le skill anglais

Les deux skills peuvent être installés ensemble : le skill anglais pour les textes en anglais, celui-ci pour les textes en français. Pour être explicite, ajoutez dans le `CLAUDE.md` de votre projet :

```markdown
## Rédaction
- Texte en anglais destiné à un agent : skill asd-ste100.
- Texte en français destiné à un agent ou documentation française : skill asd-ste100-fr.
```

## Utilisation

Demandez une simplification ou une clarification d'un texte français :

```
Désambiguïse cette description d'outil
Réécris ce message d'erreur pour qu'un agent ne puisse pas le mal lire
Applique ASD-STE100 en français à cette consigne
```

Ou collez un texte et demandez « simplifie ce texte » ou « applique le français technique simplifié ».

Vous recevez le texte réécrit, et rien d'autre. Pour voir les règles appliquées, ajoutez « montre le diff » ou « explique les changements ».

## Périmètre

Conçu pour : les messages entre agents, les descriptions d'outils et de fonctions, les messages d'erreur, les prompts système, les consignes entre agents. Tout texte français qu'une machine ou un lecteur non natif doit lire sans humain à qui poser une question.

Pas conçu pour : l'écriture créative, le marketing, ou tout texte dont le ton et la nuance sont le but. Le style STE est volontairement plat et littéral.

Une limite à dire tout de suite : ce skill corrige la forme d'un texte, pas son fond. Un paragraphe qui n'a rien à dire devient court, propre, et toujours vide.

## Suivre le projet d'origine

Ce dépôt suit la version **0.4.1** de [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill). Quand le projet d'origine change sa méthode, ses modes ou son format de sortie, reportez ces changements ici. Les adaptations au français restent propres à ce dépôt.

Le projet d'origine liste aussi des adaptations en hébreu, indonésien, russe et vietnamien.

## Sources

- [Projet d'origine : danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill)
- [Site officiel ASD-STE100](https://www.asd-ste100.org/)
- [ASD-STE100 — About STE](https://www.asd-ste100.org/about_STE.html)
- [ASD Europe — Simplified Technical English](https://www.asd-europe.org/standards-specifications/simplified-technical-english/)
- [Simplified Technical English — Wikipédia](https://en.wikipedia.org/wiki/Simplified_Technical_English)
- [TechScribe — ASD-STE100 Simplified Technical English](https://www.techscribe.co.uk/techw/asd-simplified-technical-english.htm)

## Licence

MIT — voir [LICENSE](LICENSE). La licence garde la mention de copyright du projet d'origine (Dustin Yuchen Teng), comme la licence MIT l'exige, et ajoute celle de l'adaptation française.
