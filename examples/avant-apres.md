# Exemples avant / après

## Partie 1 — Illustrations des règles

Ces exemples illustrent des règles réelles d'ASD-STE100, transposées en français (voir `references/regles-redaction.md`). Ce sont des illustrations reformulées, pas des citations de la norme.

| Règle | Avant | Après | Pourquoi |
|---|---|---|---|
| Un sens par mot | « Vérifiez le système. » / « Contrôlez les connexions. » / « Validez la réception. » | « Vérifiez le système. » / « Vérifiez les connexions. » / « Vérifiez que la livraison est arrivée. » | Trois quasi-synonymes obligent le lecteur à deviner s'il s'agit de la même action. |
| Une catégorie grammaticale par mot | « Patchez le serveur. » | « Appliquez le correctif au serveur. » | Un anglicisme employé comme verbe a deux lectures possibles (patch = correctif, ou modification rapide non testée). |
| Sens précis du verbe | « Suivez les consignes de sécurité. » | « Respectez les consignes de sécurité. » | « Suivre » peut vouloir dire « venir après » ou « obéir ». STE choisit le sens sans ambiguïté. |
| Temps simples | « Nous avions reçu les rapports techniques du siège. » | « Nous avons reçu les rapports techniques du siège. » | Le plus-que-parfait suppose un autre événement passé que le texte ne nomme pas. |
| Un verbe, pas un nom | « Procédez à l'inspection du filtre. » | « Inspectez le filtre. » | La forme nominale cache l'action et ajoute un verbe vide de sens. |
| Pas de locution floue | « Mettez en place le panneau d'accès. » | « Installez le panneau d'accès. » | « Mettre en place » peut vouloir dire installer, positionner, ou organiser. |
| Condition avant l'action | « Débranchez l'alimentation si le voyant clignote. » | « Si le voyant clignote, débranchez l'alimentation. » | Le lecteur risque de débrancher avant de lire la condition. |

## Partie 2 — Application aux sorties d'agents

Ces exemples sont les équivalents français des exemples du skill d'origine. Ils montrent le vrai usage de ce skill : réécrire la sortie d'un agent pour qu'un autre agent, une couche de traduction ou un lecteur non natif la lise sans ambiguïté. Ce sont des illustrations, pas des citations d'un vrai système.

Les nombres de mots ci-dessous comptent les éléments séparés par des espaces qui contiennent au moins une lettre ou un chiffre. La ponctuation isolée (« : », « ; », « « ») ne compte pas. Un autre découpage donnera un autre nombre.

### Exemple A — Description d'outil

**Avant :**
> Cet outil va tenter de synchroniser l'état entre les différents backends qui ont été configurés, et si un conflit est détecté il pourra le résoudre automatiquement en fonction de la stratégie qui a été définie, ou à défaut il remontera le conflit pour une revue manuelle.

**Infractions repérées :**
- Deux instructions dans une phrase (synchroniser, puis résoudre ou remonter).
- Voix passive dans les relatives (« qui ont été configurés », « qui a été définie », « est détecté »).
- Locution floue (« remontera », qui a plusieurs sens en français technique).
- 46 mots, bien au-delà de la limite de 25 mots pour une description.

Ce qui n'est *pas* repéré : « va tenter de » et « pourra le résoudre ». Ce sont des précautions, pas des infractions. L'outil n'a pas la promesse de réussir, et la réécriture ne doit pas la lui donner.

**Après :**
> L'outil essaie de synchroniser l'état entre les backends configurés. S'il trouve un conflit, il lit la stratégie configurée. Si la stratégie permet une résolution automatique, l'outil peut résoudre le conflit sans utilisateur. Si l'outil ne résout pas le conflit, il signale le conflit pour une revue manuelle.

La dernière phrase dépend de la résolution réelle du conflit, pas de ce que la stratégie permet. C'est le sens de « ou à défaut » dans l'original : la solution de repli couvre aussi une résolution permise qui n'a pas eu lieu.

### Exemple B — Message d'erreur

**Avant :**
> Une erreur pourrait s'être produite lors du traitement de votre requête en raison d'une possible incohérence au niveau du format de données attendu, laquelle pourrait être causée par une version obsolète du client.

**Infractions repérées :**
- Une phrase qui porte trois affirmations séparées (une erreur, un format incohérent, une version du client).
- Remplissage (« au niveau du »).
- Tournure nominale (« lors du traitement de »).
- 33 mots, au-delà de la limite pour une description.

Ce qui n'est pas repéré : « pourrait s'être produite » et « pourrait être causée par ». Le message vient d'un système qui ne sait pas ce qui s'est passé. Les deux précautions décrivent exactement cette ignorance.

**Après :**
> Votre requête a peut-être échoué. La cause peut être un format de données différent du format attendu par le serveur. Une version obsolète du client peut causer cette différence. Vérifiez la version de votre client.

**Cet exemple est la raison d'être de la règle sur la modalité.** Une version antérieure du skill d'origine réécrivait la première phrase en « La requête a échoué », et la troisième en « une version obsolète du client **est la cause la plus fréquente** ». Les deux se lisent mieux. Les deux sont fausses : la première affirme un échec que le système soupçonne seulement, et la seconde invente une fréquence absente du texte. Une réécriture qui ajoute une cause, une fréquence ou un mécanisme n'est plus une réécriture.

Notez aussi que « a peut-être échoué » garde une précaution que la recherche de la phrase la plus courte aurait supprimée. **Quand la règle de longueur et la règle de modalité s'opposent, la modalité gagne.**

### Exemple C — Consigne entre agents

**Avant :**
> Une fois que le job amont aura terminé et à condition qu'aucune erreur n'ait été levée, l'agent aval devrait procéder à la consommation de l'artefact de sortie, bien qu'il convienne de noter que des artefacts partiels sont parfois produits en cas de timeout.

**Infractions repérées :**
- Futur antérieur (« aura terminé ») et subjonctif passé (« n'ait été levée »).
- Tournure nominale (« procéder à la consommation de ») et remplissage (« il convient de noter que »).
- Une phrase, trois faits séparés (condition de fin, action suivante, avertissement).
- 43 mots, au-delà de la limite de 20 mots pour une instruction.

**Après :**
> Attendez que le job amont termine sans erreur. Ensuite, lisez l'artefact de sortie. Attention : un timeout peut produire un artefact partiel. Vérifiez que l'artefact est complet avant de l'utiliser.

Trois choix volontaires, à dire plutôt qu'à cacher :
- « devrait procéder à la consommation » est devenu l'impératif « lisez ». STE le permet pour une instruction, quand une recommandation adressée à l'agent qui exécute est un ordre. Ne faites pas la même chose dans une description.
- La dernière phrase est **nouvelle**. L'original prévenait des artefacts partiels sans dire quoi faire. Ajouter la vérification rend l'avertissement utile, mais c'est du contenu ajouté, donc il est signalé ici au lieu d'être présenté comme une réécriture. Si le silence de l'original était volontaire, supprimez la phrase.
- « Attendez que le job amont termine » garde un subjonctif : la tournure sans subjonctif (« Attendez la fin du job amont, sans erreur ») est plus lourde. C'est l'exception prévue par la règle des temps.

### Exemple D — Prose de README (mode Souple)

**Avant :**
> Notre couche de cache est conçue pour s'intégrer de manière fluide à votre stack existante avec un minimum de friction et sans dépendance fournisseur ; elle exploite la similarité sémantique afin de réduire drastiquement les défauts de cache qui pénalisent traditionnellement les charges de travail LLM.

**Infractions repérées :**
- Adjectifs et affirmations marketing sans mesure (« de manière fluide », « un minimum de friction », « drastiquement »).
- Point-virgule qui relie deux idées séparées.
- Remplissage (« afin de ») et voix passive (« est conçue »).
- 45 mots, au-delà de la limite de 25 mots pour une description.

**Après :**
> Nous avons conçu notre couche de cache pour s'intégrer à votre stack actuelle sans dépendance fournisseur. Elle utilise la similarité sémantique pour réduire les défauts de cache, un problème ancien des charges de travail LLM.

Le mode Souple n'a pas imposé un seul terme par concept. Il a quand même supprimé les adjectifs marketing, le point-virgule et la longueur. Il a gardé « conçu pour », car l'original décrit un objectif de conception, pas un résultat.

Une version antérieure du skill d'origine ajoutait deux faits : qu'un cache normal compare les requêtes par texte exact, et que ce cache ne stocke aucune donnée hors de votre stack. L'original n'affirme aucun des deux. Une réécriture qui ajoute un fait n'est plus une réécriture.

### Exemple E — Consigne entre agents, pièges propres au français

**Avant :**
> Comme le quota ne permet que 1.500 requêtes par jour, il faut que l'agent ne relance l'extraction qu'après le 03/04/2026, et tous les fichiers ne doivent pas être retraités : celui-ci doit ignorer les éventuels doublons, les fichiers vides, etc.

**Infractions repérées :**
- « Comme » en tête de phrase : cause ou comparaison ? Ici, une cause.
- Deux « ne… que » : ce sont des restrictions, pas des négations.
- « 1.500 » : 1500 ou 1,5 ?
- « il faut que l'agent » : tournure impersonnelle autour d'un acteur pourtant nommé.
- « 03/04/2026 » : 3 avril ou 4 mars ? Et « après le 3 avril » : le 3 avril est-il inclus ?
- « tous les fichiers ne doivent pas être retraités » : aucun fichier, ou une partie seulement ?
- « celui-ci » : l'agent ou le quota ?
- « éventuels » : faux ami pour un lecteur qui pense en anglais.
- « etc. » : l'agent ne peut pas deviner les autres fichiers à ignorer.
- 39 mots, une seule phrase, plusieurs instructions.

**Après :**
> Le quota permet seulement 1 500 requêtes par jour. Pour cette raison, l'agent relance l'extraction seulement après le 3 avril 2026 (`2026-04-03`). L'agent ignore les doublons et les fichiers vides.
>
> À confirmer : « tous les fichiers ne doivent pas être retraités » veut-il dire « aucun fichier » ou « une partie des fichiers » ? Le 3 avril est-il inclus ? Quels autres fichiers l'agent doit-il ignorer (« etc. ») ?

Trois passages de l'original ont plusieurs sens, et rien dans le texte ne permet de choisir. La réécriture ne choisit pas à la place de l'auteur : elle garde ce qu'elle peut écrire sans deviner, et pose la question dans une ligne `À confirmer :`. Choisir une lecture au hasard serait inventer un fait. C'est l'erreur que l'exemple B décrit.

La date « 03/04/2026 » est lue comme le 3 avril, parce que le texte est en français. C'est une hypothèse raisonnable, mais la réécriture la rend visible en écrivant le mois en lettres et la date ISO.

## Comment lire ces exemples

La partie 1 montre les règles sur lesquelles ce skill repose. La partie 2 montre leur transfert : la même discipline (un sens par mot, voix active, temps simples, une instruction par phrase, des conditions explicites au lieu de subordonnées cachées) rend plus sûrs les textes lus par une machine ou traduits, pas seulement les manuels d'avion.
