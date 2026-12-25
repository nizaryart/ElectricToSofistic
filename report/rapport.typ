#let rouge = rgb("#b5303b"); #let sarcelle = rgb("#1b7f79"); #let marine = rgb("#1f3a56"); #let gris = rgb("#6b6a65"); #let trait = rgb("#d9d8d2")
#let titre = "Synthétiseur musical à saut de fréquence à 2,4 GHz"
#let depot = "https://github.com/nizaryart/ElectricToSofistic"
#set document(title: titre, author: "Nizar YARTAOUI")
#set text(font: "Fira Sans", size: 10pt, lang: "fr", region: "FR", fill: rgb("#1c1c1c"))
#set par(justify: true, leading: 0.7em, spacing: 1.1em)
#show regex("\d (GHz|MHz/V|MHz|kHz/°C|kHz|Hz|dBm|dB/octave|dB|LUFS|Ω|kΩ|mV|V|mA|µA|pF|nF|nH|ms|ns|°C|%)"): it => it.text.replace(" ", "\u{a0}")
#let serif(..a) = text(font: "Crimson Text", ..a)

// ---------- couverture ----------
#page(margin: (x: 1.7cm, y: 1.9cm), header: none, footer: none)[
  #grid(columns: (1fr, 1fr), gutter: 0.9cm,
    box(clip: true, radius: 3pt, image("svg/couverture.png", width: 100%, height: 22.3cm, fit: "cover")),
    block(height: 22.3cm)[
      #set par(justify: false)
      #text(size: 9.5pt, weight: "semibold", fill: sarcelle, tracking: 1.4pt)[ÉCOLE NATIONALE\ DES SCIENCES APPLIQUÉES\ DE FÈS]
      #v(0.15cm) #text(size: 9.5pt, fill: gris)[Module : Circuits micro-ondes]
      #v(2.6cm)
      #rect(width: 1.3cm, height: 2.5pt, fill: rouge)
      #v(0.2cm)
      #serif(size: 25pt, weight: "semibold")[Rapport de projet]
      #v(-0.35cm)
      #serif(size: 33pt, weight: "semibold", fill: rouge)[Synthétiseur\ 2,4 GHz]
      #v(0.3cm)
      #serif(size: 17pt, fill: marine)[De l'oscillateur micro-onde\ à la note de musique]
      #v(0.2cm) #text(size: 9.5pt, fill: gris)[Conception et simulation : Qucs-S, ngspice, Python]
      #v(0.05cm) #link(depot)[#text(size: 9.5pt, fill: sarcelle)[github.com/nizaryart/ElectricToSofistic]]
      #v(1fr)
      #line(length: 100%, stroke: 0.6pt + trait)
      #text(size: 8pt, weight: "semibold", fill: sarcelle)[RÉALISÉ PAR]\ #serif(size: 15pt, weight: "semibold")[Nizar YARTAOUI]
      #v(0.1cm)
      #text(size: 8pt, weight: "semibold", fill: sarcelle)[ENCADRÉ PAR]\ #serif(size: 15pt, weight: "semibold")[Pr. Abdelhafid ESSAQY]
    ])
  #v(0.5cm) #line(length: 100%, stroke: 0.9pt + marine)
  #grid(columns: (1fr, auto), text(size: 9.5pt, fill: gris)[ENSA de Fès], text(size: 9.5pt, weight: "semibold", fill: marine)[Décembre 2026])
  #place(bottom + left, dy: 0.5cm, text(size: 7.5pt, fill: gris)[Couverture : spectrogramme d'une ligne de basse jouée par les circuits simulés du filtre et de l'enveloppe.])
]

// ---------- mise en page ----------
#set page(paper: "a4", margin: (x: 2.1cm, top: 2.3cm, bottom: 2.1cm),
  header: [#set text(size: 8pt, fill: gris); Rapport de projet — #titre #v(-0.12cm) #line(length: 100%, stroke: 0.4pt + trait)],
  footer: context [#set text(size: 8pt, fill: gris); ENSA de Fès, module Circuits micro-ondes #h(1fr) #counter(page).display() / #counter(page).final().first()])
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.7em, below: 0.9em, sticky: true)[#serif(size: 19pt, weight: "semibold")[#if it.numbering != none [#text(fill: rouge)[#counter(heading).display()] #h(0.25em)] #it.body]]
#show heading.where(level: 2): it => block(above: 1.35em, below: 0.7em, sticky: true)[#serif(size: 14pt, weight: "semibold", fill: marine)[#if it.numbering != none [#counter(heading).display() #h(0.2em)] #it.body]]
#set math.equation(numbering: "(1)", supplement: [relation])
#set list(marker: text(fill: sarcelle)[•], indent: 0.3em); #set enum(indent: 0.3em)
#show figure.caption: it => block(width: 94%)[#set par(justify: false); #text(size: 8.8pt, fill: rgb("#44433f"))[*#it.supplement #context it.counter.display(it.numbering).* #it.body]]
#set figure(gap: 0.7em); #show figure: set block(above: 1.3em, below: 1.4em)
#show figure.where(kind: table): set figure.caption(position: top)
#let fig(f, legende, w: 100%) = figure(image("svg/" + f, width: w), caption: legende)
#let tab(cols, legende, ..c) = figure(caption: legende, kind: table, {
  set text(size: 9.2pt); set par(justify: false)
  table(columns: cols, align: left + horizon, inset: (x: 7pt, y: 5.2pt), stroke: (x, y) => (bottom: if y == 0 { 0.9pt + marine } else { 0.4pt + trait }), fill: (x, y) => if y == 0 { rgb("#f1f5f7") }, ..c)
})
#let th(..a) = a.pos().map(x => text(weight: "semibold", fill: marine, x))
#let clair(c) = block(width: 100%, inset: (x: 11pt, y: 9pt), radius: 2pt, fill: rgb("#eef6f5"), stroke: (left: 2.5pt + sarcelle), breakable: false)[#text(weight: "semibold", fill: sarcelle)[En clair.] #c]

// ---------- sommaire et résumé ----------
#let petit(t) = [#serif(size: 19pt, weight: "semibold")[#t] #v(-0.45cm) #rect(width: 1.1cm, height: 2pt, fill: rouge)]
#let question(c) = block(above: 0.4em, below: 1.1em, sticky: true)[#serif(size: 13.5pt, style: "italic", fill: marine)[#c]]
#let cours(c) = block(width: 100%, inset: (x: 11pt, y: 9pt), radius: 2pt, fill: rgb("#f1f5f9"), stroke: (left: 2.5pt + marine), breakable: false)[#text(weight: "semibold", fill: marine)[Dans le cours.] #c]
#let suite(c) = block(width: 100%, above: 1.2em, below: 1.4em, breakable: false)[#text(weight: "semibold", fill: rouge)[Le problème suivant.] #c]
#petit("Sommaire")
#show outline.entry.where(level: 1): it => block(above: 0.62em, below: 0pt)[#link(it.element.location())[#text(fill: rouge, font: "Crimson Text", size: 12pt, weight: "semibold")[#box(width: 1.7em)[#it.prefix()]] #it.body() #box(width: 1fr, repeat(text(fill: trait)[.], gap: 2pt)) #it.page()]]
#outline(title: none, depth: 1)
#v(0.6cm)
#petit("Résumé")
#[
  #set text(size: 9.6pt)
  - *But.* Concevoir un synthétiseur dont chaque note est un saut de fréquence d'un oscillateur à 2,4 GHz, avec les méthodes du module.
  - *Idée centrale.* Le même transistor, le BFP420, devient amplificateur ou oscillateur selon l'endroit où l'on ajoute une impédance. La matrice $[Z]$ le montre en une ligne.
  - *Amplificateur.* Gain de 13,9 dB à 2,4 GHz, réflexions sous −21 dB, stabilité inconditionnelle de 0,1 à 6 GHz. Une seconde version, adaptée par des tronçons de ligne, donne les mêmes performances avec deux composants de moins.
  - *Oscillateur.* 2,4 GHz pour 1,48 V. Le calcul à partir de $[Z]$ prévoit sa fréquence à moins de 2 % près, et son temps de démarrage à 3 % près.
  - *Protection.* La charge déplaçait l'oscillateur de 721 MHz ; il n'en reste que 15 MHz derrière l'atténuateur et l'amplificateur.
  - *Justesse.* Une PLL fixe chaque note en 0,1 ms environ. Deux cellules tampon empêchent les sources à 2,4 GHz de s'accrocher entre elles.
  - *Son.* Une voix complète (enveloppe, filtre, VCA et distorsion), conçue avec des composants courants, reproduit le synthétiseur jouable à moins de 1,7 dB près par octave, et 2,3 dB avec la distorsion.
  - *Limite.* Tous les résultats viennent de simulations : aucun circuit n'est encore fabriqué.
  - *Fichiers.* Synthétiseur jouable, schémas Qucs-S et scripts : #link(depot)[#text(fill: sarcelle)[github.com/nizaryart/ElectricToSofistic]].
]
#page(flipped: true, margin: (x: 1.4cm, top: 1.75cm, bottom: 1.45cm))[
  #heading(numbering: none)[Le projet en un coup d'œil]
  #v(-0.25cm)
  #figure(image("svg/vue.svg", width: 100%), gap: 0.45em, caption: [L'interface du synthétiseur et, au bout de chaque flèche, le circuit simplifié que cette partie représente.])
]

= Le point de départ
#question[Peut-on faire de la musique avec un signal à 2,4 GHz ?]
Une note est une vibration de quelques centaines de hertz. Un circuit micro-onde travaille environ cinq millions de fois plus haut. Ce projet relie les deux : on déplace légèrement un oscillateur à 2,4 GHz, puis on ramène ce déplacement dans la bande audio. L'instrument est un prétexte. Il oblige à concevoir un amplificateur, un oscillateur et leur adaptation, et il donne un moyen très simple de juger le résultat : si un bloc est mal conçu, la note est fausse.

== Ce que le TP1 a montré, et ce qu'il laissait à faire
Le TP1 portait sur un transistor à effet de champ (TEC) à 11 GHz, connu seulement par ses paramètres S. Trois résultats ont servi de base à ce projet :
- les paramètres S, convertis en paramètres Z, donnent un *schéma équivalent physique* du transistor ;
- une très petite capacité entre la sortie et l'entrée suffit à rendre le transistor *potentiellement instable* ;
- l'adaptation conjuguée portait le gain de 2,94 à 12,67 dB, contre 13,00 dB prévus en négligeant $S_12$.

Le compte rendu se terminait par cette phrase : « Une adaptation bilatérale simultanée, puis le passage à des lignes microruban, constitueraient la suite naturelle de cette étude. » Ce projet fait ces deux pas : l'adaptation simultanée, puis l'adaptation par des tronçons de ligne. Il en ajoute un troisième : *utiliser volontairement l'instabilité* pour fabriquer un oscillateur.

== Le chemin parcouru
Chaque solution a fait apparaître un nouveau problème. Le rapport suit cet ordre.
#tab((auto, 1.25fr, 1.1fr, 1.1fr), [Les étapes du projet.],
  ..th("Ch.", "Question", "Notion utilisée", "Résultat"),
  [2], [Pourquoi les outils habituels ne suffisent-ils plus ?], [Longueur d'onde, ondes $a$ et $b$, matrice $[S]$], [1 cm de piste = 52° de déphasage],
  [3], [Comment passer de 2,4 GHz à une note ?], [Mélange de fréquences], [Note = écart ÷ 4096],
  [4], [Que fait vraiment le transistor ?], [Matrices $[Z]$, $[Y]$, $[h]$], [Un schéma physique, une formule pour deux circuits],
  [5], [Stable ou instable ?], [Facteur K, cercles de stabilité], [Deux chemins possibles],
  [6], [Comment amplifier sans osciller ?], [Gain $G_1 G_0 G_2$, abaque de Smith, tronçon de ligne], [13,9 dB, stable partout],
  [7], [Comment osciller volontairement ?], [Résistance négative, $abs(Gamma) > 1$], [2,28 à 2,56 GHz],
  [8], [Comment empêcher la charge de dérégler la note ?], [Cascade par $[T]$, bruit], [721 → 15 MHz],
  [9], [Comment garder la note juste ?], [Boucle à verrouillage de phase, $S_12$], [Note stable en 0,1 ms],
  [10], [Comment en faire un son ?], [Électronique audio], [Un instrument jouable])
Les chapitres 2 à 8 forment le cœur du projet et s'appuient sur le programme du module. Les chapitres 9 à 11 le dépassent : ils sont plus courts.

= Pourquoi 2,4 GHz impose d'autres outils
#question[À 440 Hz, un fil est un fil. Pourquoi n'est-ce plus vrai à 2,4 GHz ?]
== La longueur d'onde devient comparable au circuit
Un signal se propage à une vitesse finie. Pendant qu'il parcourt une longueur $l$, sa phase tourne de $phi = 2 pi l \/ lambda$. Tout dépend donc du rapport entre la taille du circuit et la longueur d'onde $lambda = c \/ f$.
#tab((1.2fr, 1fr, 1fr, 1.3fr), [Une piste de 1 cm à différentes fréquences.],
  ..th("Signal", $lambda$, $l \/ lambda$, "Effet"),
  [Réseau électrique, 50 Hz], [6 000 km], [$2 dot 10^(-9)$], [aucun],
  [Note la, 440 Hz], [681 km], [$1,5 dot 10^(-8)$], [aucun],
  [2,4 GHz dans l'air], [12,5 cm], [0,08], [29° de déphasage],
  [2,4 GHz sur circuit imprimé FR4], [6,9 cm], [*0,14*], [*52° de déphasage*])
Sur un circuit imprimé, l'onde est ralentie par l'isolant : sa longueur tombe à 6,9 cm (permittivité effective de 3,27, calculée pour une piste microruban de 50 Ω). La tension n'est alors plus la même aux deux bouts d'une piste de 1 cm.

#cours[On découpe la ligne en petites cellules d'inductance $L$ et de capacité $C$ par unité de longueur. Sans pertes, le rapport entre la tension et le courant d'une onde vaut $Z_0 = sqrt(L \/ C)$. C'est l'impédance caractéristique, ici 50 Ω.]

== De la tension à l'onde
Le cours commence par une question d'énergie : quelle charge $Z_L$ reçoit le plus de puissance d'un générateur d'impédance $Z_0$ ? En dérivant
$ P = E^2 / 2 dot R_L / ((R_L + R_0)^2 + (X_L + X_0)^2) $
on trouve $X_L = -X_0$ et $R_L = R_0$, donc $Z_L = Z_0^*$. *Toute l'adaptation d'impédance vient de ce résultat.*

Quand cette condition n'est pas remplie, une partie de l'énergie repart vers la source. On décrit donc chaque accès par une onde qui entre, $a$, et une onde qui sort, $b$. En grandeurs réduites, $v = a + b$ et $i = a - b$. Leur rapport est le coefficient de réflexion :
$ Gamma = b / a = (z - 1) / (z + 1), quad z = Z / Z_0 $

== Pourquoi la matrice $[S]$
Les matrices $[Z]$, $[Y]$ et $[h]$ se mesurent avec des accès en circuit ouvert ou en court-circuit. À 2,4 GHz, cela pose deux problèmes :
- 1 cm de piste tourne la phase de 52° : un court-circuit placé au bout n'est plus un court-circuit vu de l'autre côté ;
- avec une charge aussi extrême, le transistor peut se mettre à osciller. C'est le cas du nôtre en dessous de 1,9 GHz (chapitre 5).
La matrice $[S]$ se mesure avec 50 Ω des deux côtés. Rien n'est réfléchi par la charge, et le montage reste stable :
$ b_1 = S_11 a_1 + S_12 a_2, quad b_2 = S_21 a_1 + S_22 a_2 $
$S_11$ et $S_22$ mesurent les réflexions, $S_21$ le gain, et $S_12$ ce qui revient de la sortie vers l'entrée. *Ce dernier terme, minuscule, va décider de presque tout dans ce projet.*

#suite[Nous avons le langage. Il faut maintenant décider comment un signal à 2,4 GHz peut devenir une note.]

= De 2,4 GHz à une note de musique
#question[Pourquoi ne pas simplement diviser 2,4 GHz jusqu'à obtenir une note ?]
== L'idée simple, et pourquoi elle échoue
Diviser 2,4 GHz par un nombre fixe donne bien une fréquence audible. Mais pour monter d'une octave, il faudrait doubler la fréquence de l'oscillateur. Le nôtre s'accorde de 2,28 à 2,56 GHz : toute sa plage ne couvrirait que *deux demi-tons*.

== La solution : garder la différence
#cours[Un mélangeur combine deux fréquences. L'introduction du cours l'utilise pour monter un signal de 1 GHz autour d'une porteuse : $f_"RF" = "1 GHz" + f_"LO"$. Nous l'utilisons dans l'autre sens, en gardant la différence.]
On soustrait une fréquence fixe de 2,4 GHz. Le mélangeur donne aussi la somme, vers 4,8 GHz, qu'un simple filtre passe-bas élimine. Un petit déplacement de l'oscillateur devient alors un grand changement relatif :
$ f_"note" = (f_"VCO" - "2,4 GHz") / 4096 $

*Pourquoi diviser par 4096 ?* C'est un compromis entre trois contraintes.
- *Précision.* La boucle qui règle l'oscillateur avance par pas de 1 kHz. Après division, le pas n'est plus que de 0,24 Hz, soit un centième de demi-ton à 440 Hz. L'erreur grandit vers le grave : jusqu'à 4 centièmes pour les notes les plus basses de la basse.
- *Plage.* La note la plus aiguë utilisée, un do à 2 093 Hz, ne demande que 8,6 MHz de déplacement : 84 mV sur la commande de l'oscillateur.
- *Bruit.* Diviser une fréquence par 4096 réduit son bruit de phase de $20 log(4096) = "72 dB"$. C'est très favorable, mais nous n'avons pas simulé ce bruit.

#fig("1_system.svg", [Architecture de départ, pour l'arpégiateur. En rouge, les circuits micro-ondes à concevoir. Les chapitres 8 à 10 la complètent : atténuateur, seconde cellule, VCA et distorsion.])
*Exemple : le la à 440 Hz.* Le décalage nécessaire vaut $440 times 4096 = "1,802 MHz"$. On règle l'oscillateur à 2,401802 GHz, on soustrait 2,4 GHz, on divise par 4096 : on obtient 439,94 Hz. L'erreur est de 0,2 centième de demi-ton.

#suite[Tout repose sur un oscillateur à 2,4 GHz et sur un amplificateur qui le protège. Les deux seront faits avec le même transistor. Il faut d'abord le comprendre.]

= Le transistor vu comme un quadripôle
#question[Que se passe-t-il physiquement dans le transistor à 2,4 GHz ?]
== De $[S]$ à $[Z]$, $[Y]$ et $[h]$
Le BFP420 est un transistor bipolaire d'Infineon, polarisé ici à $V_"CE" = "2 V"$ et $I_C = "20 mA"$. Son modèle SPICE vient de la fiche technique, boîtier compris. Nous l'avons vérifié à 1,8 GHz : $|S_21|^2 = "17,2 dB"$ pour 17 dB typiques annoncés.

On simule la matrice $[S]$ avec 50 Ω, sans risque, puis on calcule les autres. En grandeurs réduites, $[z] = ([1] - [S])^(-1) ([1] + [S])$, puis $[Y] = [Z]^(-1)$.
#tab((auto, 1fr, 1fr, 1fr, 1fr), [Le BFP420 à 2,4 GHz sous ses quatre formes.],
  ..th("Matrice", "Terme 11", "Terme 12", "Terme 21", "Terme 22"),
  [$[S]$], [0,454 ∠ 160,5°], [0,082 ∠ 47,6°], [5,463 ∠ 64,9°], [0,115 ∠ −74,2°],
  [$[Z]$ (Ω)], [6,2 + j21,4], [*2,4 + j4,5*], [62,8 + j331], [37,6 + j12,8],
  [$[Y]$ (mS)], [27,3 + j13,8], [*−1,3 − j3,7*], [−12,0 − j259], [2,4 + j17,0],
  [$[h]$], [29,2 − j14,8 Ω], [0,09 + j0,09], [*8,48 ∠ −120°*], [24 − j8 mS])

== Ce que chaque matrice raconte
Les quatre matrices contiennent la même information. Mais chacune rend visible un phénomène différent.

*$[Z]$ montre ce qui est commun à l'entrée et à la sortie.* $Z_12$ est la tension qui apparaît à l'entrée quand un courant circule en sortie. Il ne peut venir que d'un élément traversé par les deux courants : l'émetteur. On lit une résistance d'environ 2 Ω et une réactance qui augmente avec la fréquence, donc une inductance : 0,30 nH. C'est la connexion interne de l'émetteur. Au TP1, la même lecture donnait la résistance de source : $R_s = "Re"(Z_12)$.

*$[Y]$ montre ce qui relie directement la sortie à l'entrée.* $Y_12 approx -j omega C$ donne une capacité de 0,20 à 0,24 pF entre le collecteur et la base. C'est l'équivalent de la capacité $C_"GD"$ ajoutée au TP1, où 0,1 pF suffisait à rendre le transistor potentiellement instable sur toute la bande.

*$[h]$ montre l'amplification du courant.* $h_21$ est le gain en courant avec la sortie en court-circuit. Il ne vaut plus que 8,5 à 2,4 GHz, et il baisse à peu près comme $1 \/ f$ : la fréquence de transition est $f_T approx |h_21| dot f approx "20 GHz"$. Surtout, *le courant de sortie est en retard de 120°* sur le courant d'entrée. Les charges mettent un certain temps à traverser le transistor et à remplir ses capacités. Ce retard sera la clé de l'oscillateur.

#tab((1.5fr, 1fr, 1fr), [Vérification : éléments lus dans les matrices et valeurs du modèle du fabricant.],
  ..th("Élément", "Lu dans les matrices, à 0,5 GHz", "Modèle du fabricant"),
  [Résistance d'émetteur], [1,99 Ω], [1,92 Ω],
  [Inductance d'émetteur], [0,30 nH], [0,28 nH],
  [Capacité collecteur-base], [0,20 pF], [0,19 pF])
#clair[À partir des seuls paramètres S, on retrouve la résistance, le fil de connexion et la capacité interne du transistor. Les matrices ne sont pas que du calcul : elles décrivent des objets réels.]

== Une seule formule pour deux circuits
#cours[L'exercice du quadripôle en T ($Z_1$ à l'entrée, $Z_2$ à la sortie, $Z_3$ au milieu) donne
$ [Z] = mat(Z_1 + Z_3, Z_3; Z_3, Z_2 + Z_3) $
Une impédance placée à l'entrée ne modifie que $Z_11$. Une impédance commune s'ajoute aux quatre termes.]
C'est exactement notre situation. Une impédance $Z_b$ dans la base s'ajoute à $Z_11$. Une impédance $Z_e$ dans l'émetteur s'ajoute partout. En écrivant $v_2 = -Z_L i_2$ à la sortie, on obtient l'impédance vue à l'entrée :
$ Z_"in" = Z_11 + Z_b + Z_e - ((Z_12 + Z_e)(Z_21 + Z_e)) / (Z_22 + Z_e + Z_L) $ <zin>
Le premier groupe est l'impédance directe. La fraction est la *réaction* : ce que la sortie renvoie vers l'entrée.
#fig("quadripoles.svg", [Le même transistor et une impédance ajoutée à deux endroits différents.])
#tab((1.5fr, auto, auto, auto, 1.2fr), [Effet de l'impédance ajoutée, à 2,4 GHz.],
  ..th("Montage", "K", $|S_11|$, $Z_"in" " sur 50 Ω"$, "Conclusion"),
  [Transistor seul], [1,05], [0,45], [19,3 + j7,3 Ω], [stable de justesse],
  [10 Ω dans la base], [1,49], [0,28], [29,3 + j7,3 Ω], [*amplificateur*],
  [1 pF dans l'émetteur], [−0,95], [1,58], [négative], [oscille, mais rien ne polarise le transistor],
  [47 Ω et 1 pF en parallèle], [−0,28], [1,36], [*−29,0* − j79,4 Ω], [*oscillateur*])
Pour l'oscillateur, la formule donne $"37,4" - "66,4" = "−29,0 Ω"$ de partie réelle : *la réaction l'emporte sur l'impédance directe*. L'entrée se comporte comme une résistance négative.

#suite[Le même composant peut donc amplifier ou osciller. Pour choisir avec certitude, il faut un critère.]

= Stabilité : la croisée des chemins
#question[Comment savoir si un circuit va amplifier ou osciller ?]
== Le lien entre résistance négative et réflexion
Une résistance normale absorbe une partie de l'onde : $|Gamma| < 1$. Si la partie réelle de $Z$ est négative, $Gamma = (z - 1) \/ (z + 1)$ dépasse 1 : *l'onde réfléchie est plus forte que l'onde reçue*. Le circuit fournit de l'énergie, prise sur l'alimentation.

Or ce que l'on voit à l'entrée dépend de la charge :
$ Gamma_1 = S_11 + (S_12 S_21 Gamma_L) / (1 - S_22 Gamma_L) $ <g1>
Si $S_12$ était nul, $Gamma_1$ vaudrait toujours $S_11$ : la charge n'aurait aucun effet. C'est $S_12$ qui ouvre le chemin de retour, donc le risque d'oscillation.

#cours[Le facteur de Rollett résume le test pour toutes les charges passives à la fois :
$ K = (1 + |Delta|^2 - |S_11|^2 - |S_22|^2) / (2 |S_12 S_21|), quad Delta = S_11 S_22 - S_12 S_21 $
Le quadripôle est inconditionnellement stable si $K > 1$ et $|Delta| < 1$. Pour $-1 < K < 1$, il faut tracer les cercles de stabilité.]

Le numérateur mesure ce qui se perd à chaque accès, le dénominateur ce qui tourne en boucle dans le transistor. Pour le BFP420 seul à 2,4 GHz, $K = "1,05"$ et $|Delta| = "0,40"$ : il est stable, mais de très peu. En dessous de 1,9 GHz, son gain augmente et $K$ passe sous 1.

== Les cercles de stabilité
Quand $K < 1$, la limite $|Gamma_1| = 1$ est un cercle dans le plan de la charge :
$ Omega_L = (S_22 - Delta S_11^*)^* / (|S_22|^2 - |Delta|^2), quad R_L = (|S_12 S_21|) / abs(|S_22|^2 - |Delta|^2) $
Pour l'oscillateur, $Omega_L = "9,84" angle "−48°"$ et $R_L = "9,51"$. Pour savoir de quel côté se trouve la zone instable, on regarde le centre de l'abaque : avec 50 Ω, $Gamma_1 = S_11$. Comme $|S_11| = "1,36" > 1$, le centre est du côté *instable*. C'est l'inverse du TP1, où le centre était toujours stable. Le même calcul du côté de la source, en échangeant $S_11$ et $S_22$, donne $Omega_S = "4,70" angle "132°"$ et $R_S = "4,88"$. Là aussi, le centre est instable, car $|S_22| = "1,21" > 1$.

#fig("stabilite.svg", [À gauche, le facteur K dans les trois cas. À droite, le cercle de stabilité de l'oscillateur à 2,4 GHz : la zone colorée, qui contient 50 Ω, permet l'oscillation.])
#suite[Deux chemins partent d'ici. Commençons par le plus proche du TP1 : l'amplificateur.]

= Le premier chemin : l'amplificateur
#question[Comment obtenir le plus de gain possible sans que le circuit oscille ?]
== Première étape : le transistor directement sur 50 Ω
Sans rien ajouter, le gain vaut $|S_21|^2 = "14,75 dB"$. C'est beaucoup, mais le montage a deux défauts. L'entrée réfléchit $|S_11|^2 = "21 %"$ de la puissance, et $K$ passe sous 1 en dessous de 1,9 GHz. Certaines charges le feraient osciller, loin de la fréquence utile.

== Deuxième étape : stabiliser
Une résistance de 10 Ω en série avec la base absorbe une partie de l'énergie qui tourne en boucle. On peut la calculer de deux façons :
- par $[Z]$, en ajoutant 10 Ω à $Z_11$ ;
- par $[T]$, en mettant en cascade le transistor et une impédance série, dont le cours donne la matrice : $S_11 = z \/ (z + 2)$ et $S_21 = 2 \/ (z + 2)$.
Les deux calculs donnent exactement le même résultat : $K = "1,49"$. Le prix à payer est de 1,2 dB de gain, qui passe à 13,6 dB.

Une seconde résistance, $R_c = "47 Ω"$ dans l'alimentation du collecteur, supprime une autre instabilité en dessous de 0,8 GHz. Elle est apparue en simulant toute la bande, et pas seulement 2,4 GHz.

== Troisième étape : que peut rapporter l'adaptation ?
#cours[Si l'on néglige $S_12$, le gain maximal se sépare en trois facteurs :
$ G_"TU,max" = underbrace(1 / (1 - |S_11|^2), G_1) dot underbrace(|S_21|^2, G_0) dot underbrace(1 / (1 - |S_22|^2), G_2) $]
Ici, $|S_12| \/ |S_21| = "1,5 %"$ : l'approximation est raisonnable. On trouve en décibels $"0,34" + "13,59" + "0,03" = "13,96 dB"$. *L'adaptation ne peut donc rapporter que 0,4 dB*, alors qu'elle rapportait 10 dB au TP1. Pourquoi une telle différence ?
#fig("tp1.svg", [Le transistor du TP1 et le BFP420. Le premier est presque au bord de l'abaque : sur 50 Ω, il réfléchit l'essentiel de la puissance. Le second est déjà proche du centre.])
Au TP1, $|S_11| = "0,85"$ : 72 % de la puissance repartait vers la source. Ici, $|S_11| = "0,28"$ avec la résistance : il ne s'en perd que 8 %. L'adaptation garde pourtant un rôle essentiel : *supprimer les réflexions*, pour que l'étage précédent, l'oscillateur, voie toujours 50 Ω.

== Quatrième étape : de l'adaptation séparée à l'adaptation simultanée
Au TP1, nous avions adapté chaque accès séparément : $Gamma_S = S_11^*$ et $Gamma_L = S_22^*$. Mais la @g1 montre que changer la charge modifie aussi l'entrée. Dès que $S_12$ n'est pas nul, il faut résoudre les deux conditions *ensemble* : $Gamma_S = Gamma_1^*$ et $Gamma_L = Gamma_2^*$. C'est la première suite annoncée au TP1.
#cours[À la sortie, $Gamma_2 = S_22 + (S_12 S_21 Gamma_S) / (1 - S_11 Gamma_S)$. Sans rien négliger, le gain transducique s'écrit :
$ G_T = (1 - |Gamma_S|^2) / (|1 - Gamma_1 Gamma_S|^2) dot |S_21|^2 dot (1 - |Gamma_L|^2) / (|1 - S_22 Gamma_L|^2) $]
Cette formule donne les gains du tableau suivant.
#tab((1.4fr, auto, auto, auto), [Trois façons de fermer le transistor (avec 10 Ω dans la base), calculées à 2,4 GHz.],
  ..th("Terminaisons", "Gain", "Réflexion à l'entrée", "Réflexion à la sortie"),
  [50 Ω des deux côtés], [13,59 dB], [−11,2 dB], [−22,3 dB],
  [Adaptation séparée, comme au TP1], [14,01 dB], [−30,8 dB], [−19,7 dB],
  [Adaptation simultanée], [*14,08 dB*], [*nulle*], [*nulle*])
L'adaptation séparée améliore l'entrée mais dégrade un peu la sortie. L'adaptation simultanée annule les deux réflexions et atteint le gain maximal $G_"T,max" = |S_21 \/ S_12| (K - sqrt(K^2 - 1)) = "14,08 dB"$. Elle demande $Gamma_S = "0,344" angle "−158°"$ et $Gamma_L = "0,199" angle "57°"$ (calcul détaillé en annexe G).

== Cinquième étape : réaliser l'adaptation avec L et C
#cours[Sur l'abaque de Smith, un élément en série déplace le point sur un cercle $r = "constante"$, un élément en parallèle sur un cercle $g = "constante"$. Pour une cellule à condensateur parallèle et inductance série : $C = |b| \/ (R_0 omega)$ et $L = R_0 |x| \/ omega$.]
On part de 50 Ω, le centre de l'abaque, et on rejoint chaque cible en deux déplacements :
- *entrée*, cible $z_S = "0,502" - j "0,145"$ : on ajoute $b = "0,996"$ en parallèle, puis $x = "0,355"$ en série ;
- *sortie*, cible $y_L = "0,764" - j "0,265"$ : on ajoute $x = "0,556"$ en série, puis $b = "0,160"$ en parallèle.
#fig("smith.svg", [Adaptation par inductances et condensateurs. Chaque chemin part de 50 Ω et rejoint la cible (étoile).])
#tab((auto, 1fr, 1fr, 1fr), [Valeurs calculées, valeurs normalisées retenues et coefficient de réflexion obtenu.],
  ..th("Accès", "Valeurs calculées", "Valeurs retenues", "Γ obtenu"),
  [Entrée], [1,32 pF et 1,18 nH], [C6 = 1,3 pF, L4 = 1,2 nH], [0,336 ∠ −159°],
  [Sortie], [1,84 nH et 0,21 pF], [L5 = 1,8 nH, C7 = 0,2 pF], [0,196 ∠ 58°])

== Sixième étape : remplacer les inductances par des lignes
Ces inductances valent 1 à 2 nH, à peu près ce qu'apporte une piste de quelques millimètres. Sur un vrai circuit, les pistes feront donc partie de l'adaptation, qu'on le veuille ou non. Autant les utiliser : c'est la seconde suite annoncée au TP1.
#cours[Un tronçon de ligne adapté ne réfléchit rien et retarde l'onde d'un angle $phi$ : $S_11 = S_22 = 0$ et $S_21 = S_12 = e^(-j phi)$. Placé devant un quadripôle, il change $S_11$ en $S_11 e^(-2 j phi)$ : l'onde traverse la ligne deux fois.]
Sur l'abaque, une ligne fait donc *tourner* le point autour du centre, sans changer $|Gamma|$. La méthode devient :
+ un élément en parallèle éloigne le point du centre jusqu'à la bonne distance : $b = 2 |Gamma| \/ sqrt(1 - |Gamma|^2)$ ;
+ un tronçon de ligne de 50 Ω le fait tourner jusqu'à la cible.
#fig("lignes.svg", [Adaptation par tronçons de ligne. Le cercle pointillé regroupe tous les points situés à la même distance du centre que la cible.])
#tab((auto, 1.1fr, 1fr, 1.2fr), [Adaptation par lignes : calcul et valeurs.],
  ..th("Accès", "Élément en parallèle", "Ligne", "Longueur sur FR4"),
  [Entrée], [$b = "+0,73"$ : 0,97 pF (retenu : 0,9 pF)], [24,1°], [4,6 mm],
  [Sortie], [$b = "−0,41"$ : 8,2 nH], [22,3°], [4,3 mm])
Pour l'entrée, un condensateur suffit. Pour la sortie, un condensateur aurait demandé une ligne de 101°, soit 19 mm : l'inductance de 8,2 nH permet une ligne quatre fois plus courte.
#fig("lignes_reponse.svg", [Les deux versions de l'amplificateur. Autour de 2,4 GHz, elles sont presque identiques.])
#tab((1.6fr, 1fr, 1fr), [Comparaison des deux versions (ngspice ; la version à lignes donne le même résultat sous Qucs-S).],
  ..th("Grandeur", "Inductances", "Tronçons de ligne"),
  [Gain à 2,4 GHz], [13,90 dB], [13,98 dB],
  [Réflexions, entrée et sortie], [−21,2 et −21,4 dB], [−22,3 et −20,0 dB],
  [Plus petit K, de 0,1 à 6 GHz], [1,24], [1,39],
  [Composants d'adaptation], [4], [2, et deux pistes],
  [30 tirages : pires réflexions, entrée et sortie], [−18,1 et −18,6 dB], [−18,6 et −19,0 dB],
  [Sortie avec 0,3 pF parasite sur le collecteur], [−18,2 dB], [−18,7 dB])
Les tirages supposent ±0,1 pF sur les petits condensateurs, ±5 % sur les inductances et ±3 % sur les longueurs. Les deux versions se valent sur le plan électrique ; la seconde a moins de composants et tient compte des pistes. Les lignes simulées sont idéales, sans pertes ni coudes. *La suite du rapport garde la version à inductances*, car c'est avec elle que la chaîne complète a été simulée.

== Résultats
Voici le circuit obtenu au bout de ces étapes. Il contient tout ce qui précède : la résistance de stabilisation, les deux cellules d'adaptation, et la polarisation.
#fig("3_amplifier.svg", [Schéma de l'amplificateur, version à inductances.], w: 76%)
#fig("ampli.svg", [Paramètres S de l'amplificateur complet, simulés sous Qucs-S (inductances : Q = 40).])
#tab((1fr, auto), [Performances de l'amplificateur.],
  ..th("Grandeur", "Valeur"),
  [Gain à 2,4 GHz], [13,9 dB, pour 14,1 dB possibles],
  [Adaptation d'entrée $S_11$ et de sortie $S_22$], [−21,2 dB et −21,4 dB],
  [Facteur K à 2,4 GHz], [1,55],
  [Bande où $K > 1$], [toute la bande simulée, 0,1 à 6 GHz],
  [Gain de 0 à 50 °C], [13,94 à 13,88 dB],
  [Niveau d'entrée dans la chaîne], [environ −4,6 dBm, soit 0,5 dB de compression],
  [Puissance de sortie à 1 dB de compression], [environ +10,9 dBm],
  [Facteur de bruit (estimation du modèle SPICE)], [4,1 dB])
*Pourquoi −21 dB, si l'adaptation simultanée annule les réflexions ?* Avec les seules cellules d'adaptation, les valeurs normalisées donnent encore moins de −40 dB. Le reste vient des éléments que ce calcul ignorait : les condensateurs de liaison de 10 pF, qui ajoutent 6,6 Ω de réactance à chaque accès, et le circuit de polarisation. En les ajoutant au calcul, on trouve −22 dB des deux côtés, comme la simulation à 1 dB près. Les 0,2 dB de gain manquants viennent des pertes des bobines et de la polarisation.

== Le bruit
Dernier point du programme : tout conducteur produit un bruit, car ses électrons s'agitent avec la chaleur. À température ambiante, une source de 50 Ω fournit $k T approx "−174 dBm"$ dans chaque hertz de bande. L'amplificateur ajoute le sien. Le facteur de bruit $F$ compare le rapport signal sur bruit avant et après lui : 4,1 dB ici. Nous verrons au chapitre 8 ce que ce chiffre devient dans la chaîne.
#suite[L'amplificateur est prêt. Il lui faut un signal à amplifier : c'est le second chemin.]

= Le second chemin : l'oscillateur
#question[Comment un transistor alimenté par une tension continue produit-il une onde à 2,4 GHz ?]
== D'où vient la résistance négative
On place un condensateur $C_2 = "1 pF"$ entre l'émetteur et la masse. Le courant d'émetteur le traverse, et la tension qui apparaît revient en série avec l'entrée. Suivons sa phase, par rapport au courant de base :
- le courant d'émetteur est la somme des courants de base et de collecteur, $(1 + h_21) i_b$ : il est en retard de 113° ;
- la tension aux bornes d'un condensateur retarde encore de 90° sur le courant.
Le retard total est de 203°, proche d'un demi-tour (180°). Une tension opposée à celle d'une résistance se comporte comme une *résistance négative* : au lieu de freiner le courant, elle le pousse. La @zin donne la valeur exacte, $Z_"in" = "−29" - j 79 " Ω"$ sur 50 Ω, soit $|Gamma_1| = "1,36"$.

Dans le langage des paramètres S, l'impédance d'émetteur ouvre volontairement le chemin de retour : $|S_12|$ passe de 0,08 à 0,39.

Le condensateur seul irait plus loin ($|S_11| = "1,58"$), mais il bloque le courant continu. Il faut une résistance d'émetteur $R_e$ en parallèle pour polariser le transistor, et elle affaiblit l'effet. Avec 47 Ω, il reste 1,36. Avec 22 Ω, il ne resterait que 1,02 : l'oscillateur démarrerait à peine.

== La condition d'oscillation
On ferme la base sur un résonateur : une inductance L1, un condensateur C1 et une diode varicap D1 en série. La même onde fait alors l'aller-retour entre le transistor ($Gamma_1$) et le résonateur ($Gamma_r$). L'oscillation démarre si elle revient plus forte et en phase :
$ |Gamma_1| dot |Gamma_r| > 1 quad "et" quad arg(Gamma_1) + arg(Gamma_r) = 0 $
Avec les impédances, on demande que la *résistance totale soit négative* et que la *réactance totale soit nulle*. En régime établi, les deux écritures sont exactement équivalentes : $Gamma_1 Gamma_r = 1$ revient à $Z_"totale" = 0$. Au démarrage, elles sont seulement voisines : là où la réactance s'annule, le produit vaut 1,26 avec une phase de 4°, presque nulle.
#tab((1.6fr, auto, auto), [Bilan à 2,4 GHz, pour une commande de 1,48 V.],
  ..th("Élément", "Résistance", "Réactance"),
  [Inductance L1 = 8,2 nH (Q = 40)], [+3,1 Ω], [+123,7 Ω],
  [Condensateur C1 = 5,6 pF], [], [−11,8 Ω],
  [Varicap : 1,39 pF, avec son boîtier et sa résistance Rt], [+3,1 Ω], [−37,1 Ω],
  [Transistor vu de la base, avec sa charge réelle au collecteur], [−27,8 Ω], [−79,5 Ω],
  [*Total*], [*−21,6 Ω*], [*−4,7 Ω*])
La réactance est presque nulle : la fréquence d'oscillation est juste au-dessus. En refaisant ce bilan à chaque fréquence, on trouve *2,43 GHz*.

== Du bruit à l'oscillation établie
Rien ne « lance » l'oscillateur : le bruit thermique suffit. Toute petite oscillation proche de la bonne fréquence est amplifiée à chaque tour. Son amplitude augmente comme $e^(t \/ tau)$, avec
$ tau = (dif X \/ dif omega) / (|R_"total"|) = "22,7 nH" / "21,5 Ω" = "1,05 ns" $
La simulation temporelle donne *1,08 ns*, et 2,44 GHz pendant la croissance. Le calcul est donc confirmé à 3 % près sur le temps, et à moins de 1 % près sur la fréquence.

Cette croissance ne peut pas durer. Quand le signal devient fort, le transistor sature et son gain moyen baisse. La résistance négative diminue jusqu'à compenser exactement les pertes : l'amplitude se stabilise. *Les paramètres S ne décrivent plus ce régime*, car ils supposent un petit signal. C'est ce que dit le cours : quand il oscille, le quadripôle ne fonctionne plus en régime linéaire. Cela explique aussi pourquoi la fréquence finale, 2,40 GHz, est un peu plus basse que celle du calcul.
#fig("condition.svg", [À gauche, la condition d'oscillation calculée à partir de la matrice $[Z]$. À droite, le démarrage simulé : l'enveloppe suit bien une exponentielle.])

== Accorder l'oscillateur
La capacité d'une varicap diminue quand la tension à ses bornes augmente. Moins de capacité en série, c'est une résonance plus haute : la tension $V_"tune"$ commande donc la fréquence.
#fig("accord.svg", [Courbe d'accord : calcul à partir de $[Z]$ et simulation temporelle. L'écart va de 1 à 2 % sur toute la plage.])
#fig("2_oscillator.svg", [Schéma de l'oscillateur commandé en tension.], w: 74%)
#tab((1fr, auto), [Performances de l'oscillateur (simulation temporelle).],
  ..th("Grandeur", "Valeur"),
  [Tension de commande pour 2,4 GHz], [1,48 V],
  [Sensibilité], [103 MHz/V],
  [Plage d'accord, de 0,25 à 3 V], [2,28 à 2,56 GHz],
  [Puissance de sortie sur 50 Ω], [+10,4 dBm],
  [Dérive en température, de 7 à 47 °C], [−242,5 kHz/°C],
  [L1, C1 et C2 tous décalés de ±5 %], [2,4 GHz reste dans la plage])
#clair[Pour l'amplificateur, on choisit les impédances pour que rien ne tourne en boucle. Pour l'oscillateur, on fait exactement le contraire. Le transistor est le même.]
#suite[Cet oscillateur a un défaut grave : sa fréquence dépend de ce que l'on branche à sa sortie.]

= Protéger l'oscillateur
#question[Comment empêcher la charge de changer la fréquence ?]
== Le problème
La @g1 agit aussi dans l'oscillateur : la charge modifie $Gamma_1$, donc la phase, donc la fréquence. Quand la charge passe de 25 à 200 Ω, la fréquence se déplace de *721 MHz*. Or une note entière ne demande que quelques mégahertz. Il faut isoler l'oscillateur.

== Quatre montages comparés
La première idée est de placer l'amplificateur derrière l'oscillateur. Nous avons simulé cette solution, puis l'atténuateur seul, puis les deux.
#fig("tampon.svg", [Déplacement de la fréquence quand la charge change, selon ce que l'on place entre l'oscillateur et la charge (simulation temporelle).])
Le résultat est surprenant : *l'amplificateur seul protège mal*, car il laisse encore 332 MHz. L'atténuateur, un simple réseau en π de trois résistances (75, 130 et 75 Ω), fait l'essentiel du travail. Mais il perd 14,5 dB, et le mélangeur a besoin de cette puissance. L'amplificateur la rend, et il ajoute sa propre isolation.

== L'explication par la matrice $[T]$
#cours[Les matrices $[S]$ ne se multiplient pas, mais les matrices $[T]$ se chaînent : $[T] = [T_1] dot [T_2]$. L'exercice de deux quadripôles adaptés en cascade donne un résultat très simple : $S_21 = g_1 g_2$ et $S_12 = r_1 r_2$. En décibels, les gains s'ajoutent, et les isolations aussi.]
Notre atténuateur et notre amplificateur sont presque adaptés : l'exercice s'applique. On attend $"−14,5" + "13,9" = "−0,6 dB"$ dans le sens direct, et $"−14,5" - "22,8" = "−37,3 dB"$ dans le sens inverse. L'annexe H calcule l'atténuateur seul, à la main. Le calcul complet par $[T]$ donne :
#tab((1fr, auto, auto, auto), [Mise en cascade à 2,4 GHz.],
  ..th("Quadripôle", $|S_21|$, $|S_12|$, $|S_11|$),
  [Atténuateur], [−14,5 dB], [−14,5 dB], [0,011],
  [Amplificateur], [+13,9 dB], [−22,8 dB], [0,087],
  [Ensemble], [*−0,6 dB*], [*−37,2 dB*], [0,010])
*Le gain est proche de 0 dB, mais le sens inverse est fermé.* C'est tout l'intérêt du montage. 

*Pourquoi l'amplificateur seul protège-t-il si mal ?* Pour revenir jusqu'à l'oscillateur, l'effet de la charge fait un aller-retour : il traverse le tampon dans un sens, puis dans l'autre. La @g1 le dit : comme $S_22$ est petit,
$ Delta Gamma_1 approx S_12 S_21 Delta Gamma_L $
C'est donc le *produit* $S_12 S_21$ qui compte. L'amplificateur affaiblit le retour de 22,8 dB, mais il amplifie l'aller de 13,9 dB : il ne reste que 8,9 dB de protection. L'atténuateur affaiblit les deux trajets : 29 dB.
#tab((1fr, auto, auto, auto), [Protection calculée et déplacement simulé, pour une charge de 25 à 200 Ω ($Delta Gamma_L = "0,933"$).],
  ..th("Montage", $|S_12 S_21|$, [$Delta Gamma_1$ calculé], "Déplacement simulé"),
  [Rien], [0 dB], [0,933], [721 MHz],
  [Amplificateur seul], [−8,9 dB], [0,335], [332 MHz],
  [Atténuateur seul], [−29,0 dB], [0,033], [25 MHz],
  [Les deux], [*−37,8 dB*], [*0,012*], [*15 MHz*])
Un calcul de deux lignes prévoit donc le bon classement et le bon ordre de grandeur.

#tab((1fr, auto, auto), [Autres effets de l'atténuateur et de l'amplificateur.],
  ..th("Grandeur", "Oscillateur seul", "Chaîne complète"),
  [Deuxième harmonique, par rapport à la porteuse], [−14 dB], [*−28 dB*],
  [Puissance de sortie], [+10,4 dBm], [environ +9,2 dBm],
  [Tension de commande pour 2,4 GHz], [1,48 V], [1,51 V])
#fig("chaine.svg", [Chaîne complète sous Qucs-S : signaux en régime établi et spectre de sortie. Le schéma complet est en annexe A.])

== Le prix à payer : le bruit
Un atténuateur affaiblit le signal, mais pas le bruit thermique, qui reste à son minimum. Placé en tête, il ajoute donc toute sa perte au facteur de bruit : $F_"total" = "14,5" + "4,1" = "18,6 dB"$, valeur confirmée par la simulation. Ce serait inacceptable dans un récepteur, où le signal est faible. Ici, le signal est fort (+10,4 dBm) : dans une bande de 1 MHz, le bruit thermique reste environ 106 dB plus bas. On peut sacrifier le bruit pour gagner l'isolation.
#clair[L'amplificateur ne sert pas à obtenir plus de puissance. Il sert de *tampon* : il rend la puissance perdue dans l'atténuateur sans rouvrir le chemin de retour.]
Il reste 15 MHz dans ce cas extrême, encore plus que l'écart d'une note. Dans l'appareil, la charge est le mélangeur : elle devrait varier beaucoup moins, et lentement. Une correction automatique peut donc s'en charger.
#suite[Cette correction est nécessaire de toute façon : un seul degré déplace l'oscillateur de 242,5 kHz.]

= Garder la note juste
#question[Comment tenir une fréquence de 2,4 GHz à un kilohertz près ?]
== La boucle à verrouillage de phase
Pour un la à 440 Hz, le décalage n'est que de 1,802 MHz, soit 17 mV sur la commande. *Un seul degré fausse cette note d'environ 2,5 demi-tons.* Nous avons d'abord essayé sans correction : sur la chaîne complète, les sauts simulés sont dans le bon ordre, mais trop courts de 49 à 78 centièmes de demi-ton, une partie de l'écart pouvant venir du calcul.

La solution est de comparer sans cesse l'oscillateur à un quartz : c'est la boucle à verrouillage de phase (PLL). La fréquence de l'oscillateur est divisée, sa phase est comparée à celle du quartz, et l'erreur filtrée corrige $V_"tune"$. Nous l'avons conçue avec un circuit réel, l'ADF4153.
#tab((1fr, auto), [Réglages retenus pour la PLL (simulée impulsion par impulsion).],
  ..th("Grandeur", "Valeur"),
  [Fréquence de comparaison], [4 MHz],
  [Pas de fréquence], [1 kHz],
  [Fréquence de coupure de la boucle ouverte], [18,9 kHz],
  [Marge de phase], [54° (52,8 à 55,4° sur 300 tirages)],
  [Filtre de boucle], [1,5 nF ; 1,2 kΩ et 22 nF ; 1,2 kΩ et 470 pF],
  [Durée d'un saut de note], [environ 0,1 ms])
#fig("pll.svg", [Boucle à verrouillage de phase : stabilité, et saut d'une note à son octave. Le schéma complet est en annexe D.])
La question est de nouveau la stabilité, mais celle d'un asservissement : si la boucle corrige trop vite ou trop tard, elle oscille à son tour. La marge de phase de 54° mesure la distance à cette limite, comme $K$ le faisait pour le transistor.

*Le glissement entre deux notes.* Dans une ligne de basse acid, certaines notes glissent vers la suivante. Notre première idée était de ralentir la boucle. Elle ne convient pas : pour une octave, l'erreur de phase atteindrait une quinzaine de tours, alors que le détecteur n'en accepte qu'un. Le microcontrôleur réécrit donc le rapport de division toutes les 50 µs. L'écart avec la courbe voulue est de 1,4 centième de demi-ton efficace.

== Un piège découvert en simulant : l'accrochage
La PLL a fait apparaître un problème que nous n'avions pas prévu. L'oscillateur travaille très près de la référence fixe de 2,4 GHz : 225 kHz d'écart seulement pour une note grave de 55 Hz, et 169 kHz pour la plus grave (41 Hz). Or un oscillateur qui reçoit un peu d'un signal voisin finit par le suivre. C'est l'*accrochage par injection*, comme deux balanciers qui se synchronisent. L'écart devient nul, et la note disparaît.

Le chemin de cette fuite est toujours le même : $S_12$. La simulation montre qu'une fuite de −42 dBm accroche l'oscillateur sur environ ±2 MHz, et que cette plage est divisée par deux chaque fois que la fuite baisse de 6 dB. Avec 37 dB d'isolation, les notes graves sont perdues. L'exercice de la cascade donne la solution : *deux cellules identiques*, donc deux fois plus d'isolation en décibels.
#tab((1fr, auto, auto, auto, auto), [Fuite de la référence vers l'oscillateur, avec une ou deux cellules.],
  ..th("Montage", $|S_21|$, $|S_12|$, "Fuite", "Plage d'accrochage"),
  [Une cellule], [−0,6 dB], [−37,2 dB], [−53 dBm], [±560 kHz],
  [Deux cellules], [−1,1 dB], [*−74,4 dB*], [−90 dBm], [*±8 kHz*])
Sur la chaîne complète, la simulation temporelle confirme qu'une note située à 225 kHz de la référence s'accroche avec une seule cellule. Elle reste libre quand la fuite est 37 dB plus faible, comme avec deux cellules. L'isolation du mélangeur (25 dB) est une hypothèse, et les fuites par le circuit imprimé et l'alimentation n'ont pas été simulées : un blindage sera nécessaire.
La basse a sa propre référence, à 2,398 GHz : elle ne travaille jamais aux mêmes fréquences que l'arpégiateur.
#clair[Dans un amplificateur tampon, $S_12$ compte autant que $S_21$. C'est lui qui empêche les deux sources de se gêner.]
#suite[La fréquence est juste et stable. Il reste à en faire un son agréable à écouter.]

= De la fréquence au son
#question[Pourquoi une fréquence juste ne suffit-elle pas à faire de la musique ?]
La fréquence fixe la *hauteur* de la note. Son *timbre* dépend des harmoniques, et son *mouvement* de la façon dont ils changent dans le temps. Ces circuits travaillent dans la bande audio : ils sortent du programme du module et sont présentés plus brièvement. Le but est de reproduire le caractère d'une basse « acid », popularisée par la TB-303.

== La forme d'onde
Le diviseur par 4096 est un compteur binaire. Sa dernière sortie donne un signal carré. Ses bits de poids fort, additionnés par des résistances, donnent une dent de scie, riche en harmoniques.

== Le filtre en échelle de diodes
#grid(columns: (1fr, 6.3cm), column-gutter: 0.6cm, align: horizon)[
Le filtre retire les harmoniques aigus. Un transistor monté en diode se comporte, pour un petit signal, comme une résistance commandée par son courant : c'est le même raisonnement petit signal que pour le BFP420. Le courant total $I$ se partage entre deux branches, donc $r = 2 V_T \/ I$. Avec les condensateurs, on obtient quatre cellules passe-bas couplées, et un seul courant déplace tout le filtre :
$ f_"rés" approx (sqrt(2) I) / (8 pi V_T C) $
Pour $I = "12 µA"$ et $C = "33 nF"$, on trouve environ 800 Hz. La simulation donne 762 Hz.
][
#fig("echelle.svg", [Cœur du filtre (voir annexe B).], w: 100%)
]
Une partie de la sortie revient à l'entrée : c'est la *résonance*. On retrouve la question du chapitre 5. Un peu de réaction crée une bosse à la fréquence de coupure ; trop de réaction, et le filtre se met à siffler tout seul. Ici, on veut pouvoir s'approcher de cette limite.
#fig("filtre.svg", [Réponse du filtre selon la résonance, et précision de la commande. Un demi-ton vaut 100 centièmes.])
#tab((1fr, auto), [Performances du filtre (12 transistors BC547, 2 circuits TL074, alimentation ±12 V).],
  ..th("Vérification", "Résultat"),
  [Pente, coupure à 762 Hz], [20 dB/octave de 2 à 4 kHz, 23 de 4 à 8 kHz],
  [Précision de la commande, 1 V par octave], [30 centièmes au plus, de 194 Hz à 6 kHz],
  [Dérive en température, commande à 0 V], [−5,6 centièmes par °C],
  [Transistors pris au hasard (30 tirages)], [coupure de 622 à 953 Hz],
  [Transistors triés par paires (30 tirages)], [coupure de 742 à 788 Hz])

== L'enveloppe et l'accent
L'enveloppe ouvre le filtre au début de chaque note, puis le referme : c'est le « wow » d'une basse acid. Le début de la note lance la charge d'un condensateur ; à 7,27 V, une bascule arrête la charge, et il se vide à travers le réglage de décroissance, jusqu'à 10 % en $t = "2,3" R C$. L'*accent* charge un second condensateur, qui n'a pas le temps de se vider entre deux notes rapprochées : *des accents qui se suivent ouvrent le filtre de plus en plus*.
#fig("enveloppe.svg", [Module d'enveloppe sous Qucs-S : six notes, dont trois accentuées. Le schéma complet est en annexe C.])
Une décroissance réglée sur 50, 400 et 2 000 ms donne 51, 399 et 1 997 ms en simulation. Sur 30 tirages de composants, le réglage de 400 ms reste entre 380 et 417 ms.

== Le volume et la distorsion
L'amplificateur commandé en tension (VCA) donne son volume à chaque note. Il utilise un LM13700, dont le gain est proportionnel à un courant de commande. La distorsion vient ensuite : un gain réglable, puis un écrêtage par une diode d'un côté et deux de l'autre. Cette dissymétrie enrichit le son.
#fig("vca.svg", [Volume de quatre notes : la courbe voulue et le circuit simulé. Le schéma complet est en annexe E.])
Le volume suit la courbe voulue à 3 % près. La distorsion propre du VCA reste entre 0,06 % et 0,65 %, et son bruit est 83 dB sous un signal de 3 V efficaces.

== La voix complète
Les quatre circuits (enveloppe, filtre, VCA et distorsion) ont joué ensemble une ligne de basse. L'écart avec le synthétiseur jouable reste inférieur à 1,7 dB par bande d'octave sans distorsion, et à 2,3 dB avec 34 % de distorsion.
#fig("comparaison.svg", [L'enveloppe et le filtre simulés, comparés au synthétiseur jouable sur la même ligne de basse.])

== La nappe : une source, six notes
La nappe joue des accords tenus. Une PLL par note coûterait trop cher. Toutes ses notes viennent donc d'une seule source à 2,4 GHz, divisée par des nombres entiers :
$ f_"note" = "2,4 GHz" / (600 times n) $
La division par 600 existe déjà dans l'ADF4153, qui peut envoyer ce signal de 4 MHz sur une de ses broches. L'erreur de hauteur reste inférieure à 0,5 centième de demi-ton jusqu'à 2 kHz.
#fig("pad.svg", [Architecture de la nappe. Le microcontrôleur calcule les mouvements lents ; le volume et le filtre restent analogiques.])
Le premier bloc, le volume des six notes, est conçu et simulé : il suit le synthétiseur jouable à 0,15 % près pour les sons lents, et à 0,9 % près pour un son bref. *Le générateur de notes et le passage d'un accord complet dans le filtre restent à concevoir.*

= L'instrument
#question[Comment entendre et montrer tout cela en direct ?]
Le synthétiseur jouable fonctionne dans un navigateur. Il réunit un arpégiateur, une basse acid, une nappe et une batterie. *Il ne simule pas les circuits en direct* : il utilise des équations rapides, réglées pour reproduire les circuits simulés.
#fig("rack.png", [Le synthétiseur en fonctionnement. La rangée du haut suit le trajet du signal : source à 2,4 GHz, oscillateur, filtre, distorsion, sortie.])
Les graphiques montrent les valeurs réelles du modèle, et non des animations. La courbe du filtre, par exemple, est la réponse petit signal de notre échelle de diodes, recalculée pendant que l'enveloppe la déplace.

Deux réglages donnent la vie du son :
- *la vitesse de l'arpège* : de 2 à 32 notes par mesure, sans changer le tempo. Dans l'appareil réel, ce sera un simple programme. À la vitesse la plus rapide et à 128 battements par minute, une note dure 59 ms : la PLL, qui en demande 0,1, suit sans difficulté ;
- *l'oscillateur lent (LFO)* : une onde de 0,03 à 20 Hz qui fait varier le volume, le filtre ou la hauteur. Pour l'arpégiateur et la basse, la variation de hauteur se ferait directement à 2,4 GHz, par la PLL.

== Le projet en une image
#fig("rack_rf.png", [La vue « 2.4 GHz » pendant que l'arpégiateur joue un la : on retrouve l'exemple du chapitre 3.])
Chaque ligne se lit de gauche à droite. Pour l'arpégiateur (en bleu) : la PLL divise par $600 + 1802 \/ 4000$, la commande vaut 1,528 V, l'oscillateur est à 2,401802 GHz, le mélangeur laisse 1,802 MHz, et le diviseur donne 439,9 Hz. En dessous, les raies de la basse et de sa référence sont presque confondues : on *voit* pourquoi l'isolation est si importante.

== Le mixage
Chaque instrument a été enregistré seul, puis analysé : niveau sonore (norme UIT-R BS.1770), équilibre des fréquences et largeur stéréo.
#fig("mixage.svg", [Style Acid avant et après mixage.], w: 90%)
Les corrections principales ont été de refaire les sons de batterie, d'ouvrir les filtres entre 2 et 8 kHz, de couper les graves inutiles et de baisser brièvement la basse à chaque coup de grosse caisse. Le niveau dans l'octave de 2 kHz est passé de −40 à −29 dB, et le facteur de crête de 10,5 à 13,8 dB.

== Les autres voix
Les deux pages suivantes montrent la basse et la nappe, comme la page 3 pour l'arpégiateur. *La basse*, très proche de sa référence, impose la seconde cellule tampon. *La nappe* suit un autre chemin : une source fixe et des divisions entières.

#page(flipped: true, margin: (x: 1.4cm, top: 1.75cm, bottom: 1.45cm))[
  == La basse en un coup d'œil
  #v(-0.1cm)
  #figure(image("svg/vue_basse.svg", width: 100%), gap: 0.45em, caption: [La vue de la basse. En rouge, la partie à 2,4 GHz ; en bleu, la partie audio ; en vert, la partie numérique.])
]
#page(flipped: true, margin: (x: 1.4cm, top: 1.75cm, bottom: 1.45cm))[
  == La nappe en un coup d'œil
  #v(-0.1cm)
  #figure(image("svg/vue_nappe.svg", width: 100%), gap: 0.45em, caption: [La vue de la nappe, avec les mêmes couleurs. Le bloc 5 reste à concevoir.])
]

= Ce que la simulation nous a appris
#question[Qu'aurions-nous raté en construisant directement ?]
Chaque circuit a suivi les mêmes étapes : calcul des valeurs à la main, simulation par un script Python qui pilote ngspice, essais avec des composants imparfaits, puis schéma sous Qucs-S et comparaison des deux.

Certaines idées naturelles se sont révélées fausses, et la simulation a fait apparaître des erreurs qui auraient coûté cher sur un vrai circuit :
#tab((1.25fr, 1fr), [Erreurs trouvées et corrections.],
  ..th("Idée naturelle, ou erreur rencontrée", "Ce que la simulation a montré, ou la correction"),
  [L'amplificateur suffirait à protéger l'oscillateur], [C'est l'atténuateur qui isole le plus ; il faut les deux],
  [Une seule cellule tampon suffirait], [Les notes graves s'accrochaient à la référence : deux cellules],
  [Ralentir la PLL ferait glisser une note], [Elle perdrait son verrouillage : on réécrit le rapport de division toutes les 50 µs],
  [Le condensateur C7 de 0,2 pF serait trop sensible aux capacités parasites], [Vérification faite, 0,3 pF de plus laisse encore −18 dB de réflexion],
  [Le modèle du BFP420 fourni avec Qucs-S contient deux paramètres faux et ignore le boîtier], [Modèle réécrit d'après la fiche technique],
  [La fréquence de l'oscillateur change de 100 MHz selon la précision du calcul], [Tolérance de calcul réduite à $10^(-4)$],
  [La contre-réaction du filtre était inversée : il oscillait à 26 Hz], [Entrées de l'amplificateur échangées],
  [En SPICE, « 1M » signifie 1 mΩ et non 1 MΩ : courant 80 fois trop fort], [Valeur écrite « 1000k »],
  [Une enveloppe de 10 V serait trop proche de la limite d'un TL074 en ±12 V], [Enveloppe ramenée à 8 V])

= Limites et réalisation
Ce travail reste une étude par simulation. Les limites connues sont les suivantes :
- l'effet complet du circuit imprimé (pertes, coudes, trous métallisés, couplages) n'est pas simulé ; les lignes du chapitre 6 sont idéales ;
- le bruit de phase n'a pas été simulé ;
- la dérive en température de l'oscillateur ne tient pas compte de celle de la varicap ;
- le mélangeur et le diviseur sont idéaux, et l'isolation de 25 dB du mélangeur est une hypothèse ;
- le modèle des amplificateurs opérationnels est simplifié et ne contient pas leur bruit propre ;
- le modèle du LM13700 a été écrit d'après sa fiche technique et vérifié sur deux valeurs seulement ;
- la nappe n'est conçue qu'en partie, et son circuit joue 6 notes à la fois, alors que l'interface en laisse sonner jusqu'à 14 ;
- l'instrument complet demande cinq sources à 2,4 GHz : deux oscillateurs mobiles pour l'arpégiateur, un pour la basse, et deux références fixes. Il faudra chercher à en réduire le nombre.

La réalisation peut se faire en trois temps :
+ *partie audio* : enveloppe, filtre et VCA sur plaque d'essai, avec un microcontrôleur comme source provisoire ;
+ *partie micro-onde* : l'amplificateur d'abord, sur circuit imprimé, pour comparer les paramètres S mesurés et simulés, puis l'oscillateur ;
+ *assemblage* : PLL, mélangeur et diviseur, avec un blindage entre les sources à 2,4 GHz.

= Conclusion
Peut-on faire de la musique avec un signal à 2,4 GHz ? Oui, en simulation : chaque note est un petit écart de fréquence, ramené dans la bande audio. Le chemin pour y arriver passe par presque tout le programme du module.
#tab((1.1fr, 1.7fr, auto), [Du cours au projet.],
  ..th("Notion du cours", "Ce qu'elle a permis", "Chapitre"),
  [Longueur d'onde, $Z_0$], [Comprendre qu'une piste de 1 cm fait partie du circuit], [2],
  [Transfert maximal, $Z_L = Z_0^*$], [Fixer le but de toute adaptation], [2, 6],
  [Matrices $[Z]$, $[Y]$, $[h]$], [Lire la physique du transistor ; prévoir la résistance négative], [4, 7],
  [Matrice $[S]$, ondes $a$ et $b$], [Décrire tous les blocs à 2,4 GHz], [2 à 8],
  [Facteur K, cercles de stabilité], [Choisir entre amplifier et osciller], [5],
  [Gain $G_1 G_0 G_2$], [Savoir que l'adaptation rapporte 0,4 dB ici, et 10 dB au TP1], [6],
  [Abaque de Smith, cellules LC], [Calculer C6, L4, L5 et C7], [6],
  [Tronçon de ligne, $e^(-j phi)$], [Remplacer des composants par des pistes de 4 à 5 mm], [6],
  [Cascade par $[T]$], [Expliquer le tampon, puis doubler l'isolation], [8, 9],
  [Bruit], [Accepter 18,6 dB en connaissance de cause], [6, 8])

Un seul terme relie toutes ces étapes : $S_12$. C'est lui qui rend l'instabilité possible, qui oblige à adapter les deux accès ensemble, qui laisse la charge agir sur l'oscillateur et qui permet à deux sources de s'accrocher. *Au TP1, nous le négligions pour calculer le gain. À la fin de ce projet, c'est le paramètre que nous surveillons le plus.*

Il reste à terminer la nappe, puis à passer de la simulation à la mesure.

#heading(numbering: none)[Références]
#[#set text(size: 9.2pt)
+ Notes de cours du module _Circuits micro-ondes_, ENSA de Fès.
+ N. Yartaoui, compte rendu du TP1 _Hyperfréquences : caractérisation d'un composant actif_, ENSA de Fès.
+ Infineon Technologies, _BFP420_, fiche technique et modèle SPICE.
+ Skyworks Solutions, _SMV1231_, fiche technique des diodes varicap de la série SMV123x.
+ Analog Devices, _ADF4153_, fiche technique, révision G.
+ Texas Instruments, _TL074_ et _LM13700_, fiches techniques.
+ T. Flowers, _The Design of the Roland Juno oscillators_, #link("https://blog.thea.codes/the-design-of-the-juno-dco/")[blog.thea.codes].
+ _KR-106 User's Guide_ (enveloppes logicielles du Juno-106), #link("https://kayrock.org/kr106/guide.html")[kayrock.org].
+ Qucs-S, version 26.2.99, et ngspice, logiciels libres de simulation de circuits.
+ VCV Rack, _Voltage Standards_, #link("https://vcvrack.com/manual/VoltageStandards")[vcvrack.com/manual/VoltageStandards].
+ UIT-R, recommandation BS.1770, mesure du niveau sonore des programmes audio.]

// ---------- annexes ----------
#set page(flipped: true, margin: (x: 1.4cm, top: 1.9cm, bottom: 1.6cm))
#counter(heading).update(0)
#let annexe(l, t) = heading(numbering: none, [Annexe #l — #t])
#annexe("A", "Schéma de la chaîne micro-onde complète")
#align(center, image("svg/schema_chaine.svg", width: 100%))
Alimentation de 3 V. RL1, RL4 et RL5 représentent les pertes des inductances (facteur de qualité 40).
#pagebreak()
#annexe("B", "Schéma du filtre en échelle de diodes")
#align(center, image("svg/schema_filtre.svg", height: 14.6cm))
#pagebreak()
#annexe("C", "Schéma du module d'enveloppe et d'accent")
#align(center, image("svg/schema_env.svg", height: 13.9cm))
Les valeurs entre accolades dépendent des réglages donnés en haut à droite (attack, decay, envamt, accent, res).
#pagebreak()
#annexe("D", "Schéma de la boucle à verrouillage de phase")
#align(center, image("svg/schema_pll.svg", width: 92%))
Modèle moyen de la boucle : le filtre de boucle a ses vraies valeurs, les autres blocs sont représentés par leur gain.
#pagebreak()
#annexe("E", "Schéma du VCA et de la distorsion")
#align(center, image("svg/schema_vca.svg", width: 100%))
#pagebreak()
#annexe("F", "Schéma de l'amplificateur adapté par des lignes")
#align(center, image("svg/schema_lignes.svg", width: 92%))
Les longueurs indiquées sont celles d'une ligne dans l'air (24,1° et 22,3° à 2,4 GHz). Sur FR4, elles deviennent 4,6 et 4,3 mm.
#pagebreak()
#annexe("G", "Calcul détaillé de l'adaptation simultanée à 2,4 GHz")
#set text(size: 9.4pt)
#set math.equation(numbering: none)
#columns(2, gutter: 0.9cm)[
*1. Le transistor avec 10 Ω dans la base.* On ajoute 10 à $Z_11$, puis on revient à $[S]$ :
$ [Z] = mat(column-gap: #1.4em, "16,16" + j "21,44", "2,38" + j "4,47"; "62,79" + j "330,96", "37,59" + j "12,80") Omega $
$ S_11 = "0,276" angle "155,2°" quad S_12 = "0,072" angle "48,4°" $
$ S_21 = "4,780" angle "65,7°" quad S_22 = "0,077" angle "−77,9°" $

*2. La stabilité.*
$ Delta = S_11 S_22 - S_12 S_21 = "0,327" angle "−63,8°" $
$ K = (1 + |Delta|^2 - |S_11|^2 - |S_22|^2) / (2 |S_12 S_21|) = "1,49" $
$K > 1$ et $|Delta| < 1$ : l'adaptation simultanée existe.

*3. Les deux conditions ensemble.* On écrit $Gamma_S = Gamma_1^*$ et $Gamma_L = Gamma_2^*$. En éliminant $Gamma_L$, on obtient une équation du second degré, dont on garde la solution de module inférieur à 1 :
$ B_1 = 1 + |S_11|^2 - |S_22|^2 - |Delta|^2 = "0,964" $
$ C_1 = S_11 - Delta S_22^* = "0,296" angle "158,3°" $
$ Gamma_S = (B_1 - sqrt(B_1^2 - 4 |C_1|^2)) / (2 C_1) = "0,344" angle "−158,3°" $
De même pour la sortie, en échangeant $S_11$ et $S_22$ :
$ B_2 = "0,823" quad C_2 = "0,157" angle "−56,8°" $
$ Gamma_L = "0,199" angle "56,8°" $

#colbreak()
*4. Vérification.* On remplace dans la formule de $Gamma_1$ :
$ Gamma_1 = S_11 + (S_12 S_21 Gamma_L) / (1 - S_22 Gamma_L) = "0,344" angle "158,3°" = Gamma_S^* $
La condition est bien remplie. Le même calcul à la sortie redonne $Gamma_L^*$.

*5. Cellule d'entrée.* La cible est $z_S = (1 + Gamma_S) / (1 - Gamma_S) = "0,502" - j "0,145"$. On part de 1 (50 Ω) :
- $C_6$ en parallèle : $y = 1 + j "0,996"$, donc $z = "0,502" - j "0,500"$ ;
- $L_4$ en série : on ajoute $j "0,355"$, et on arrive à $"0,502" - j "0,145"$.
$ C_6 = "0,996" / (50 omega) = "1,32 pF" quad L_4 = (50 times "0,355") / omega = "1,18 nH" $

*6. Cellule de sortie.* La cible est $y_L = "0,764" - j "0,265"$. On part de 1 :
- $L_5$ en série : $z = 1 + j "0,556"$, donc $y = "0,764" - j "0,425"$ ;
- $C_7$ en parallèle : on ajoute $j "0,160"$, et on arrive à $"0,764" - j "0,265"$.
$ L_5 = (50 times "0,556") / omega = "1,84 nH" quad C_7 = "0,160" / (50 omega) = "0,21 pF" $

*7. Gain obtenu.* Le gain maximal vaut 14,08 dB. Avec les valeurs normalisées (1,3 pF, 1,2 nH, 1,8 nH et 0,2 pF), le calcul donne encore 14,08 dB : l'arrondi ne coûte rien.
]
#pagebreak()
#annexe("H", "Calcul de l'atténuateur par trois méthodes du cours")
#columns(2, gutter: 0.9cm)[
L'atténuateur du chapitre 8 est un quadripôle en π : $Z_1 = "75 Ω"$ en parallèle à l'entrée, $Z_3 = "130 Ω"$ en série, $Z_2 = "75 Ω"$ en parallèle à la sortie. Trois méthodes du cours doivent donner le même résultat.

*1. Par la matrice $[Z]$ (exercice du quadripôle en π).*
$ Z_11 = Z_22 = (Z_1 (Z_2 + Z_3)) / (Z_1 + Z_2 + Z_3) = (75 times 205) / 280 = "54,9 Ω" $
$ Z_12 = Z_21 = (Z_1 Z_2) / (Z_1 + Z_2 + Z_3) = (75 times 75) / 280 = "20,1 Ω" $
*Sa nature.* $Z_12 = Z_21$ : il est *réciproque*. $Z_1 = Z_2$ : il est aussi *symétrique*. En valeurs réduites, $z_11 = "1,098"$ et $z_12 = "0,402"$, donc :
$ S_21 = (2 z_12) / ((z_11 + 1)^2 - z_12^2) = "0,804" / "4,241" = "0,189" $

*2. Par la matrice de transfert.* Elle relie l'entrée à la sortie : $v_1 = A v_2 - B i_2$ et $i_1 = C v_2 - D i_2$. On multiplie les matrices des trois éléments, dans l'ordre :
$ mat(A, B; C, D) = mat(1, 0; 1/75, 1) mat(1, 130; 0, 1) mat(1, 0; 1/75, 1) = mat(column-gap: #1.2em, "2,733", "130 Ω"; "49,8 mS", "2,733") $
On vérifie $A D - B C = 1$ (réciproque) et $A = D$ (symétrique). Puis, avec $R_0 = "50 Ω"$ :
$ S_21 = 2 / (A + B \/ R_0 + C R_0 + D) = 2 / "10,56" = "0,189" $

#colbreak()
*3. Par les matrices $[S]$, puis $[T]$.* Le cours donne la matrice $[S]$ de chaque élément :
- résistance en parallèle, $y = 50 \/ 75 = 2 \/ 3$ : $S_11 = -y / (y + 2) = -1/4$ et $S_21 = 2 / (y + 2) = 3/4$ ;
- résistance en série, $z = 130 \/ 50 = "2,6"$ : $S_11 = z / (z + 2) = "0,565"$ et $S_21 = 2 / (z + 2) = "0,435"$.
Les matrices $[S]$ ne se chaînent pas. On passe donc à la matrice $[T]$ des ondes :
$ [T] = 1 / S_21 mat(-(S_11 S_22 - S_12 S_21), S_11; -S_22, 1) $
$ [T_p] = mat(2/3, -1/3; 1/3, 4/3) quad [T_s] = mat(column-gap: #1.2em, "−0,3", "1,3"; "−1,3", "2,3") $
$ [T] = [T_p] [T_s] [T_p] = mat(column-gap: #1.2em, "0,189", "0,056"; "−0,056", "5,278") $
On revient à $[S]$ :
$ S_21 = 1 / T_22 = "0,189" quad S_11 = T_12 / T_22 = "0,011" $

*4. Résultat.* Les trois méthodes donnent $|S_21| = "0,189"$, soit *−14,45 dB* (arrondi à −14,5 dB dans le rapport), et une réflexion presque nulle. L'atténuateur laisse passer 3,6 % de la puissance. Ses résistances absorbent presque tout le reste.

*5. Ce que cela explique.* Un quadripôle réciproque affaiblit autant à l'aller qu'au retour. L'atténuateur ne peut donc pas isoler sans perdre de la puissance. Le transistor, lui, n'est pas réciproque : $|S_21| = "4,8"$ et $|S_12| = "0,07"$. C'est pourquoi on associe les deux.
]
