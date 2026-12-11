---
name: asd-ste100-fr
description: "Utiliser quand un texte français doit être lu sans humain pour lever une ambiguïté (descriptions d'outils, messages d'erreur, consignes entre agents, prompts système, rapports d'état) et qu'une mauvaise lecture a un coût, ou quand un texte est dense, plein de précautions ou facile à mal lire. Déclencheurs : désambiguïser, réécriture STE100 en français, français technique simplifié, langage contrôlé, réécriture en français clair, réécrire pour qu'un agent ne puisse pas mal lire. Pas pour les textes créatifs ou marketing."
metadata:
  version: 0.4.1-fr.2
  upstream: https://github.com/danyuchn/asd-ste100-skill
---

# Français technique simplifié (adaptation d'ASD-STE100)

Ce skill est l'adaptation française du skill [asd-ste100](https://github.com/danyuchn/asd-ste100-skill) de danyuchn. Il suit la même méthode, les mêmes modes et le même format de sortie. Seules les règles qui dépendent de la grammaire anglaise changent. La section « Adaptations au français » liste ces changements.

ASD-STE100 est une norme de langue contrôlée créée par l'industrie aéronautique et de défense (ASD, l'association européenne des industries de l'aérospatiale et de la défense). Elle empêche les techniciens de maintenance de mal lire des consignes en anglais. La norme supprime les deux grandes sources d'erreur de lecture : les mots qui ont plusieurs sens et les phrases qui ont plusieurs structures possibles.

Ce skill applique la même discipline à un autre lecteur : un **agent IA ou un système en aval** qui lit une chaîne de texte (un message d'erreur, une description d'outil, une consigne entre agents, un rapport d'état) sans humain pour lever une ambiguïté. Dans « Le service démarre la file », un humain devine qui agit. Un modèle de langage peut se tromper comme un technicien.

**Important :** ASD-STE100 définit l'anglais seulement. Les règles françaises de ce skill sont une adaptation, pas une norme officielle. Ne présentez jamais un résultat comme « conforme à ASD-STE100 ».

## Quand utiliser ce skill

- La sortie d'un agent (explication, consigne, message de journal, description d'outil) est dense, jargonneuse ou ambiguë.
- Un autre agent, une chaîne de traduction ou un lecteur non francophone natif va lire le texte, et une mauvaise lecture a un coût.
- Vous écrivez un prompt, un message système ou une description d'outil et vous voulez supprimer l'ambiguïté avant qu'un modèle le lise.
- Vous voulez une comparaison **avant/après** qui montre chaque règle enfreinte et sa correction. Demandez-la : par défaut, la sortie est seulement le texte réécrit (voir Format de sortie).

Ce skill n'est pas pour les textes créatifs ou marketing. Le style STE est volontairement plat et littéral. Ne l'appliquez pas à un texte dont le ton, la nuance ou la persuasion sont le but.

## Deux modes

Choisissez un mode avant de réécrire. Si l'utilisateur ne le précise pas, déduisez-le du type de texte. Gardez ce choix pour vous, sauf si l'utilisateur demande le tableau des règles (voir Format de sortie).

**Strict** : procédures, messages d'erreur, descriptions d'outils et de fonctions, consignes entre agents, textes de sécurité. Partout où une mauvaise lecture a un coût. Appliquez toutes les règles ci-dessous, y compris les limites de longueur et la règle « un mot, un sens ».

**Souple** : README, descriptions de PR, journaux des modifications, prose explicative. Appliquez toutes les règles structurelles. Traitez les règles lexicales comme des conseils (voir Règles de réécriture). En pratique : gardez les limites de longueur, la voix active, les temps simples, l'absence de locutions verbales floues, de point-virgule, de tournures nominales et d'adjectifs marketing. Abandonnez le verrouillage « un mot, un sens » : la prose a besoin d'un peu de variété, et une réécriture stricte d'un texte explicatif ressemble à une greffe de personnalité, pas à une clarification.

Les deux modes et la séparation structurel/lexical sont la même distinction vue de deux côtés. La séparation dit quelles règles ce skill peut vérifier sans le dictionnaire d'ASD. Les modes disent lesquelles appliquer pour un type de texte.

## Source et périmètre

Ce skill reprend les **catégories de règles** d'ASD-STE100 Issue 9 (janvier 2025) : 53 règles de rédaction en 9 sections (choix des mots, grammaire, structure des phrases, style), appuyées sur un dictionnaire d'environ 900 mots approuvés (un sens et une catégorie grammaticale chacun) et d'environ 1 200 mots à éviter avec leurs remplacements. Le fichier `references/regles-redaction.md` résume ces règles, avec les sources.

Ce skill **ne reproduit pas** le dictionnaire d'ASD. La norme est gratuite, mais sa redistribution est interdite sans l'accord écrit d'ASD, sauf pour huit catégories d'organismes listées dans la norme. Ce projet n'en fait pas partie. De plus, ce dictionnaire contient des mots anglais : il ne s'applique pas au français.

Ce skill applique donc le *principe* (choisir le mot le plus simple et le plus courant, et l'utiliser toujours de la même façon) au lieu d'une liste de mots fixe. Pour une documentation aéronautique réellement certifiée, utilisez la vraie norme, en anglais. Vous pouvez la demander sur la [page de téléchargement officielle](https://www.asd-ste100.org/STE_downloads.html). C'est un formulaire : ASD vous envoie un lien par e-mail.

## Règles de réécriture

Les règles STE sont de deux types, et ce skill n'en applique complètement qu'un. Les **règles structurelles** décrivent la forme des phrases : vous pouvez les appliquer à partir de leur seule description. Les **règles lexicales** dépendent du dictionnaire officiel, que ce skill ne reproduit pas. Sans ce dictionnaire, elles deviennent une simple préférence pour les mots simples.

Appliquez les règles structurelles avec assurance. Appliquez les règles lexicales comme une direction à suivre, et dites-le au lieu de laisser croire à une conformité que vous ne pouvez pas vérifier.

### Règles structurelles : à appliquer

| Règle | À faire | À éviter |
|---|---|---|
| Voix active | « L'agent supprime le fichier. » | « Le fichier est supprimé (par l'agent). », « On supprime le fichier. », « Le fichier se supprime. » Sauf si l'acteur est vraiment inconnu ou sans importance. |
| Pas de locution verbale floue (adaptation de la règle 9.3) | « Installez le module. » / « Contactez l'équipe. » | « Mettez en place le module. » / « Revenez vers l'équipe. » Le sens d'une locution ne se déduit pas toujours de ses mots. |
| Pas d'anglicisme de sens | « Ce changement modifie l'API. » / « Traitez le problème. » | « Ce changement impacte l'API. » / « Adressez le problème. » Un calque de l'anglais a souvent deux sens en français. |
| Une instruction par phrase | « Ouvrez le fichier. Lisez la ligne 3. » | « Ouvrez le fichier et lisez la ligne 3, puis vérifiez si elle correspond. » |
| Longueur des phrases | 20 mots au plus pour une instruction ou une procédure. 25 mots au plus pour une description. | Les longues phrases avec des propositions subordonnées en chaîne. |
| Pas de point-virgule (règle 8.1) | Écrivez des phrases séparées. | Tout point-virgule. La règle 8.1 autorise tous les autres signes de ponctuation. Le tiret long n'est pas interdit, mais il signale souvent une phrase à couper. |
| Groupes nominaux courts | 3 noms au plus dans un groupe nominal : « le seuil de priorité des tâches » | 4 noms ou plus enchaînés par « de » : « le gestionnaire de seuil de priorité de la file des tâches » |
| Pas de style télégraphique | Gardez le sujet, le verbe, les articles et la négation complète (« ne… pas »), même si la phrase s'allonge. | « Fichiers non sauvegardés perdus. » (quels fichiers ?) |
| Condition avant l'action | « Si le réseau est lent, augmentez le délai. » | « Augmentez le délai si le réseau est lent. » Le lecteur risque d'agir avant de lire la condition. |
| Garder la modalité | « La requête a **peut-être** échoué. » reste « peut-être ». « Le délai **pourrait** venir du cache. » reste au conditionnel. | Transformer une précaution en fait (« La requête a échoué. ») ou inventer une certitude absente du texte source. |
| Limites de paragraphe | Un sujet par paragraphe, 6 phrases au plus. | Les paragraphes qui mélangent plusieurs sujets. |
| Listes pour les suites | Une liste numérotée ou à puces pour 3 étapes ou conditions ou plus. Pas de signe après un fragment, un point après une phrase. | Une suite d'étapes cachée dans une seule phrase. Un point-virgule à la fin de chaque élément. |

### Règles structurelles propres au français

Ces règles viennent de constructions françaises qu'un agent, un traducteur ou un lecteur non natif peut mal lire. Le fichier `references/specificites-francais.md` les détaille, avec la raison de chacune, des exemples et les mesures du linter.

| Règle | À faire | À éviter |
|---|---|---|
| Négations sans piège | « L'outil lit **seulement** les PDF. » / « **Certains** fichiers ne sont pas copiés. » | « ne… que » (une restriction qui ressemble à une négation), le « ne » explétif (« avant que le job **ne** termine »), « Tous les fichiers ne sont pas copiés » (aucun, ou une partie ?), « ne… plus de 100 » |
| Négation complète | « Ce n'est pas grave. » | « C'est pas grave. » |
| Références explicites | Répétez le nom quand deux noms du même genre peuvent être repris : « Le client appelle le serveur. Le serveur répond. » | « Il », « elle », « celui-ci », « ce dernier » à plusieurs antécédents possibles. « En » et « y » dans une instruction. Une relative loin de son nom (« le fichier du serveur qui est corrompu »). |
| Gérondif au bon sujet | « Cliquez sur **Valider**. L'application envoie le fichier. » | « En cliquant sur Valider, le fichier est envoyé. » (le fichier ne clique pas) |
| Quantités et bornes explicites | « Supprimez **tous** les fichiers de `tmp/` de plus de 7 jours. » / « du 1er au 15 **inclus** » | « Supprimez des fichiers. » / « jusqu'au 15 » / « et/ou » / « etc. » dans une instruction |
| Force de l'obligation explicite | Obligation : « doit » ou impératif. Recommandation : « nous recommandons de ». Permission : « peut ». Probabilité : « probablement ». | « Il faudrait vider le cache. » (ordre ou hypothèse ?) / « Il faut redémarrer. » (qui ?) / « Le cache doit être plein. » (obligation ou probabilité ?) |
| Connecteurs à un seul sens | « pendant que », « mais », « parce que », « si » | « alors que », « tandis que » (temps ou opposition ?), « Comme » en tête de phrase (cause ou comparaison ?), « dans la mesure où », « sachant que » |
| Formats lisibles par une machine | Dates ISO 8601 (`2026-12-11`) ou en lettres, fuseau horaire précisé, « 1 500 » et « 1,5 » dans la prose, valeurs exactes entre accents graves (`config/app.yaml`), libellés d'interface copiés tels quels (**Save**). | « 03/04/2026 », « 1.500 », une commande entre guillemets français (« make_install »), un libellé traduit que l'interface n'affiche pas, le point médian (« utilisateur·rice·s ») dans un texte lu par une machine |

### Règles lexicales : direction à suivre seulement

| Règle | À faire | À éviter | Pourquoi elle est plus faible ici |
|---|---|---|---|
| Un mot, un sens | Choisissez un verbe pour une action et réutilisez-le toujours (par exemple toujours « vérifier », sans mélanger « vérifier », « contrôler » et « valider » pour la même action). | Alterner les synonymes pour la même idée dans un document. | La cohérence dans un document est vérifiable. Le mot *approuvé* ne l'est pas sans dictionnaire, et il n'existe pas de dictionnaire STE français. |
| Une catégorie grammaticale par mot | « Appliquez un correctif. » (correctif = nom) | « Patchez. » | Un mot qui sert à la fois de nom et de verbe crée deux lectures. Préférez la forme la plus courante. Ne prétendez pas à une conformité. |
| Un verbe, pas un nom (règle 3.7) | « Analysez le journal. » | « Procédez à l'analyse du journal. » / « Effectuez une analyse du journal. » La forme nominale allonge la phrase et cache qui agit. | La règle 3.7 demande d'utiliser un verbe **approuvé** pour une action. Préférer le verbe est toujours sûr. Savoir quel verbe est approuvé demande le dictionnaire. |
| Termes du domaine | Gardez les noms et verbes techniques nécessaires (`webhook`, « déployer », « idempotent »), mais définissez-les une fois s'ils ne sont pas courants. STE autorise un glossaire de projet en plus de son dictionnaire. | Utiliser un jargon sans jamais le définir. | La permission du glossaire est une vraie règle STE, mais le dictionnaire de base qu'il complète est absent. |
| Pas de faux amis | « peut-être », « bibliothèque », « cohérent », « numérique », « se rendre compte que » | « éventuellement », « librairie », « consistant », « digital », « réaliser que » : un lecteur ou un modèle qui pense en anglais lit *eventually*, *library*, *consistent*… | La liste du linter est courte. La bonne traduction dépend du sens voulu. |
| Un seul registre | Choisissez une forme pour les instructions et gardez-la : l'impératif avec « vous » (« Vérifiez ») ou l'infinitif (« Vérifier »). | Mélanger « Vérifiez », « Vérifier » et « Tu vérifies » dans le même document. | Règle propre au français : l'anglais n'a qu'une forme d'impératif. |

### Temps simples : adaptés au français

STE autorise l'infinitif, l'impératif, le présent, le passé simple anglais, le futur simple et le participe passé employé comme adjectif. Il exclut le *present perfect* et les autres formes composées.

En français, le temps du passé courant est le **passé composé** : « nous avons reçu le rapport ». Le passé simple appartient à la langue écrite littéraire. Ce skill autorise donc :

- l'infinitif, l'impératif, le présent, le passé composé, le futur simple.
- le participe passé employé comme adjectif (« le service désactivé »).

Il évite :

- le plus-que-parfait (« le job avait terminé ») : écrivez « le job a terminé ».
- le futur antérieur (« le job aura terminé ») : écrivez « le job va terminer » ou « quand le job a terminé ».
- le passé simple et le passé antérieur (« le job termina », « le job eut terminé »).
- le subjonctif quand une autre tournure existe (« avant que le job ait terminé » → « avant la fin du job »).

**Exception, comme dans le skill d'origine :** quand la forme composée porte une information que la forme simple ne peut pas porter (une précaution, une incertitude, un ordre entre deux événements passés), gardez-la et signalez l'écart. Le conditionnel passé de précaution (« la requête aurait échoué ») et le modal suivi d'un infinitif passé (« la requête peut avoir échoué ») ne sont **jamais** des fautes : ils portent l'incertitude de l'auteur.

## Liste de contrôle rapide

Ces douze habitudes expliquent l'essentiel de ce qui rend un texte produit par une machine difficile à lire. Chacune est mécanique : vous pouvez montrer le mot ou le signe exact qui enfreint la règle. Cherchez-les toutes avant de réécrire.

1. **Rotation de synonymes** : la même chose porte plusieurs noms dans un document (« l'utilisateur », « le client », « l'usager »). Le lecteur ne sait pas s'il s'agit d'une ou de trois choses. Correction : choisissez un nom et gardez-le.
2. **Précautions empilées** : les auxiliaires et les nuances s'accumulent jusqu'à ne plus rien affirmer (« il est important de noter que cela pourrait potentiellement contribuer à améliorer »). Correction : énoncez l'affirmation, ou supprimez-la.
3. **Tournure nominale** : une action figée en nom (« procéder à la vérification de », « effectuer une analyse », « réaliser la mise à jour »). Correction : utilisez le verbe (« vérifier », « analyser », « mettre à jour »).
4. **Adjectifs marketing** : des mots qui affirment une qualité au lieu de la montrer : robuste, puissant, innovant, révolutionnaire, fluide, intuitif, ultra-rapide, de pointe. Correction : supprimez-les, ou remplacez-les par la mesure qui justifie l'affirmation.
5. **Phrases à rallonge** : plusieurs idées reliées par des points-virgules ou des tirets. Correction : une idée par phrase.
6. **Locutions verbales floues** : mettre en place, mettre en œuvre, faire appel à, revenir vers, se pencher sur. Correction : un verbe simple (installer, appliquer, utiliser, répondre, étudier).
7. **Remplissage** : des expressions longues qui n'ajoutent aucun fait (« afin de », « dans le cas où », « au niveau de », « il convient de noter que »). Correction : la forme courte (« pour », « si ») ou rien.
8. **Anglicismes de sens** : impacter, adresser un problème, faire sens, être en charge de. Correction : modifier ou toucher, traiter, avoir du sens, être responsable de.
9. **Négations trompeuses** : « ne… que », « ne » explétif, « tous… ne… pas ». Correction : « seulement », supprimer le « ne », « aucun » ou « certains… ne… pas ».
10. **Références floues** : « il », « celui-ci », « ce dernier », « en », « y » avec plusieurs antécédents possibles. Correction : répéter le nom.
11. **Consignes sans acteur ni force** : « il faut », « il faudrait », « on », « pourriez-vous ». Correction : l'impératif, ou « doit », « nous recommandons de », « peut », selon la force voulue.
12. **Formats ambigus** : « 03/04/2026 », « 1.500 », une commande entre « ». Correction : ISO 8601, « 1 500 » ou « 1,5 », accents graves.

## Méthode

1. Choisissez le mode (Strict ou Souple). Annoncez-le seulement si l'utilisateur a demandé le tableau des règles (voir Format de sortie).
2. Lisez le texte une fois pour en comprendre le sens. Ne commencez pas à réécrire avant de savoir ce qu'il doit encore dire après.
3. Parcourez-le phrase par phrase. Repérez chaque infraction aux tableaux des règles et chaque habitude de la liste de contrôle. En mode Souple, repérez les règles lexicales mais ne les appliquez pas. Ce choix se fait à la réécriture. Le linter n'a pas de mode Souple : la rotation de synonymes reste une infraction bloquante. Ajoutez `--disable rotation-synonymes` pour la retirer. Pour une première passe mécanique sur les règles structurelles, lancez `scripts/ste-lint-fr.py` (entrée standard ou fichiers, `--json` pour une sortie structurée). Il vérifie le point-virgule, la longueur des phrases, les locutions verbales floues, les anglicismes, le remplissage, les tournures nominales, les adjectifs marketing, la rotation de synonymes (verbes, et noms écrits en français ou en anglais), les conjonctions pendantes en fin d'élément de liste, la voix passive et les temps composés. Il vérifie aussi les règles propres au français : « ne… que », « ne » explétif, portée de la négation, négation incomplète, « et/ou », énumérations ouvertes, formats de nombres et de dates, valeurs littérales entre « », faux amis, conditionnel de politesse, tournures impersonnelles, pronoms démonstratifs, connecteurs à deux sens et point médian. Les règles qui demandent de comprendre la phrase (pronoms personnels, relatives, gérondif, quantités, force de l'obligation) restent à faire à la réécriture. Par conception, il ne signale jamais les précautions ni la modalité. `--baseline N` tolère N infractions bloquantes (pour adopter l'outil sur une documentation existante). `--disable regle1,regle2` désactive des règles nommées.
4. Réécrivez chaque phrase repérée pour corriger l'infraction tout en gardant exactement le sens d'origine. Si une réécriture fait perdre une précision nécessaire (une condition de sécurité, une limite de portée, un nombre), gardez la forme longue et signalez-la au lieu de simplifier en silence.
   - **Vérifiez la modalité avant de valider une réécriture.** Les précautions (« peut », « pourrait », « parfois », « risque de », « peut-être », le conditionnel) portent la confiance de l'auteur, et la confiance fait partie du contenu. Une phrase plus courte qui transforme une précaution en fait n'est pas une simplification : c'est une autre affirmation. C'est l'erreur la plus fréquente d'une réécriture STE bien intentionnée, car une limite de longueur pousse justement à couper les précautions.
   - N'ajoutez jamais un fait absent du texte source. Une réécriture qui se lit mieux parce qu'elle ajoute une cause, une fréquence ou un mécanisme n'est plus une réécriture.
   - Ne modifiez jamais le code, les identifiants, les commandes et les messages d'erreur cités.
5. Rendez le texte réécrit (voir Format de sortie). Gardez le choix du mode et l'analyse des règles pour vous, sauf si l'utilisateur a demandé à les voir.
6. Si le texte respecte déjà les règles, dites-le. N'imposez pas de changements à un texte correct.

## Format de sortie

**Par défaut : le texte réécrit, et rien d'autre.** La plupart des utilisateurs veulent un résultat à coller directement dans une description d'outil, un message d'erreur ou un prompt. Rendez le texte simplifié seul. N'ajoutez pas de préambule sur ce skill, d'annonce de mode, de nombre d'infractions, de résumé des changements, de tableau des règles ni de proposition finale d'explication.

Deux ajouts sont permis, après le texte, et seulement s'il y a quelque chose à signaler :

- `Conservé tel quel :` si l'étape 4 a gardé volontairement une forme longue. Donnez la formulation gardée et la précision qui aurait été perdue.
- `À confirmer :` si l'original a un passage à plusieurs sens et que rien dans le texte ne permet de choisir (par exemple « tous les fichiers ne sont pas copiés », une borne « jusqu'au 15 » ou un « etc. »). Citez le passage et posez la question. Ne choisissez jamais une lecture à la place de l'auteur : ce serait inventer un fait. Voir l'exemple E de `examples/avant-apres.md`.

**Sur demande : le tableau des règles.** Quand l'utilisateur demande à voir le raisonnement (« montre le diff », « quelles règles sont enfreintes », « explique les changements », « avant/après »), rendez ce tableau à la place :

```markdown
| Règle enfreinte | Original | Simplifié |
|---|---|---|
| Plus-que-parfait | « Nous avions reçu votre demande. » | « Nous avons reçu votre demande. » |
| Groupe nominal (4 noms ou plus) | « le gestionnaire de priorité de la file des tâches de l'agent » | « le gestionnaire qui fixe la priorité des tâches de l'agent » |

Mode : Strict. 7 infractions trouvées.
```

Après le tableau, ajoutez une ligne sur ce que vous avez volontairement **gardé** sans simplifier, et pourquoi (en général : la simplification aurait fait perdre une précision nécessaire).

## Limites

**Ce skill va :**
- Réécrire un français ambigu ou dense en phrases courtes, à un seul sens, à la voix active.
- Rendre seulement le texte réécrit par défaut, et nommer les règles appliquées quand l'utilisateur le demande.
- Garder chaque fait, chaque condition et chaque limite de portée du texte d'origine.
- Garder la force de chaque précaution, et n'ajouter aucune affirmation absente du texte source.
- Signaler dans une ligne `À confirmer :` chaque passage à plusieurs sens qu'il ne peut pas lever sans deviner.
- Proposer une entrée de glossaire d'une ligne pour les termes du domaine à garder.
- Respecter la typographie française (guillemets « », espaces insécables avant « : ! ? »).

**Ce skill ne va pas :**
- Prétendre connaître le dictionnaire officiel d'ASD, ni présenter un texte français comme conforme à ASD-STE100.
- Simplifier un texte créatif, marketing ou persuasif dont le ton et la nuance sont le but.
- Supprimer en silence une condition de sécurité, une exception ou une limite de portée pour raccourcir une phrase. Il signale le compromis à la place.
- Transformer « a peut-être échoué » en « a échoué », ou « pourrait venir de X » en « vient de X ». Perdre une précaution change l'affirmation.
- Garantir un document conforme aux exigences aéronautiques ou de défense. C'est un outil général de clarté inspiré de STE, pas un outil certifié.
- Rendre un contenu faible vrai ou utile. STE corrige la *forme* d'un texte, pas son fond. Un paragraphe creux réécrit avec ces règles devient un paragraphe creux, court et bien ponctué. Si le texte n'a rien à dire, aucune réécriture ne le corrige : dites-le au lieu de le polir.
- Raccourcir au-delà de la clarté. Le but n'est pas de couper des mots, mais de supprimer l'ambiguïté. Au-delà d'un certain point, la compression fait perdre du temps au lecteur. Arrêtez quand la phrase n'a plus qu'un sens, pas quand elle est la plus courte.

## Adaptations au français

Ces règles diffèrent du skill anglais d'origine, parce que la grammaire française diffère :

| Règle anglaise | Adaptation française | Raison |
|---|---|---|
| Pas de *present perfect* | Passé composé autorisé. Plus-que-parfait, futur antérieur, passé simple et passé antérieur évités. | Le passé composé est le passé courant du français. |
| Pas de *phrasal verbs* (« spin up ») | Pas de locutions verbales floues (« mettre en place ») ni d'anglicismes de sens (« impacter »). | Le français a peu de verbes à particule. Ses équivalents sont les locutions et les calques. |
| *Noun clusters* de 3 mots au plus | Groupes nominaux de 3 noms au plus, comptés à travers « de », « du », « des ». | Le français enchaîne les noms avec des prépositions au lieu de les empiler. |
| Voix passive | Voix passive, plus « on » et la forme pronominale passive (« le fichier se supprime »). | Ces deux formes cachent aussi l'acteur. |
| Précautions (« may », « might ») | Précautions (« peut », « pourrait », « peut-être ») et conditionnel. | Le conditionnel français porte souvent l'incertitude. |
| (pas d'équivalent) | Condition avant l'action, un seul registre, remplissage. | Habitudes fréquentes de la rédaction technique et administrative française. |
| Ligne `Conservé tel quel :` seulement | Ajout d'une ligne `À confirmer :`. | Plusieurs règles françaises (portée de la négation, bornes, énumérations ouvertes) révèlent des passages que seul l'auteur peut trancher. |
| (pas d'équivalent) | Négations sans piège, références explicites, gérondif au bon sujet, quantités et bornes explicites, force de l'obligation, connecteurs à un seul sens, faux amis, formats lisibles par une machine. | Constructions françaises dont la forme ne fixe pas le sens. Voir `references/specificites-francais.md`. |
| Limites de 20 et 25 mots | Inchangées. | Mesure sur les exemples : un texte français compte environ 10 % de mots en plus, et les phrases réécrites restent sous les limites. |

## Ressources

- **`references/regles-redaction.md`** : résumé détaillé des 9 sections de règles et de la structure du dictionnaire, avec les sources officielles et secondaires.
- **`references/specificites-francais.md`** : spécification des règles propres au français (problème, règle, exemples, couverture du linter), avec les mesures sur un corpus de 100 000 mots.
- **`examples/avant-apres.md`** : exemples commentés, avec des illustrations des règles et des exemples de sorties d'agents.
- **`scripts/ste-lint-fr.py`** : linter déterministe pour les règles structurelles en français, sans dépendance externe (bibliothèque standard Python seulement). Il renvoie le code 1 quand les infractions bloquantes dépassent `--baseline` (0 par défaut). Les infractions indicatives (voix passive, temps composés) ne font jamais échouer le contrôle. `--disable` désactive des règles nommées. Il ne signale jamais les précautions ni la modalité : c'est du contenu, pas du style. `--selftest` vérifie que « a peut-être échoué » et « aurait échoué » ne déclenchent aucune alerte.
