# Spécification : les sources d'ambiguïté propres au français

Ce fichier liste les constructions françaises qu'un agent, un système de traduction ou un lecteur non francophone natif peut mal lire. Pour chacune, il donne :

- **le problème** : pourquoi la phrase a plusieurs lectures
- **la règle** : ce que le skill fait
- **un exemple** avant/après
- **le linter** : si `scripts/ste-lint-fr.py` détecte le problème, et avec quelle règle.

Les règles du skill anglais d'origine (voix active, temps simples, longueur, point-virgule…) restent valables. Elles sont décrites dans `SKILL.md`. Ce fichier ajoute seulement ce qui vient de la langue française.

## Comment cette liste a été construite

1. **Analyse grammaticale.** Nous avons cherché les constructions françaises dont la forme ne suffit pas à fixer le sens : une négation qui n'en est pas une, un pronom à plusieurs antécédents possibles, un mot qui a deux sens courants…
2. **Mesure sur un corpus réel.** Nous avons passé le linter sur 100 215 mots de documentation technique française : la traduction française de la documentation Python ([python-docs-fr](https://github.com/python/python-docs-fr), dossiers `tutorial`, `howto` et `faq`). Pour chaque règle, nous avons relu un échantillon d'alertes (jusqu'à 25 par règle) et classé chaque alerte : la construction est-elle vraiment présente ?
3. **Correction.** Chaque fausse alerte trouvée est devenue un test dans `--selftest`, puis la règle a été corrigée. La section « Mesures » donne les chiffres.

Une alerte juste veut dire « la construction est présente », pas « le texte est mauvais ». Une règle indicative signale un risque, et l'auteur décide.

## Tableau récapitulatif

| # | Problème | Mode | Linter |
|---|---|---|---|
| A1 | « ne… que » (restriction lue comme une négation) | Strict et Souple | `restriction-ne-que` (bloquant) |
| A2 | « ne » explétif (faux « ne ») | Strict et Souple | `ne-expletif` (indicatif) |
| A3 | « Tous les… ne… pas » (portée de la négation) | Strict et Souple | `portee-negation` (bloquant) |
| A4 | « ne… plus de » + nombre | Strict et Souple | `portee-negation` (bloquant) |
| A5 | Négation sans « ne » | Strict et Souple | `negation-incomplete` (bloquant) |
| B1 | Pronoms personnels à plusieurs antécédents (il, elle, le, la, en, y) | Strict | non (demande une analyse grammaticale) |
| B2 | Pronoms démonstratifs (celui-ci, ce dernier) | Strict | `pronom-ambigu` (indicatif) |
| B3 | Relatives mal rattachées (qui, dont, lequel) | Strict | non |
| B4 | Gérondif dont le sujet change | Strict et Souple | non |
| C1 | Articles et quantité (des, les, certains) | Strict | non |
| C2 | « et/ou » | Strict et Souple | `et-ou` (bloquant) |
| C3 | Énumérations ouvertes (etc., …) | Strict | `enumeration-ouverte` (indicatif) |
| C4 | Bornes (jusqu'à, entre… et) | Strict | non |
| D1 | Force de l'obligation (doit, devrait, peut) | Strict et Souple | non |
| D2 | Conditionnel de politesse | Strict | `conditionnel-politesse` (indicatif) |
| D3 | Tournures impersonnelles (il faut, il est nécessaire de) | Strict | `tournure-impersonnelle` (indicatif) |
| D4 | « On » | Strict | `on-impersonnel` (indicatif) |
| E1 | Connecteurs à deux sens (alors que, comme, dans la mesure où) | Strict et Souple | `connecteur-ambigu` (indicatif) |
| F1 | Faux amis (éventuellement, librairie) | Strict et Souple | `faux-ami` (indicatif) |
| F2 | Un même objet nommé en français et en anglais (dépôt / repo) | Strict | `rotation-synonymes` (bloquant) |
| F3 | Sigles non définis | Strict et Souple | non |
| F4 | Libellés d'interface traduits ou reformulés | Strict | non |
| G1 | Nombres (séparateur décimal et de milliers) | Strict et Souple | `format-ambigu` (indicatif) |
| G2 | Dates, heures et fuseaux | Strict et Souple | `format-ambigu` (indicatif, dates seulement) |
| G3 | Valeurs littérales entre « » | Strict | `valeur-litterale` (indicatif) |
| G4 | Point médian | Strict | `point-median` (indicatif) |
| G5 | Point-virgule en fin d'élément de liste | Strict et Souple | `point-virgule` (bloquant, message dédié) |
| H1 | Longueur des phrases françaises | — | `phrase-longue` (inchangée) |

## A. Négation

### A1. « ne… que » est une restriction

**Problème.** « L'outil ne lit que les PDF » veut dire « l'outil lit seulement les PDF ». La phrase contient « ne », le mot de la négation. Un lecteur non natif, une traduction mot à mot ou un modèle pressé peut comprendre « l'outil ne lit pas les PDF ». C'est le contraire du sens.

**Règle.** Remplacez « ne… que » par « seulement » (ou « uniquement »).

| Avant | Après |
|---|---|
| « L'outil ne lit que les fichiers PDF. » | « L'outil lit seulement les fichiers PDF. » |
| « Ce fichier n'est lu qu'en mode interactif. » | « Python lit ce fichier seulement en mode interactif. » |

**Linter.** `restriction-ne-que`, bloquant. Pas d'alerte si la phrase contient aussi une vraie négation (« ne… pas que », « ne… plus que »), ni pour « n'importe… que ».

### A2. Le « ne » explétif n'est pas une négation

**Problème.** Après « avant que », « à moins que », « de peur que » et dans certaines comparaisons, le français ajoute un « ne » qui ne nie rien : « Attendez avant que le job ne termine » veut dire « attendez que le job termine ». Ce « ne » trompe un lecteur qui cherche les négations.

**Règle.** Supprimez le « ne », ou réécrivez sans subordonnée.

| Avant | Après |
|---|---|
| « Ne lancez pas l'export avant que le job ne termine. » | « Attendez la fin du job. Ensuite, lancez l'export. » |
| « Le calcul est plus long qu'on ne le pense. » | « Le calcul prend environ 10 minutes. » (si la durée est connue) |

**Linter.** `ne-expletif`, indicatif. Le « ne » explétif est correct en français soutenu. Le linter signale le risque, il ne déclare pas une faute.

### A3. « Tous les… ne… pas » : aucun, ou une partie ?

**Problème.** « Tous les fichiers ne sont pas copiés » a deux lectures : « aucun fichier n'est copié » ou « certains fichiers ne sont pas copiés ». Le sens habituel est le second, mais la forme permet les deux. Pour un agent qui décide s'il doit relancer la copie, la différence est critique.

**Règle.** Écrivez « aucun » ou « certains… ne… pas ».

| Avant | Après |
|---|---|
| « Tous les fichiers ne sont pas copiés. » | « Certains fichiers ne sont pas copiés. » ou « Aucun fichier n'est copié. » |
| « Tout n'est pas sauvegardé. » | « Une partie des données n'est pas sauvegardée. » |

**Linter.** `portee-negation`, bloquant. Pas d'alerte quand une relative ou une conjonction sépare « tous » de « ne » (« tous les fichiers qui ne sont pas lus »), ni avec un participe (« tous les noms ne commençant pas par _ »).

### A4. « ne… plus de » suivi d'un nombre

**Problème.** « Le cache ne contient plus de 100 entrées » peut vouloir dire « le cache contient au plus 100 entrées » ou « le cache ne contient plus ses 100 entrées ».

**Règle.** Écrivez la borne explicitement.

| Avant | Après |
|---|---|
| « Le cache ne contient plus de 100 entrées. » | « Le cache contient au plus 100 entrées. » |

**Linter.** `portee-negation`, bloquant.

### A5. Négation sans « ne »

**Problème.** « C'est pas grave », « y a pas de cache » : le registre familier supprime le « ne ». Un lecteur non natif et un analyseur grammatical repèrent moins bien la négation.

**Règle.** Écrivez toujours la négation complète : « ce n'est pas », « il n'y a pas ».

**Linter.** `negation-incomplete`, bloquant (formes fréquentes seulement).

## B. Références : à quoi renvoie ce mot ?

### B1. Pronoms personnels

**Problème.** « Le client envoie la requête au serveur. Il la rejette. » Qui rejette : le client ou le serveur ? Le genre aide parfois (« la » renvoie à un nom féminin), mais deux noms du même genre suffisent à créer l'ambiguïté. « En » et « y » sont encore plus flous : « Supprimez-en deux. »

**Règle.** Quand deux noms du même genre et du même nombre peuvent être repris, répétez le nom. Évitez « en » et « y » dans une instruction.

| Avant | Après |
|---|---|
| « Le client envoie la requête au serveur. Il la rejette. » | « Le client envoie la requête au serveur. Le serveur rejette la requête. » |
| « Si des doublons existent, supprimez-en deux. » | « Si des doublons existent, supprimez deux doublons. » |

**Linter.** Non. Trouver l'antécédent d'un pronom demande une analyse grammaticale complète.

### B2. Pronoms démonstratifs

**Problème.** « Celui-ci », « celle-ci », « ce dernier » obligent le lecteur à retrouver le bon nom dans la phrase précédente. « Ce dernier » désigne le dernier nom cité, mais le lecteur doit savoir lequel le texte compte comme « dernier ».

**Règle.** Répétez le nom.

| Avant | Après |
|---|---|
| « Le client appelle le serveur, et ce dernier répond. » | « Le client appelle le serveur. Le serveur répond. » |

**Linter.** `pronom-ambigu`, indicatif. Pas d'alerte pour « ce dernier exemple » (adjectif), ni pour « comme celui-ci : » qui annonce un exemple.

### B3. Relatives mal rattachées

**Problème.** « Le fichier du serveur qui est corrompu » : le fichier ou le serveur est-il corrompu ? Le pronom relatif peut se rattacher à plusieurs noms.

**Règle.** Placez le relatif juste après son nom, ou coupez la phrase. Évitez « dont » et « lequel » dans une instruction.

| Avant | Après |
|---|---|
| « Supprimez le fichier du serveur qui est corrompu. » | « Le fichier est corrompu. Supprimez ce fichier du serveur. » |

**Linter.** Non.

### B4. Gérondif dont le sujet change

**Problème.** En français, le sujet d'un gérondif est celui du verbe principal. « En cliquant sur Valider, le fichier est envoyé » dit, à la lettre, que le fichier clique. Le lecteur doit deviner qui agit.

**Règle.** Le gérondif garde le sujet de la phrase. Sinon, écrivez deux phrases ou une subordonnée.

| Avant | Après |
|---|---|
| « En cliquant sur **Valider**, le fichier est envoyé. » | « Cliquez sur **Valider**. L'application envoie le fichier. » |

**Linter.** Non.

## C. Quantité et portée

### C1. Articles et quantité

**Problème.** « Supprimez des fichiers temporaires » : lesquels, et combien ? « Supprimez les fichiers temporaires » veut dire tous. L'article indéfini laisse l'agent choisir.

**Règle.** Dans une instruction, dites quels éléments sont concernés : « tous les… », « les… qui… », « les 3 plus anciens… ».

| Avant | Après |
|---|---|
| « Supprimez des fichiers temporaires si le disque est plein. » | « Si le disque est plein, supprimez tous les fichiers de `tmp/` de plus de 7 jours. » |

**Linter.** Non.

### C2. « et/ou »

**Problème.** « Envoyez un e-mail et/ou un SMS » : l'agent doit-il envoyer les deux, un seul, ou choisir ?

**Règle.** Écrivez le sens voulu : « un e-mail, un SMS ou les deux », ou « un e-mail et un SMS ».

**Linter.** `et-ou`, bloquant.

### C3. Énumérations ouvertes

**Problème.** « Lisez les journaux, les traces, etc. » Un agent ne peut pas deviner ce que « etc. » contient. Il va inventer la suite ou l'ignorer.

**Règle.** Dans une instruction, donnez la liste complète, ou la règle qui définit l'ensemble (« tous les fichiers `.log` du dossier `logs/` »). Dans une description, « par exemple » suivi d'exemples est plus clair que « etc. ».

**Linter.** `enumeration-ouverte`, indicatif.

### C4. Bornes

**Problème.** « Gardez les journaux jusqu'au 15 » : le 15 est-il inclus ? « Entre 1 et 10 » : 1 et 10 sont-ils inclus ?

**Règle.** Dites si les bornes sont incluses : « du 1er au 15 inclus », « de 1 à 10, bornes incluses », « moins de 10 ».

**Linter.** Non.

## D. Modalité et obligation

### D1. Force de l'obligation

**Problème.** « Devoir » et « pouvoir » ont deux sens. « Le serveur doit répondre en 2 s » est une exigence ou une prévision ? « Vous pouvez supprimer le fichier » est une permission ou une possibilité technique ? Un agent ne sait pas s'il doit agir.

**Règle.** Dans une spécification ou une consigne à un agent, utilisez ces formes avec un seul sens chacune (comme les mots-clés MUST, SHOULD et MAY de la RFC 2119 en anglais) :

| Force | Forme | Exemple |
|---|---|---|
| Obligation | « doit » / impératif | « L'appelant doit fournir `id`. » / « Fournissez `id`. » |
| Interdiction | « ne doit pas » | « L'agent ne doit pas modifier `config.yaml`. » |
| Recommandation | « nous recommandons de » / « devrait » | « Nous recommandons de mettre le résultat en cache. » |
| Permission | « peut » | « L'agent peut relancer la requête une fois. » |
| Prévision ou probabilité | « va probablement », « en général » | « Le serveur répond en général en 2 s. » |

N'utilisez jamais « doit » pour une probabilité (« le cache doit être plein » → « le cache est probablement plein »). Cette réécriture **garde** la précaution : elle rend seulement son sens explicite.

**Linter.** Non : seul l'auteur sait quelle force il voulait.

### D2. Conditionnel de politesse

**Problème.** « Pourriez-vous relancer le job ? », « Il faudrait vider le cache. » Pour un humain, c'est un ordre poli. Pour un agent, c'est peut-être une question, une suggestion ou une hypothèse.

**Règle.** Dans une instruction, écrivez l'impératif. Pour une recommandation, écrivez « nous recommandons de ». Gardez le conditionnel s'il exprime une hypothèse ou une incertitude (« le délai pourrait venir du cache »).

| Avant | Après |
|---|---|
| « Il faudrait vider le cache avant le déploiement. » | « Videz le cache avant le déploiement. » |

**Linter.** `conditionnel-politesse`, indicatif. « Vous devriez voir un message » n'est pas signalé : c'est une prévision.

### D3. Tournures impersonnelles

**Problème.** « Il faut redémarrer le service. » Qui doit le faire : l'agent, l'utilisateur, un autre service ?

**Règle.** Nommez l'acteur et gardez la force : « il faut » → « vous devez » ou impératif. « Il est possible de » → « vous pouvez ». « Il est possible que » est une précaution : ne le changez pas.

| Avant | Après |
|---|---|
| « Il faut redémarrer le service après la mise à jour. » | « Après la mise à jour, redémarrez le service. » |

**Linter.** `tournure-impersonnelle`, indicatif.

### D4. « On »

**Problème.** « On redémarre le service » : qui est « on » ?

**Règle.** Comme D3 : nommez l'acteur.

**Linter.** `on-impersonnel`, indicatif.

## E. Connecteurs à deux sens

**Problème.**
- « Alors que » et « tandis que » peuvent marquer le temps (« pendant que ») ou une opposition (« mais »).
- « Comme » en tête de phrase peut marquer une cause (« parce que ») ou une comparaison (« de la même façon que »).
- « Dans la mesure où » peut marquer une cause ou une condition.
- « Sachant que » ne dit pas le lien logique.

**Règle.** Écrivez le connecteur qui n'a qu'un sens : « pendant que », « mais », « parce que », « si ».

| Avant | Après |
|---|---|
| « Le job tourne alors que le cache se vide. » | « Le job tourne pendant que le cache se vide. » ou « Le job tourne, mais le cache se vide. » |
| « Comme le cache est vide, relancez le job. » | « Le cache est vide. Relancez le job. » |

**Linter.** `connecteur-ambigu`, indicatif.

## F. Vocabulaire

### F1. Faux amis

**Problème.** Certains mots français ressemblent à un mot anglais de sens différent. Un modèle entraîné surtout sur de l'anglais, une traduction automatique ou un lecteur anglophone peut se tromper :
- « éventuellement » = peut-être (pas *eventually*, « finalement »)
- « définitivement » = pour toujours (pas *definitely*, « certainement »)
- « librairie » = magasin de livres (*library* = « bibliothèque »)
- « consistant » = épais (*consistent* = « cohérent »)
- « versatile » = changeant (*versatile* = « polyvalent »)
- « digital » = des doigts (*digital* = « numérique »)
- « réaliser que » (*to realize*) = « se rendre compte que » ; « initier » (*to initiate*) = « lancer ».

**Règle.** Dans un texte traduit ou lu par un non-francophone, utilisez le mot sans double lecture.

**Linter.** `faux-ami`, indicatif.

### F2. Un objet, un nom, dans une seule langue

**Problème.** La documentation technique française mélange souvent les deux langues : « dépôt » et « repo », « courriel » et « e-mail », « répertoire » et « dossier ». Le lecteur peut croire à deux objets différents.

**Règle.** Choisissez un nom par objet, dans une langue, et gardez-le. Les identifiants de code restent tels quels.

**Linter.** `rotation-synonymes`, bloquant. Groupes de noms : dépôt/repo, bibliothèque/librairie/lib, courriel/e-mail, répertoire/dossier, utilisateur/usager.

### F3. Sigles

**Problème.** « BDD », « MEP », « PJ » : un agent ou un nouveau lecteur ne connaît pas forcément les sigles internes.

**Règle.** Écrivez le terme complet à la première occurrence, avec le sigle entre parenthèses : « base de données (BDD) ». Ensuite, utilisez toujours la même forme.

**Linter.** Non.

### F4. Libellés d'interface

**Problème.** Un agent qui pilote un navigateur cherche le texte exact du bouton. Si la doc écrit « Cliquez sur Enregistrer » alors que le bouton affiche « Save », l'agent ne trouve pas le bouton.

**Règle.** Copiez le libellé exactement comme l'interface l'affiche, en gras, sans le traduire : « Cliquez sur **Save** ».

**Linter.** Non.

## G. Formats et typographie lus par une machine

### G1. Nombres

**Problème.** En français, « 1,500 » vaut 1,5. En anglais, il vaut 1500. « 1.500 » vaut 1500 en allemand et 1,5 en anglais. Un programme ou un modèle ne sait pas quelle convention l'auteur a suivie.

**Règle.** Dans la prose française : virgule décimale et espace insécable pour les milliers (« 1 500 », « 1,5 »). Dans une valeur qu'un programme va lire : le format du programme, entre accents graves (`1500`, `1.5`).

**Linter.** `format-ambigu`, indicatif (« 1.500 », « 1,500 »). Les versions (« 3.11 »), les adresses IP et les décimales commençant par 0 (« 0,125 ») ne sont pas signalées.

### G2. Dates, heures et fuseaux

**Problème.** « 03/04/2026 » est le 3 avril en France et le 4 mars aux États-Unis. « 15 h » ne dit pas le fuseau.

**Règle.** Écrivez les dates au format ISO 8601 (`2026-04-03`) ou en toutes lettres (« 3 avril 2026 »). Donnez le fuseau quand l'heure compte (« 15 h, heure de Paris » ou `15:00 UTC`).

**Linter.** `format-ambigu`, indicatif (dates jj/mm/aaaa seulement).

### G3. Valeurs littérales

**Problème.** La typographie française met des espaces insécables à l'intérieur des guillemets « ». Si un agent copie « make_install » pour l'exécuter, il peut copier aussi ces espaces, et la commande échoue. Les guillemets français ne disent pas non plus où la valeur commence et finit.

**Règle.** Mettez les identifiants, chemins, commandes et valeurs exactes entre accents graves : `make_install`, `config/app.yaml`. Gardez les guillemets français pour citer des mots ou des phrases.

**Linter.** `valeur-litterale`, indicatif : signale « … » autour d'un mot qui ressemble à du code (tiret bas, barre oblique, point entre deux lettres, `=`…).

### G4. Point médian

**Problème.** « utilisateur·rice·s » coupe le mot. La recherche de texte, les tokeniseurs et les lecteurs d'écran le traitent mal. Un agent qui cherche « utilisatrices » ne le trouve pas.

**Règle.** Dans un texte lu par une machine, écrivez les formes complètes (« les utilisateurs et les utilisatrices ») ou un terme épicène (« les personnes qui utilisent l'outil »). Cette règle porte seulement sur la lecture par les machines. Elle ne prend pas parti dans le débat sur l'écriture inclusive.

**Linter.** `point-median`, indicatif.

### G5. Ponctuation des listes

**Problème.** La typographie française traditionnelle termine les éléments de liste par un point-virgule et le dernier par un point. Cela entre en conflit avec la règle 8.1 (pas de point-virgule).

**Règle.** Pas de signe après un élément qui n'est pas une phrase. Un point après un élément qui est une phrase complète.

**Linter.** `point-virgule`, avec un message dédié en fin d'élément de liste.

## H. Longueur des phrases

**Question.** Une phrase française compte-t-elle plus de mots que la même phrase anglaise ? Si oui, faut-il augmenter les limites de 20 et 25 mots ?

**Mesure.** Sur les 8 textes du dossier `examples/` qui existent en anglais (projet d'origine) et en français (ce dépôt) :

- le texte français compte en moyenne **10 % de mots en plus** (de 0,88 à 1,32 fois le texte anglais)
- la plus longue phrase des textes **réécrits** compte 15 mots en anglais et 19 en français : elle reste sous la limite.

Les élisions (« l'outil », « d'erreur ») comptent pour un seul mot. Elles compensent une partie des articles et des prépositions en plus.

**Décision.** Les limites restent à 20 mots (instructions) et 25 mots (descriptions). Une phrase française trop longue se coupe : on n'augmente pas la limite.

**Limite de la mesure.** L'échantillon est petit (8 textes), et les textes français sont des traductions faites pour ce dépôt. Une mesure sur un corpus parallèle plus grand pourrait changer ce chiffre.

## Mesures sur le corpus

Corpus : 100 215 mots, traduction française de la documentation Python (`tutorial`, `howto`, `faq`), version de décembre 2026.

| Règle | Alertes | Pour 1 000 mots | Échantillon relu | Construction présente |
|---|---|---|---|---|
| `restriction-ne-que` | 154 | 1,5 | 25 | 25 |
| `tournure-impersonnelle` | 68 | 0,7 | 20 | 20 |
| `pronom-ambigu` | 58 | 0,6 | 20 | 20 (après correction) |
| `connecteur-ambigu` | 57 | 0,6 | 20 | 20 |
| `enumeration-ouverte` | 41 | 0,4 | 20 | 20 |
| `ne-expletif` | 16 | 0,2 | 16 | 16 (après correction) |
| `faux-ami` | 12 | 0,1 | 12 | 12 |
| `valeur-litterale` | 7 | 0,1 | 7 | 7 |
| `conditionnel-politesse` | 5 | 0,05 | 5 | 5, dont 3 hypothèses (message adapté) |
| `portee-negation` | 4 | 0,04 | 4 | 4 (après correction) |
| `et-ou` | 2 | 0,02 | 2 | 2 |
| `format-ambigu`, `point-median`, `negation-incomplete` | 0 | 0 | — | testées seulement par `--selftest` |

Fausses alertes trouvées, puis corrigées et ajoutées aux tests :

| Règle | Fausse alerte | Correction |
|---|---|---|
| `ne-expletif` | « plus rapide que **n'importe** quelle opération » | « n'importe » exclu |
| `ne-expletif` | « à moins que… ne » compté deux fois (aussi comme comparaison) | « à moins » exclu des comparaisons |
| `portee-negation` | « Tous les noms **ne commençant pas** par _ » | participe en -ant exclu |
| `portee-negation` | « toutes les exceptions natives **mais** n'est pas… » | conjonction entre « tous » et « ne » exclue |
| `pronom-ambigu` | « un modèle similaire à **celui-ci :** » (annonce un exemple) | pronom suivi de « : » exclu |
| `locution-verbale` (règle existante) | « **la mise en œuvre** du langage » (nom, pas verbe) | « mise » exclu |
| `temps-compose` (règle existante) | « la valeur **sera passée** à ces méthodes » (passif futur) | « passé » retiré des verbes conjugués avec « être » |
| `rotation-synonymes` (règle existante) | « Commençons par… » face à « démarrer » ; « montrer comment » face à « afficher » | groupes « commencer » et « afficher/montrer » retirés |

## Limites et suites possibles

- **Les règles B1, B3, B4, C1, C4, D1, F3 et F4 ne sont pas dans le linter.** Elles demandent de comprendre la phrase. Le skill les applique pendant la réécriture.
- **Une analyse grammaticale pourrait en couvrir une partie.** Un analyseur comme spaCy (modèle français) trouverait les pronoms à deux antécédents possibles ou les gérondifs dont le sujet change. Cela ajouterait une dépendance : le linter actuel utilise seulement la bibliothèque standard Python, comme celui d'origine.
- **Le corpus est un seul type de texte** : une documentation de référence traduite de l'anglais. Des consignes d'agents, des messages d'erreur ou des tickets internes donneraient d'autres fréquences. Pour mesurer sur vos propres textes : `python scripts/ste-lint-fr.py --json vos_fichiers.md`.
