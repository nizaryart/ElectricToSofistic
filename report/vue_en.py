"""English texts of the first-glance pictures, for the README. Used by: figure_vue.py en"""
EN = {
"micro-\ncontrôleur": "micro-\ncontroller", "2,4 GHz": "2.4 GHz", "2,4 GHz fixe": "fixed 2.4 GHz", "quartz": "quartz", "filtre": "filter", "arpège": "arpeggio", "basse": "bass", "nappe": "pad", "batterie": "drums", "sortie": "output",
"paire\nd'entrée": "input\npair", "résonance": "resonance", "du filtre": "from filter", "vers la distorsion": "to distortion", "commande : note, accent": "control: note, accent", "début de note": "note starts", "ouverture du filtre": "filter opening",
"trémolo": "tremolo", "hauteur": "pitch", "largeur": "width", "de l'impulsion": "of the pulse",
"Oscillateur à 2,4 GHz": "2.4 GHz oscillator", "Résistance négative : l'oscillation démarre seule": "Negative resistance: it starts by itself",
"Mélangeur et diviseur": "Mixer and divider", "Note = (fréquence − 2,4 GHz) ÷ 4096": "Note = (frequency − 2.4 GHz) ÷ 4096", "2,4018 GHz": "2.4018 GHz", "1,8 MHz": "1.8 MHz",
"Filtre en échelle de diodes": "Diode ladder filter", "Un seul courant déplace toute la coupure": "One current moves the whole cutoff", "Beaucoup de résonance : le son « acid »": "A lot of resonance: the acid sound",
"Distorsion": "Distortion", "Un côté est écrêté plus tôt que l'autre": "One side clips earlier than the other",
"Nappe : six notes": "Pad: six notes", "Une seule source (générateur à concevoir)": "One source (generator to design)",
"Tampon : deux cellules": "Buffer: two cells", "Presque sans perte à l'aller, fermé au retour": "Open forwards, closed backwards", "atténuateur": "attenuator", "amplificateur\nadapté à 50 Ω": "amplifier\nmatched to 50 Ω",
"Volume (VCA)": "Volume (VCA)", "Le gain suit un courant de commande": "The gain follows a control current",
"Boucle à verrouillage (PLL)": "Phase-locked loop (PLL)", "L'oscillateur est comparé sans cesse au quartz": "Always compared with the quartz", "compare\nles phases": "compares\nphases", "N choisit la note": "N sets the note",
"Séquenceur et arpège": "Sequencer and arpeggio", "Chaque note devient un nombre N": "Every note becomes a number N", "pas joués": "steps played", "N, vers la PLL": "N, to the PLL", "début et fin,\nvers l'enveloppe": "start and end,\nto the envelope",
"Enveloppe": "Envelope", "Le condensateur se vide : t = 2,3 RC": "The capacitor empties: t = 2.3 RC",
"Oscillateur lent (LFO)": "Slow oscillator (LFO)", "De 0,03 à 20 Hz : il fait bouger le son": "0.03 to 20 Hz: it moves the sound",
"Comment lire cette page": "How to read this picture",
"Les numéros suivent le trajet d'une note :\n1 choisir la note   2 régler la fréquence\n3 osciller   4 protéger   5 ramener au son\n6 et 7 former le timbre   8 doser   9 colorer\n10 fait bouger le son   11 joue les accords": "The numbers follow one note:\n1 choose the note   2 set the frequency\n3 oscillate   4 protect   5 come down to sound\n6 and 7 shape the tone   8 volume   9 colour\n10 moves the sound   11 plays the chords",
"Partie à 2,4 GHz, cœur du projet": "2.4 GHz part, heart of the project", "Partie audio": "Audio part", "Partie numérique": "Digital part", "Pas de circuit : batterie, écho, réverbération": "No circuit: drums, echo, reverb",
"PLL et oscillateur": "PLL and oscillator", "Même circuit que pour l'arpège": "Same circuit as the arpeggio", "2,398225 GHz": "2.398225 GHz",
"Diviseur et formes d'onde": "Divider and waveforms", "Les bits du compteur dessinent l'onde": "The counter's bits draw the wave", "0,225 MHz": "0.225 MHz", "compteur\n÷ 4096": "counter\n÷ 4096", "dent de scie": "sawtooth", "carré": "square", "sous-octave": "sub-octave",
"Tampon : éviter l'accrochage": "Buffer: no injection lock", "Sans la seconde cellule, la note se perd": "Without the second cell, the note is lost", "note : + 225 kHz": "note: + 225 kHz", "référence": "reference", "1 cellule": "1 cell", "2,398 GHz": "2.398 GHz", "1 cellule : ± 560 kHz      2 cellules : ± 8 kHz": "1 cell: ± 560 kHz      2 cells: ± 8 kHz",
"Notes, accents, glissés": "Notes, accents, slides", "Trois informations pour chaque pas": "Three facts for each step", "glissé": "slide", "N : la PLL": "N: the PLL", "enveloppe": "envelope",
"Une référence pour elle seule": "A reference of its own", "Basse et arpège ne se croisent jamais": "Bass and arpeggio never cross", "2,398": "2.398", "2,400 GHz": "2.400 GHz", "fréquence des oscillateurs": "frequency of the oscillators",
"Glissement entre deux notes": "Slide between two notes", "La PLL suit une suite de petits sauts": "The PLL follows many small hops", "fréquence": "frequency", "temps": "time", "N est réécrit\ntoutes les\n50 µs": "N is written\nagain every\n50 µs",
"Accent": "Accent", "Des accents rapprochés ouvrent plus le filtre": "Close accents open the filter more", "trois accents de suite": "three accents in a row",
"à concevoir": "to design", "De 2,4 GHz à une note": "From 2.4 GHz to a note", "Des divisions entières, sans PLL par note": "Whole-number division, no PLL per note", "÷ 20 408": "÷ 20,408", "196 Hz (sol)": "196 Hz (G)", "Les 4 notes de l'image :": "The 4 notes of the picture:", "n = 32 396   27 242   22 908   20 408": "n = 32,396   27,242   22,908   20,408",
"Générateur de notes": "Note generator", "Ce bloc, répété pour chacune des 6 notes": "This block, once for each of the 6 notes", "scie": "saw", "scie désaccordée": "detuned saw", "sortie\n1 bit + RC": "1-bit out\n+ RC",
"Un filtre pour six notes": "One filter for six notes", "Accord complet : passage à vérifier": "Full chord: still to be checked", "Ensemble": "Ensemble", "Circuit du commerce : trois lignes à retard": "Off-the-shelf circuit: three delay lines", "retard": "delay", "son large,\nen stéréo": "wide,\nstereo sound",
"Six voix": "Six voices", "Le circuit en joue 6, l'interface jusqu'à 14": "6 in the circuit, up to 14 in the rack", "4 notes tenues": "4 notes held", "2 notes de\nl'accord précédent\nqui s'éteignent": "2 notes of the\nchord before,\nfading out",
"Séquence de la nappe": "Pad sequence", "Tenir ou relancer l'accord à chaque pas": "Hold or restart the chord at each step", "jouer, tenir, éteindre": "play, hold, fade", "les n": "the n", "volumes": "volumes",
"Mélange final": "Final mix", "Circuit du commerce": "Off-the-shelf circuit", "Une source partagée": "A shared source", "La nappe n'ajoute aucun oscillateur": "The pad adds no oscillator", "PLL fixe\n2,4 GHz": "fixed PLL\n2.4 GHz", "mélangeur de l'arpège": "mixer of the arpeggio", "÷ 600, vers la nappe": "÷ 600, to the pad",
"Accord dans la gamme": "Chord in the key", "Toujours juste : 7 notes possibles": "Always in tune: 7 possible notes", "la": "A", "si": "B", "do": "C", "ré": "D", "mi": "E", "fa": "F", "sol": "G", "accord de sol, avec la 7e": "G chord, with the 7th", "4 nombres n": "4 numbers n", "les voix bougent le moins possible": "the voices move as little as possible",
"Six volumes": "Six volumes", "Une commande numérique, un son analogique": "Digital control, analog sound", "courant de\ncommande": "control\ncurrent", "une note": "one note",
"Où en est la nappe": "State of the pad", "Conçu et simulé": "Designed and simulated", "les six volumes (6)": "the six volumes (6)", "Déjà conçu pour les autres voix": "Already designed for the other voices", "la source (3) et le filtre (7)": "the source (3) and the filter (7)", "À concevoir": "To design", "le générateur de notes (5)": "the note generator (5)", "Circuits du commerce": "Off-the-shelf circuits", "l'ensemble (8) et le mélange (9)": "the ensemble (8) and the mix (9)",
}
SAME = {"wobble", "vibrato", "volume", "accent", "note", "gain", "Vtune", "LM13700", "BFP420", "440 Hz", "PLL", "VCO", "I", "C", "R", "D1", "C1", "L1", "C2", "Re", "4 MHz", "N = 599 + 2225/4000", "6\nnotes"}
def en(m):
    if m in EN: return EN[m]
    if m in SAME or m.startswith("ch. ") or not any(ch.isalpha() for ch in m.replace("Ω", "")) or m.startswith("÷ "): return m
    raise SystemExit(f"no English text for: {m!r}")
