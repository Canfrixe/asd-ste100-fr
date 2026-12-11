# Règles de rédaction ASD-STE100 : résumé et sources

Ce fichier résume la description publique et officielle d'ASD-STE100 (Simplified Technical English, « anglais technique simplifié »). Il reformule les *catégories* de règles. Il ne reproduit ni le texte de la norme ni son dictionnaire d'environ 900 mots. Pour le document de référence, demandez le téléchargement gratuit sur le site officiel.

C'est la traduction du fichier `references/writing-rules.md` du dépôt [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill), avec une section ajoutée sur l'adaptation au français.

## Ce qu'est ASD-STE100

ASD-STE100 est une langue naturelle contrôlée, publiée pour la première fois en 1986 (document AECMA PSC-85-16598) par l'organisme devenu ASD (l'association européenne des industries de l'aérospatiale et de la défense). Les compagnies aériennes européennes, dont le personnel était surtout non anglophone, l'ont demandée. Elles avaient besoin d'une documentation de maintenance impossible à mal lire, car une consigne mal lue sur un avion peut tuer. Le Simplified Technical English Maintenance Group (STEMG) maintient la norme. Elle est téléchargeable gratuitement depuis l'Issue 6 (2013). L'édition actuelle est l'Issue 9 (janvier 2025).

## Structure

- **53 règles de rédaction en 9 sections** : choix des mots, grammaire, structure des phrases et style.
- **Un dictionnaire** d'environ 900 mots approuvés, chacun limité à un sens et une catégorie grammaticale, plus environ 1 200 mots à éviter avec leurs remplacements.
- **Une permission terminologique** : une organisation peut définir son propre dictionnaire de noms et de verbes techniques approuvés, en plus des 900 mots de base, pour le vocabulaire de son domaine.

## Catégories de règles (reformulées)

**Choix des mots**
- Utiliser seulement des mots approuvés, dans leur sens et leur catégorie grammaticale approuvés.
- Chaque mot a un seul sens. Ne pas compter sur le contexte pour choisir entre plusieurs sens d'un mot.
- Préférer le mot simple, court et courant au synonyme formel ou rare.
- Utiliser un verbe approuvé pour une action, pas un nom dérivé de ce verbe (règle 3.7).
- Ne pas former de verbes à particule en associant un verbe et une préposition (règle 9.3). Leur sens ne se déduit pas de leurs parties, et les lecteurs non natifs comme les systèmes de traduction les comprennent mal.

**Formes verbales**
- Formes permises : infinitif, impératif, présent simple, passé simple anglais, futur simple, et participe passé employé seulement comme adjectif.
- Pas de *present perfect*, de *past perfect* ni d'autre forme composée avec auxiliaire. « We have received » est interdit. « We received » est permis.
- Les formes en « -ing » sont permises seulement comme nom technique ou dans un nom technique, pas comme forme verbale.

**Voix**
- La voix active est obligatoire pour les procédures et les instructions.
- La voix passive est permise seulement dans les descriptions, et seulement quand l'acteur est vraiment inconnu ou sans importance pour le lecteur.

**Structure des phrases**
- Une instruction par phrase.
- Environ 20 mots au plus par phrase pour les procédures et les instructions. Environ 25 mots au plus pour les descriptions.
- Ne pas supprimer des parties de la phrase (verbe, sujet, article) pour la raccourcir. La norme précise que cela crée de l'ambiguïté au lieu de la clarté.
- Les groupes de noms empilés comme modificateurs sont limités à 3 mots.
- Le point-virgule est interdit (règle 8.1) : la norme autorise toute la ponctuation anglaise standard, sauf le point-virgule. Écrire des phrases séparées. Tous les autres signes restent permis, y compris le tiret long.

**Structure des paragraphes et du document**
- Un sujet par paragraphe.
- Environ 6 phrases au plus par paragraphe.
- Utiliser des listes verticales (numérotées ou à puces) pour les suites d'étapes, les conditions ou les énumérations complexes, au lieu de les cacher dans la prose.

**Consignes de sécurité**
- Une consigne de sécurité commence par un ordre ou une condition clairs. Elle n'est pas cachée au milieu d'une phrase.

## Adaptation au français

ASD-STE100 définit l'anglais seulement. Il n'existe pas de norme STE française officielle. Ce skill transpose les règles ainsi :

| Catégorie | Règle anglaise | Transposition française |
|---|---|---|
| Formes verbales | Pas de *present perfect* ni de forme composée. | Le passé composé est permis : c'est le passé courant du français. Le plus-que-parfait, le futur antérieur, le passé simple et le passé antérieur sont évités. Le subjonctif est évité quand une autre tournure existe. |
| Verbes à particule | Interdits (règle 9.3). | Les locutions verbales floues (« mettre en place », « faire appel à ») et les anglicismes de sens (« impacter », « adresser un problème ») sont évités. |
| Groupes de noms | 3 mots au plus. | 3 noms au plus dans un groupe nominal, en comptant les noms reliés par « de », « du », « des » ou « d' ». |
| Voix | Active, sauf acteur inconnu. | Même règle. « On » et la forme pronominale passive (« le fichier se supprime ») cachent aussi l'acteur. |
| Ellipse | Ne pas supprimer sujet, verbe ou article. | Même règle, plus la négation complète : « ne… pas », jamais « c'est pas ». |
| Consignes de sécurité | Ordre ou condition en premier. | La condition passe avant l'action dans toutes les instructions : « Si le réseau est lent, augmentez le délai. » |
| Registre | (une seule forme d'impératif en anglais) | Une seule forme pour les instructions dans un document : l'impératif avec « vous », ou l'infinitif. |
| Ponctuation | Pas de point-virgule. | Même règle. La typographie française (espaces insécables, guillemets « ») reste intacte. |

Les limites de longueur (20 et 25 mots) restent les mêmes qu'en anglais. Une phrase française compte souvent un peu plus de mots que la même phrase anglaise. Si une limite devient gênante, coupez la phrase : n'augmentez pas la limite.

## Pourquoi ce skill applique STE aux sorties d'agents

STE a été conçu pour supprimer l'ambiguïté pour un lecteur qui ne peut pas poser de question : un technicien sur le tarmac, avec son manuel, sans auteur à appeler. Un agent IA qui lit la sortie d'un autre agent, une description d'outil ou un message système est dans la même position. Il n'a aucun moyen de demander si une phrase passive veut dire que l'appelant fait X, ou que l'appelé fait X. Les règles qui protègent un mécanicien d'une valeur de couple mal lue protègent aussi un agent d'une consigne mal lue.

## Sources

- [Site officiel ASD-STE100](https://www.asd-ste100.org/)
- [ASD-STE100 — About STE](https://www.asd-ste100.org/about_STE.html)
- [ASD Europe — Simplified Technical English](https://www.asd-europe.org/standards-specifications/simplified-technical-english/)
- [Simplified Technical English — Wikipédia](https://en.wikipedia.org/wiki/Simplified_Technical_English)
- [TechScribe — ASD-STE100 Simplified Technical English](https://www.techscribe.co.uk/techw/asd-simplified-technical-english.htm)
- [SKYbrary — Simplified Technical English (STE)](https://skybrary.aero/articles/simplified-technical-english-ste)
