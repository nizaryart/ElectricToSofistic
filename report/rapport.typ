#let rouge = rgb("#b5303b"); #let sarcelle = rgb("#1b7f79"); #let marine = rgb("#1f3a56"); #let gris = rgb("#6b6a65"); #let trait = rgb("#d9d8d2")
#let titre = "Synthétiseur musical à saut de fréquence à 2,4 GHz"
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
#set math.equation(numbering: "(1)")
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
#petit("Sommaire")
#show outline.entry.where(level: 1): it => block(above: 0.62em, below: 0pt)[#link(it.element.location())[#text(fill: rouge, font: "Crimson Text", size: 12pt, weight: "semibold")[#box(width: 1.7em)[#it.prefix()]] #it.body() #box(width: 1fr, repeat(text(fill: trait)[.], gap: 2pt)) #it.page()]]
#outline(title: none, depth: 1)
#v(0.7cm)
#petit("Résumé")
#[
  #set text(size: 9.6pt)
  - *But.* Concevoir un synthétiseur dont chaque note est un saut de fréquence d'un oscillateur à 2,4 GHz.
  - *Idée centrale.* Un même transistor, le BFP420, sert d'amplificateur ou d'oscillateur selon ce que l'on place autour de lui.
  - *Amplificateur.* Gain de 13,9 dB à 2,4 GHz, adaptation meilleure que −21 dB aux deux accès, stabilité inconditionnelle de 0,1 à 6 GHz.
  - *Oscillateur.* 2,4 GHz pour une commande de 1,48 V, sensibilité de 103 MHz/V, +10,4 dBm.
  - *Isolation.* Une variation de charge de 25 à 200 Ω déplace l'oscillateur seul de 721 MHz, contre 15 MHz derrière l'atténuateur et l'amplificateur.
  - *Son.* Un filtre en échelle de diodes et un module d'enveloppe, conçus avec des composants courants, reproduisent le son du synthétiseur jouable à environ 1 dB près par octave.
  - *Limite.* Tous les résultats viennent de simulations : aucun circuit n'est encore fabriqué.
]
#pagebreak()

= Introduction
Ce projet part d'une question simple : peut-on faire de la musique avec un signal à 2,4 GHz ? Une note est une fréquence de quelques centaines de hertz. Un circuit micro-onde travaille dix millions de fois plus haut. Le lien entre les deux est le *saut de fréquence* : on déplace légèrement un oscillateur à 2,4 GHz, puis on ramène ce déplacement dans la bande audio.

Le projet applique ainsi les notions du module Circuits micro-ondes à un système complet : matrice $[S]$, gain, adaptation, abaque de Smith et stabilité. Le but est aussi de préparer une réalisation : chaque bloc doit pouvoir être construit avec de vrais composants.

#tab((auto, 1fr, auto), [Contenu du projet et état d'avancement.],
  ..th("Partie", "Contenu", "État"),
  [Micro-ondes\ (cœur du projet)], [Oscillateur, atténuateur et amplificateur à 2,4 GHz], [Conçus et simulés],
  [Passage au son], [PLL, mélangeur, division par 4096], [Modèles idéaux],
  [Son], [Filtre en échelle de diodes, enveloppe et accent], [Conçus et simulés],
  [Son], [Amplificateur commandé (VCA), distorsion], [Modèles, circuits à venir],
  [Démonstration], [Synthétiseur jouable en direct dans un navigateur], [Fonctionne])

= Principe : une note est un saut de fréquence
#fig("1_system.svg", [Architecture du système. Les deux blocs rouges sont les circuits micro-ondes conçus dans ce projet.])
La fréquence audio s'obtient en trois étapes : décaler l'oscillateur, soustraire 2,4 GHz, puis diviser par 4096.
$ f_"note" = (f_"VCO" - "2,4 GHz") / 4096 $

*Exemple : le la à 440 Hz.*
+ Le séquenceur choisit la note. Le décalage nécessaire vaut $440 times 4096 = "1,802 MHz"$.
+ La boucle à verrouillage de phase (PLL) règle l'oscillateur à 2,401802 GHz, par pas de 1 kHz.
+ Le mélangeur soustrait une fréquence fixe de 2,4 GHz. Il reste 1,802 MHz.
+ La division par 4096 donne 439,94 Hz. L'erreur est de 0,2 centième de demi-ton : elle est inaudible.

La division a un autre avantage. Elle réduit le bruit de phase de $20 log(4096) = "72 dB"$ : celui de l'oscillateur devient inaudible.

#clair[Le signal à 2,4 GHz fixe la *hauteur* de la note. Le filtre et l'enveloppe, placés ensuite, fixent son *timbre*, c'est-à-dire la couleur du son.]

= Le transistor BFP420
Le BFP420 est un transistor bipolaire d'Infineon pour les hautes fréquences. Il est polarisé à $V_"CE" = "2 V"$ et $I_C = "20 mA"$. Son modèle SPICE est celui de la fiche technique, boîtier compris. Nous l'avons vérifié à 1,8 GHz : $|S_21|^2 = "17,2 dB"$ pour 17 dB typiques annoncés, et un gain maximal stable de 20,4 dB pour 21 dB.

#tab((1fr, 1fr, 1fr, 1fr), [Paramètres S du BFP420 à 2,4 GHz (2 V, 20 mA, 50 Ω).],
  ..th($S_11$, $S_21$, $S_12$, $S_22$), [0,454 ∠ 160,5°], [5,463 ∠ 64,9°], [0,082 ∠ 47,6°], [0,115 ∠ −74,2°])

La stabilité se juge avec le facteur de Rollett :
$ K = (1 - |S_11|^2 - |S_22|^2 + |Delta|^2) / (2 |S_12 S_21|), quad Delta = S_11 S_22 - S_12 S_21 $
Le transistor est inconditionnellement stable si $K > 1$ et $|Delta| < 1$. Seul, à 2,4 GHz, il donne $K = "1,05"$ et $|Delta| = "0,40"$ : il est stable de justesse. En dessous de 1,9 GHz, $K$ passe sous 1.

Cette position limite est intéressante, car un seul composant suffit pour choisir le comportement :
- une résistance de 10 Ω en série avec la base donne $K = "1,49"$ : on obtient un *amplificateur* ;
- un condensateur de 1 pF entre l'émetteur et la masse, avec la résistance de polarisation de 47 Ω en parallèle, donne $K = "−0,28"$ : on obtient un *oscillateur*.

Pour $-1 < K < 1$, la stabilité dépend de la charge : il faut tracer les cercles de stabilité. Leur centre et leur rayon dans le plan de charge sont :
$ Omega_L = (S_22 - Delta S_11^*)^* / (|S_22|^2 - |Delta|^2), quad R_L = (|S_12 S_21|) / abs(|S_22|^2 - |Delta|^2) $
Pour l'oscillateur, $Omega_L = "9,84" angle "−48°"$ et $R_L = "9,51"$. Le centre de l'abaque (50 Ω) est du côté instable, car $|S_11| = "1,36"$ dépasse 1.

#fig("stabilite.svg", [À gauche, le facteur K dans les trois cas. À droite, le cercle de stabilité de l'oscillateur à 2,4 GHz : la zone colorée, qui contient 50 Ω, permet l'oscillation.])

= Amplificateur à 2,4 GHz
== Stabilisation
La résistance $R_"stab" = "10 Ω"$ coûte un peu de gain mais éloigne le circuit de l'instabilité. Une résistance $R_c = "47 Ω"$ dans l'alimentation du collecteur supprime une seconde instabilité, en dessous de 0,8 GHz. Sans elle, l'amplificateur pourrait osciller loin de sa fréquence utile.

== Gain : que peut apporter l'adaptation ?
Si l'on néglige $S_12$ (transistor supposé unilatéral), le gain transducique maximal se décompose en trois facteurs :
$ G_"TU,max" = underbrace(1 / (1 - |S_11|^2), G_1) dot underbrace(|S_21|^2, G_0) dot underbrace(1 / (1 - |S_22|^2), G_2) $
Avec $R_"stab"$, on trouve en décibels $"0,34" + "13,59" + "0,03" = "13,96 dB"$. Ici, $|S_12| \/ |S_21| = "1,5 %"$ : l'approximation est bonne, mais pas parfaite. Sans elle, le gain maximal est :
$ G_"T,max" = abs(S_21 / S_12) (K - sqrt(K^2 - 1)) = "14,08 dB" $
L'adaptation apporte donc moins de 0,5 dB. Son vrai rôle est de *supprimer les réflexions* : à l'entrée, elles passent de −11 dB à −21 dB.

== Adaptation simultanée
Pour l'atteindre, le transistor doit voir $Gamma_S = "0,344" angle "−158°"$ à l'entrée et $Gamma_L = "0,199" angle "57°"$ à la sortie. Deux cellules en L transforment 50 Ω en ces valeurs. En grandeurs réduites ($R_0 = "50 Ω"$) :
- *entrée*, cible $z_S = "0,502" - j "0,145"$ : on ajoute $b = "0,996"$ en parallèle, puis $x = "0,355"$ en série ;
- *sortie*, cible $y_L = "0,764" - j "0,265"$ : on ajoute $x = "0,556"$ en série, puis $b = "0,160"$ en parallèle.
Les composants s'en déduisent par $C = b \/ (R_0 omega)$ et $L = R_0 x \/ omega$.

#fig("smith.svg", [Adaptation sur l'abaque de Smith, avec les valeurs normalisées des composants. Chaque chemin part de 50 Ω et rejoint la cible (étoile).])

#tab((auto, 1fr, 1fr, 1fr), [Valeurs calculées, valeurs normalisées retenues et coefficient de réflexion obtenu.],
  ..th("Accès", "Valeurs calculées", "Valeurs retenues", "Γ obtenu"),
  [Entrée], [1,32 pF et 1,18 nH], [C6 = 1,3 pF, L4 = 1,2 nH], [0,336 ∠ −159°],
  [Sortie], [1,84 nH et 0,21 pF], [L5 = 1,8 nH, C7 = 0,2 pF], [0,196 ∠ 58°])

#fig("3_amplifier.svg", [Schéma de l'amplificateur.], w: 78%)

== Résultats
#fig("ampli.svg", [Paramètres S de l'amplificateur complet, simulés sous Qucs-S (inductances : Q = 40).])
#tab((1fr, auto), [Performances de l'amplificateur.],
  ..th("Grandeur", "Valeur"),
  [Gain à 2,4 GHz], [13,9 dB],
  [Adaptation d'entrée $S_11$ et de sortie $S_22$], [−21,2 dB et −21,4 dB],
  [Facteur K à 2,4 GHz], [1,55],
  [Bande où $K > 1$], [toute la bande simulée, 0,1 à 6 GHz],
  [Composants d'adaptation à ±10 % (40 tirages) : gain], [13,86 à 13,93 dB],
  [Mêmes tirages : pires $S_11$ et $S_22$], [−16,9 dB et −19,1 dB],
  [Gain de 0 à 50 °C], [13,94 à 13,88 dB],
  [Niveau d'entrée dans la chaîne], [environ −4,6 dBm],
  [Compression à ce niveau], [0,5 dB],
  [Puissance de sortie à 1 dB de compression], [environ +10,9 dBm],
  [Facteur de bruit (estimation du modèle SPICE)], [4,1 dB])
#clair[L'amplificateur atteint 13,9 dB sur les 14,1 dB possibles, et il travaille sous sa limite de puissance. L'écart de 0,2 dB vient surtout des pertes des inductances.]

= Oscillateur commandé en tension
== Condition d'oscillation
Un oscillateur est un circuit volontairement instable. Avec $C_2 = "1 pF"$ dans l'émetteur et une charge de 50 Ω, la base présente une impédance d'environ $"−30" - j 79 " Ω"$. Sa partie réelle est *négative* : le transistor fournit de l'énergie au lieu d'en absorber. L'oscillation démarre si, à la fréquence voulue :
$ |Gamma_"in"| dot |Gamma_"r"| > 1 quad "et" quad arg(Gamma_"in") + arg(Gamma_"r") = 0 $
où $Gamma_"r"$ est le coefficient de réflexion du résonateur branché sur la base. Celui-ci contient l'inductance L1, le condensateur C1 et une diode varicap D1. La tension $V_"tune"$ change la capacité de la varicap, donc la fréquence.

La résistance d'émetteur $R_e$ est importante : avec 47 Ω, $|S_11|$ vaut 1,36 et l'oscillation démarre bien. Avec 22 Ω, il ne vaut plus que 1,02 et l'oscillateur démarre à peine.

#fig("2_oscillator.svg", [Schéma de l'oscillateur commandé en tension.], w: 78%)

== Résultats
#fig("vco.svg", [Démarrage de l'oscillateur à la mise sous tension, et fréquence en fonction de la tension de commande.])
#tab((1fr, auto), [Performances de l'oscillateur.],
  ..th("Grandeur", "Valeur"),
  [Tension de commande pour 2,4 GHz], [1,48 V],
  [Sensibilité], [103 MHz/V],
  [Plage d'accord, de 0,25 à 3 V], [2,28 à 2,56 GHz],
  [Puissance de sortie sur 50 Ω], [+10,4 dBm],
  [Dérive en température, de 7 à 47 °C], [−242,5 kHz/°C],
  [L1, C1 et C2 tous décalés de ±5 %], [2,4 GHz reste dans la plage])

= Chaîne complète et rôle de l'amplificateur
L'oscillateur attaque un atténuateur en π de 14,5 dB (75, 130 et 75 Ω), puis l'amplificateur. Perdre 14,5 dB pour en regagner 13,9 semble inutile. C'est pourtant ce qui protège l'oscillateur.

*Démonstration par la matrice $[T]$.* Les matrices $[S]$ ne se multiplient pas, mais les matrices $[T]$ se chaînent : $[T] = [T_"att"] dot [T_"amp"]$. En revenant à $[S]$, on obtient :
#tab((1fr, auto, auto, auto), [Mise en cascade à 2,4 GHz.],
  ..th("Quadripôle", $|S_21|$, $|S_12|$, $|S_11|$),
  [Atténuateur], [−14,5 dB], [−14,5 dB], [0,011],
  [Amplificateur], [+13,9 dB], [−22,8 dB], [0,087],
  [Ensemble], [*−0,6 dB*], [*−37,2 dB*], [0,010])
L'oscillateur voit $Gamma_1 = S_11 + (S_12 S_21 Gamma_L) / (1 - S_22 Gamma_L)$. Quand la charge passe de 25 à 200 Ω, $Gamma_L$ varie de 0,933, mais $Gamma_1$ ne varie que de 0,012 : *75 fois moins*. La simulation temporelle confirme cet effet : le déplacement de fréquence est divisé par 48.

*Bruit.* L'atténuateur placé en tête dégrade le facteur de bruit de l'ensemble à 18,6 dB. Ce serait inacceptable dans un récepteur. Ici, le signal est fort (+10,4 dBm) : le bruit thermique ajouté reste environ 106 dB plus bas dans une bande de 1 MHz.

#tab((1fr, auto, auto), [Effet de l'atténuateur et de l'amplificateur.],
  ..th("Grandeur", "Oscillateur seul", "Chaîne complète"),
  [Déplacement de fréquence, charge de 25 à 200 Ω], [721 MHz], [*15 MHz*],
  [Deuxième harmonique, par rapport à la porteuse], [−14 dB], [*−28 dB*],
  [Puissance de sortie], [+10,4 dBm], [environ +9,2 dBm],
  [Tension de commande pour 2,4 GHz], [1,48 V], [1,51 V])

#fig("chaine.svg", [Chaîne complète sous Qucs-S : signaux en régime établi et spectre de sortie. Le schéma complet est en annexe A.])
#clair[L'amplificateur ne sert pas à obtenir plus de puissance. Il sert de *tampon* : ce qui se passe à la sortie ne dérègle plus l'oscillateur, donc la note reste juste.]

= Du signal à 2,4 GHz à la note
Ces blocs sont représentés par des modèles idéaux : leur conception détaillée sort du module.

*Pourquoi une PLL est indispensable.* La note la 440 Hz ne demande qu'un décalage de 1,802 MHz, soit 17 mV sur la commande de l'oscillateur. Or celui-ci dérive de 242,5 kHz par degré : *un seul degré fausse cette note d'environ 2,5 demi-tons*. Sans PLL, les sauts simulés sur la chaîne complète sont dans le bon ordre, mais trop courts de 49 à 78 centièmes de demi-ton, une partie de cet écart pouvant venir du calcul. La PLL compare en permanence l'oscillateur à un quartz et corrige sa commande.

#tab((1fr, auto), [Réglages retenus pour la PLL (modèle linéaire idéal).],
  ..th("Grandeur", "Valeur"),
  [Fréquence de comparaison], [4 MHz],
  [Pas de fréquence], [1 kHz],
  [Bande passante de la boucle], [20 kHz],
  [Durée d'un saut de note], [environ 0,1 ms])

*Le glissement entre deux notes.* Dans une ligne de basse acid, certaines notes glissent vers la suivante. Ici, il suffit de ralentir la boucle de la PLL : la fréquence rejoint alors la nouvelle note en 60 ms environ. Un réglage micro-onde devient ainsi un effet musical.

*La forme d'onde.* Le diviseur par 4096 est un compteur binaire. Sa dernière sortie donne un signal carré. Ses bits de poids fort, additionnés par des résistances, donnent une dent de scie, riche en harmoniques.

= Filtre en échelle de diodes
== Principe
Le filtre retire les harmoniques aigus. Nous avons choisi l'échelle de diodes, le type de filtre associé au son « acid » de la TB-303. Un transistor monté en diode se comporte, pour un petit signal, comme une résistance commandée par son courant. Le courant total $I$ se partage entre les deux branches, donc $r = 2 V_T \/ I$. Avec les condensateurs, on obtient quatre cellules passe-bas couplées. Un seul courant déplace donc tout le filtre :
$ f_"rés" approx (sqrt(2) I) / (8 pi V_T C) $
Pour $I = "12 µA"$ et $C = "33 nF"$, on trouve environ 800 Hz. La simulation donne 762 Hz.

#fig("echelle.svg", [Le cœur du filtre sous Qucs-S : paire d'entrée (Q1, Q2) et quatre étages de transistors montés en diode. Le schéma complet est en annexe B.], w: 74%)

Une partie de la sortie revient à l'entrée : c'est la *résonance*. Elle crée une bosse à la fréquence de coupure, jusqu'au sifflement quand elle est au maximum. Un convertisseur exponentiel (Q11, Q12) fait doubler la fréquence à chaque volt : c'est la norme « 1 V par octave » des synthétiseurs modulaires.

== Résultats
#fig("filtre.svg", [Réponse du filtre selon la résonance, et précision de la commande. Un demi-ton vaut 100 centièmes.])
#tab((1fr, auto), [Performances du filtre (12 transistors BC547, 2 circuits TL074, alimentation ±12 V).],
  ..th("Vérification", "Résultat"),
  [Pente, coupure à 762 Hz], [20 dB/octave de 2 à 4 kHz, 23 de 4 à 8 kHz],
  [Précision de la commande], [30 centièmes au plus, de 194 Hz à 6 kHz],
  [Dérive en température, commande à 0 V], [−5,6 centièmes par °C],
  [Transistors pris au hasard (30 tirages)], [coupure de 622 à 953 Hz],
  [Transistors triés par paires (30 tirages)], [coupure de 742 à 788 Hz])
#clair[Il faut trier les transistors par paires avant de construire ce filtre. Avec des transistors pris au hasard, la fréquence de coupure varie beaucoup d'un exemplaire à l'autre.]

= Enveloppe et accent
== Principe
L'enveloppe ouvre le filtre au début de chaque note, puis le referme. C'est elle qui produit le « wow » d'une basse acid. Le séquenceur envoie une tension de porte :
+ le front montant de la porte lance la charge du condensateur C1 à travers le réglage _Attaque_ ;
+ quand C1 atteint 7,27 V, une bascule arrête la charge ;
+ C1 se vide à travers le réglage _Décroissance_, jusqu'à 10 % en $t = "2,3" R C$.
Pour une note liée, la porte reste haute et l'enveloppe ne redémarre pas.

L'*accent* raccourcit la décroissance et charge un second condensateur, C2. Entre deux notes rapprochées, C2 n'a pas le temps de se vider : *des accents qui se suivent ouvrent le filtre de plus en plus*.

#fig("enveloppe.svg", [Module d'enveloppe sous Qucs-S : six notes, dont trois accentuées. Le schéma complet est en annexe C.])

== Résultats
#tab((1fr, auto), [Performances du module d'enveloppe.],
  ..th("Vérification", "Résultat"),
  [Attaque la plus courte], [1,2 ms],
  [Décroissance réglée sur 50, 400 et 2 000 ms], [51, 399 et 1 997 ms],
  [Mêmes réglages, note accentuée], [44, 185 et 294 ms],
  [30 tirages (R à 1 %, C à 5 %, régulateur à 4 %), réglage 400 ms], [380 à 417 ms],
  [De 5 à 45 °C (semi-conducteurs seuls)], [aucun changement visible])

Le filtre et l'enveloppe ont ensuite été reliés et simulés ensemble sur une ligne de basse complète, puis comparés au synthétiseur jouable.
#fig("comparaison.svg", [Les circuits simulés et le synthétiseur jouable sur la même ligne de basse. L'écart reste d'environ 1 dB par bande d'octave, de 63 Hz à 8 kHz.])

= Synthétiseur jouable et mixage
Le synthétiseur jouable (« rack ») fonctionne en direct dans un navigateur. Il réunit un arpégiateur, une basse acid et une batterie, avec quatre styles, des gammes et des progressions d'accords. *Il ne simule pas les circuits en direct* : il utilise des équations rapides, réglées pour reproduire les circuits simulés.

Le mixage a été fait à partir de mesures. Chaque instrument a été enregistré seul, puis analysé : niveau sonore (norme ITU-R BS.1770), crêtes, équilibre des fréquences et largeur stéréo.

#fig("mixage.svg", [Style Acid avant et après mixage.])
#tab((1fr, auto, auto), [Style Acid : mesures avant et après mixage.],
  ..th("Grandeur", "Avant", "Après"),
  [Niveau sonore], [−11,3 LUFS], [−14,2 LUFS],
  [Niveau dans l'octave de 2 kHz], [−40 dB], [−29 dB],
  [Facteur de crête (dynamique)], [10,5 dB], [13,8 dB],
  [Image stéréo], [mono], [côtés 22 dB sous le centre])
Les actions principales ont été de refaire les sons de batterie, d'ouvrir les filtres entre 2 et 8 kHz, de couper les graves inutiles, et de baisser brièvement la basse à chaque coup de grosse caisse. Ces mesures décrivent l'équilibre du son. Le choix final reste une affaire d'écoute.

= Méthode et erreurs corrigées
Chaque circuit a suivi les mêmes étapes :
+ calcul des premières valeurs à la main ;
+ simulation par un script Python qui pilote ngspice ;
+ essais avec des composants imparfaits, et en température pour l'oscillateur, le filtre et l'enveloppe ;
+ schéma sous Qucs-S et comparaison avec le script ;
+ report du comportement du filtre et de l'enveloppe dans le synthétiseur jouable.

La simulation a révélé des erreurs qui auraient coûté cher sur un vrai circuit :
#tab((1.25fr, 1fr), [Erreurs trouvées et corrections.],
  ..th("Problème", "Correction"),
  [Le modèle du BFP420 fourni avec Qucs-S contient deux paramètres faux et ignore le boîtier], [Modèle réécrit d'après la fiche technique],
  [La fréquence de l'oscillateur change de 100 MHz selon la précision du calcul], [Tolérance de calcul réduite à $10^(-4)$],
  [La contre-réaction du filtre était inversée : il oscillait à 26 Hz], [Entrées de l'amplificateur échangées],
  [En SPICE, « 1M » signifie 1 mΩ et non 1 MΩ : courant 80 fois trop fort], [Valeur écrite « 1000k »],
  [Une enveloppe de 10 V serait trop proche de la limite d'un TL074 en ±12 V], [Enveloppe ramenée à 8 V])

= Limites et réalisation
Ce travail reste une étude par simulation. Les limites connues sont les suivantes :
- le condensateur C7 de l'amplificateur ne vaut que 0,2 pF. Les pistes d'un vrai circuit peuvent en ajouter autant : l'adaptation de sortie devra être reprise en tenant compte du circuit imprimé ;
- le bruit de phase et l'effet du circuit imprimé n'ont pas été simulés ;
- la dérive en température de l'oscillateur ne tient pas compte de celle de la varicap ;
- la PLL, le mélangeur et le diviseur sont idéaux ;
- le modèle des amplificateurs opérationnels est simplifié et ne contient pas leur bruit propre ;
- la comparaison sonore utilise la courbe de volume du synthétiseur jouable, car le VCA n'est pas encore conçu.

La réalisation peut se faire en trois temps :
+ *partie audio* : filtre et enveloppe sur plaque d'essai, avec un microcontrôleur comme source provisoire ;
+ *partie micro-onde* : l'amplificateur d'abord, sur circuit imprimé, pour comparer les paramètres S mesurés et simulés, puis l'oscillateur ;
+ *assemblage* : PLL, mélangeur et diviseur, avec un blindage entre les deux sources à 2,4 GHz, car elles sont très proches en fréquence et peuvent se perturber.

= Conclusion
Ce projet montre comment les notions du module mènent à un système complet. Le même transistor BFP420 devient un amplificateur stable de 13,9 dB ou un oscillateur accordable autour de 2,4 GHz. L'atténuateur et l'amplificateur divisent par près de 50 l'influence de la charge sur la fréquence, ce qui est nécessaire pour que les notes restent justes.

Le filtre et l'enveloppe, conçus avec des composants courants, reproduisent le son du synthétiseur jouable à environ 1 dB près par octave. Il reste à concevoir le VCA et la distorsion, puis à passer de la simulation à la mesure.

#heading(numbering: none)[Références]
#[#set text(size: 9.2pt)
+ Notes de cours du module _Circuits micro-ondes_, ENSA de Fès.
+ Infineon Technologies, _BFP420_, fiche technique et modèle SPICE.
+ Skyworks Solutions, _SMV1231_, fiche technique des diodes varicap de la série SMV123x.
+ Texas Instruments, _TL074_, fiche technique.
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
