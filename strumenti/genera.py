#!/usr/bin/env python3
"""Genera le pagine HTML del sito a partire dai frammenti in sorgenti/.

Uso:  python3 strumenti/genera.py

Non servono librerie esterne. Le pagine generate stanno nella radice del
repository e in capitoli/, e vanno committate: il sito funziona anche
aprendo direttamente index.html, senza server e senza passaggi di build.
"""
from __future__ import annotations

import html
import math
import re
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
SORGENTI = RADICE / "sorgenti"
VERSIONE = "7"  # da aumentare quando cambiano style.css o storia.js

TITOLO_SITO = "La storia infinita"

# --------------------------------------------------------------------------
# I capitoli. mondi: f = Fantàsia (inchiostro verde), s = la soffitta,
# cioè il mondo degli uomini (inchiostro rosso). Il numero dopo la lettera
# è il peso approssimativo nella barretta dell'indice.
# --------------------------------------------------------------------------
CAPITOLI = [
    ("introduzione", "", "", "Titolare Carlo Corrado Coriandoli, Antiquaria", 0, "s",
     "Bastiano fugge dai compagni, entra in una libreria antiquaria e ruba un libro."),
    ("a", "A", "I", "Fantàsia in pericolo", 1, "f3 s1",
     "Quattro messaggeri si incontrano in un bosco: in ogni regione si apre il Nulla."),
    ("b", "B", "II", "La chiamata di Atreiu", 1, "f3 s1",
     "L'Infanta Imperatrice è malata. Il centauro Cairone affida AURYN a un ragazzo."),
    ("c", "C", "III", "La vecchissima Morla", 1, "f3 s1",
     "Nelle Paludi della Tristezza Atreiu perde Artax e interroga la tartaruga Morla."),
    ("d", "D", "IV", "Ygramul, Le Molte", 1, "f3 s1",
     "Nel Profondo Abisso Atreiu trova Fùcur prigioniero di un mostro fatto di sciame."),
    ("e", "E", "V", "I Bisolitari", 1, "f3 s1",
     "Gli gnomi Enghivuc e Urgula curano i due feriti e spiegano le tre porte."),
    ("f", "F", "VI", "Le tre Porte Magiche", 1, "f3 s1",
     "Le sfingi, lo specchio, la porta senza chiave. Nello specchio Atreiu vede Bastiano."),
    ("g", "G", "VII", "La Voce del Silenzio", 1, "f3 s1",
     "Uyulala rivela il rimedio: un nuovo nome, che solo un figlio d'uomo può dare."),
    ("h", "H", "VIII", "Il Paese della Mala Genìa", 1, "f3 s1",
     "In volo verso i confini, i Giganti del Vento. Atreiu cade e perde AURYN."),
    ("i", "I", "IX", "La città dei fantasmi", 1, "f3 s1",
     "Il lupo mannaro Mork spiega che cos'è il Nulla: le creature di Fantàsia diventano menzogne."),
    ("j", "J", "X", "Il volo verso la Torre d'Avorio", 1, "f3 s1",
     "Fùcur ritrova AURYN e riporta Atreiu, sconfitto, verso il centro di Fantàsia."),
    ("k", "K", "XI", "L'Infanta Imperatrice", 1, "f2 s2",
     "Atreiu crede di aver fallito. L'Infanta sa che il figlio d'uomo sta già leggendo."),
    ("l", "L", "XII", "Il Vecchio della Montagna Vagante", 1, "f2 s2",
     "La storia comincia a ripetersi da capo. Bastiano grida il nuovo nome."),
    ("m", "M", "XIII", "Perelun, il Bosco Notturno", 2, "f4",
     "Da un granello di sabbia, nel buio, Bastiano fa nascere una foresta di luce."),
    ("n", "N", "XIV", "Goab, il Deserto Colorato", 2, "f4",
     "Il bosco diventa deserto: i desideri di Bastiano cominciano a costare."),
    ("o", "O", "XV", "Graogramàn la Morte Multicolore", 2, "f4",
     "Il leone che uccide con lo sguardo spiega il senso della scritta su AURYN."),
    ("p", "P", "XVI", "Amarganta la Città d'Argento", 2, "f4",
     "Il torneo degli eroi, il ritorno di Atreiu e Fùcur, la prima ombra di sospetto."),
    ("q", "Q", "XVII", "Un drago per l'Eroe Inrico", 2, "f4",
     "Per far felice un eroe senza imprese, Bastiano inventa un drago."),
    ("r", "R", "XVIII", "Gli Acharai", 2, "f4",
     "Le creature che piangono argento chiedono di cambiare. Bastiano le accontenta."),
    ("s", "S", "XIX", "I compagni di strada", 2, "f4",
     "Il viaggio con Atreiu e i tre cavalieri. Bastiano non ricorda più da dove viene."),
    ("t", "T", "XX", "La Mano che vede", 2, "f4",
     "Il castello di Horok e la maga Xayide, che sa lusingare."),
    ("u", "U", "XXI", "Il Monastero delle Stelle", 2, "f4",
     "Bastiano diventa sapiente. Atreiu prova a togliergli AURYN, per salvarlo."),
    ("v", "V", "XXII", "La battaglia della Torre d'Avorio", 2, "f4",
     "Bastiano vuole farsi imperatore di Fantàsia e alza la spada contro l'amico."),
    ("w", "W", "XXIII", "La Città degli Imperatori", 2, "f4",
     "La città di chi ha consumato tutti i ricordi. Bastiano capisce il pericolo."),
    ("x", "X", "XXIV", "Donna Aiuola", 2, "f4",
     "Dopo la comunità senza volti, la Casa che Muta: essere amati com'è."),
    ("y", "Y", "XXV", "La Miniera delle Immagini", 2, "f4",
     "Nella miniera del cieco Yor, Bastiano cerca un sogno dimenticato."),
    ("z", "Z", "XXVI", "Le Acque della Vita", 2, "f2 s2",
     "Senza più nome, Bastiano arriva alla fonte. Atreiu parla per lui. Il ritorno a casa."),
]

SEZIONI = [
    ("scene/index.html", "Le scene", "scene"),
    ("personaggi.html", "Personaggi", "personaggi"),
    ("atlante.html", "Fantàsia", "atlante"),
    ("temi.html", "Temi", "temi"),
    ("film-e-libro.html", "Film e libro", "confronto"),
    ("dietro-le-quinte.html", "Dietro le quinte", "quinte"),
    ("eredita.html", "Eredità", "eredita"),
    ("libro.html", "Il libro", "libro"),
]

# --------------------------------------------------------------------------
# Le scene del film (1984). mondi come per i capitoli: s = mondo reale, f = Fantàsia.
# --------------------------------------------------------------------------
SCENE = [
    ("01", "Il sogno e i bulli", "s4",
     "Bastian ha perso la madre. Il padre gli chiede di tenere i piedi per terra; i bulli lo buttano in un cassonetto."),
    ("02", "La libreria di Coreander", "s4",
     "Un vecchio libraio, un libro «non sicuro», e un ragazzo che lo porta via."),
    ("03", "La soffitta", "s3 f1",
     "Bastian salta il compito di matematica, sale in soffitta e apre La storia infinita."),
    ("04", "I messaggeri", "f3 s1",
     "Mordiroccia, Teeny Weeny e il piccolo cavaliere del pipistrello: il Nulla avanza."),
    ("05", "La Torre d'Avorio", "f3 s1",
     "L'Imperatrice Bambina è malata. Cairon affida Auryn a un ragazzo: Atreyu."),
    ("06", "Le Paludi della Tristezza", "f3 s1",
     "Artax si ferma e sprofonda. La scena che una generazione non ha più dimenticato."),
    ("07", "Morla", "f4",
     "La vecchia tartaruga che starnutisce e non si interessa più di niente."),
    ("08", "Falkor, Engywook e Urgl", "f4",
     "Il drago della fortuna salva Atreyu. Due gnomi lo curano e gli spiegano le porte."),
    ("09", "Le porte dell'Oracolo del Sud", "f3 s1",
     "Le sfingi, lo Specchio Magico, l'Oracolo. Nello specchio, Atreyu vede Bastian."),
    ("10", "Il volo e la caduta", "f3 s1",
     "Il Nulla scaraventa Atreyu giù da Falkor. Auryn è perduto, Atreyu è solo."),
    ("11", "Gmork", "f4",
     "Tra le rovine, il lupo spiega che cos'è il Nulla. Poi attacca."),
    ("12", "Alla Torre, tra i frammenti", "f2 s2",
     "Atreyu crede di aver fallito. L'Imperatrice sa che il ragazzo umano li sta guardando."),
    ("13", "Il nome", "s3 f1",
     "Alla finestra della soffitta, nel temporale, Bastian grida il nuovo nome."),
    ("14", "Un granello di sabbia", "f2 s2",
     "Fantàsia rinasce dai desideri di Bastian. E Falkor vola nel mondo reale."),
]


PAGINE = [
    # file, sezione, titolo della pagina, descrizione
    ("personaggi.html", "personaggi", "I personaggi del film",
     "I personaggi della Storia infinita di Wolfgang Petersen (1984): Bastian, Atreyu, Falkor, l'Imperatrice Bambina, Gmork, Morla, con interpreti, doppiatori italiani e nomi del romanzo."),
    ("atlante.html", "atlante", "Atlante di Fantàsia",
     "Una mappa immaginaria di Fantàsia che cambia scena per scena: il viaggio di Atreyu nel film, l'avanzata del Nulla, il granello di sabbia."),
    ("temi.html", "temi", "Temi e simboli",
     "Il Nulla e la perdita dei sogni, Auryn, il lettore che entra nella storia, il lutto di Bastian, il desiderio: i temi della Storia infinita, nel film e nel libro."),
    ("film-e-libro.html", "confronto", "Film e libro",
     "Che cosa cambia tra il film del 1984 e il romanzo di Michael Ende: la metà mancante, i nomi, Gmork, l'Oracolo, il finale, e perché Ende fece causa."),
    ("dietro-le-quinte.html", "quinte", "Dietro le quinte",
     "Come è stato fatto La storia infinita (1984): Wolfgang Petersen, i Bavaria Studios, Falkor e le creature meccaniche, la musica di Doldinger e Moroder, il cast."),
    ("eredita.html", "eredita", "Eredità e culto",
     "Il successo del film, la canzone di Limahl, i seguiti del 1990 e del 1994, Stranger Things, e il culto di una generazione."),
    ("libro.html", "libro", "Il libro di Michael Ende",
     "Il romanzo da cui è tratto il film: i 26 capitoli dalla A alla Z, la seconda parte che il film non racconta, i desideri di Bastiano, l'autore."),
    ("atlante-libro.html", "libro", "Atlante di Fantàsia nel romanzo",
     "Una mappa immaginaria di Fantàsia che cambia capitolo per capitolo: il viaggio di Atreiu, l'avanzata del Nulla, la nuova Fantàsia di Bastiano."),
    ("temi-libro.html", "libro", "Temi e simboli del romanzo",
     "AURYN e «Fa' ciò che vuoi», i due inchiostri, il Nulla e la menzogna, la memoria, il padre nel ghiaccio: i temi del romanzo di Michael Ende."),
    ("personaggi-libro.html", "libro", "I personaggi del romanzo",
     "I personaggi del romanzo di Michael Ende con i nomi della traduzione italiana: Bastiano, Atreiu, Fùcur, l'Infanta Imperatrice, Xayide, il Vecchio della Montagna Vagante."),
    ("desideri.html", "libro", "La via dei desideri",
     "Nel romanzo ogni desiderio di Bastiano in Fantàsia costa un ricordo del mondo degli uomini: i desideri, uno per uno, e i ricordi che si portano via."),
    ("ende.html", "libro", "Michael Ende",
     "La vita di Michael Ende, gli anni italiani a Genzano di Roma, come nacque La storia infinita e la sua prima edizione a due colori."),
]


# --------------------------------------------------------------------------
# Disegni
# --------------------------------------------------------------------------
def _serpente(cx, cy, rx, ry, t0, t1, w0, w1, n=60):
    """Corpo affusolato di un serpente lungo un arco di ellisse (angoli in gradi)."""
    sinistra, destra, centro = [], [], []
    for i in range(n + 1):
        u = i / n
        t = math.radians(t0 + (t1 - t0) * u)
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        # tangente e normale
        dx, dy = -rx * math.sin(t), ry * math.cos(t)
        l = math.hypot(dx, dy)
        nx, ny = -dy / l, dx / l
        w = w0 + (w1 - w0) * (u ** 0.6)
        sinistra.append((x + nx * w / 2, y + ny * w / 2))
        destra.append((x - nx * w / 2, y - ny * w / 2))
        centro.append((x, y))
    punti = sinistra + destra[::-1]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in punti) + "Z"
    linea = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in centro[4:-4])
    # testa: alla fine dell'arco, orientata lungo la tangente
    t = math.radians(t1)
    x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
    dx, dy = -rx * math.sin(t), ry * math.cos(t)
    ang = math.degrees(math.atan2(dy, dx)) * (1 if t1 > t0 else -1)
    if t1 < t0:
        ang = math.degrees(math.atan2(-dy, -dx))
    l = math.hypot(dx, dy)
    ux, uy = (dx / l, dy / l) if t1 > t0 else (-dx / l, -dy / l)
    hx, hy = x + ux * 6, y + uy * 6
    # occhio, verso l'esterno dell'ellisse
    ox, oy = (x - cx) / rx, (y - cy) / ry
    ol = math.hypot(ox, oy)
    ex, ey = hx + ux * 4 + ox / ol * 3.2, hy + uy * 4 + oy / ol * 3.2
    return d, linea, (hx, hy, ang), (ex, ey)


def auryn(classe="emblema auryn", titolo="AURYN: due serpenti che si mordono la coda"):
    cx, cy, rx, ry = 100, 70, 74, 50
    parti = []
    for nome, t0, t1 in (("s1", -72, 96), ("s2", 108, 276)):
        d, linea, (hx, hy, ang), (ex, ey) = _serpente(cx, cy, rx, ry, t0, t1, 2.4, 15)
        parti.append(
            f'<path class="{nome}" d="{d}"/><path class="sq" d="{linea}"/>'
            f'<ellipse class="{nome}" cx="{hx:.1f}" cy="{hy:.1f}" rx="13.5" ry="9" '
            f'transform="rotate({ang:.1f} {hx:.1f} {hy:.1f})"/>'
            f'<circle class="occhio" cx="{ex:.1f}" cy="{ey:.1f}" r="1.8"/>'
        )
    t = f"<title>{titolo}</title>" if titolo else ""
    aria = f'role="img" aria-label="{titolo}"' if titolo else 'aria-hidden="true"'
    return (f'<svg class="{classe}" viewBox="0 0 200 140" {aria}>{t}'
            + "".join(parti) + "</svg>")


CORNICE = (
    '<svg viewBox="0 0 100 100" aria-hidden="true" fill="none" stroke="currentColor">'
    '<rect x="2.5" y="2.5" width="95" height="95" stroke-width="1.6"/>'
    '<rect x="7.5" y="7.5" width="85" height="85" stroke-width="0.7"/>'
    '<g stroke-width="0.8">'
    '<path d="M7.5 22c6-1 10-5 11-11M22 7.5c-1 6-5 10-11 11"/>'
    '<path d="M92.5 22c-6-1-10-5-11-11M78 7.5c1 6 5 10 11 11"/>'
    '<path d="M7.5 78c6 1 10 5 11 11M22 92.5c-1-6-5-10-11-11"/>'
    '<path d="M92.5 78c-6 1-10 5-11 11M78 92.5c1-6 5-10 11-11"/>'
    '<path d="M40 7.5q10 5 20 0M40 92.5q10-5 20 0M7.5 40q5 10 0 20M92.5 40q-5 10 0 20"/>'
    '</g>'
    '<g fill="currentColor" stroke="none">'
    '<circle cx="2.5" cy="2.5" r="2"/><circle cx="97.5" cy="2.5" r="2"/>'
    '<circle cx="2.5" cy="97.5" r="2"/><circle cx="97.5" cy="97.5" r="2"/>'
    '<circle cx="50" cy="5" r="1.2"/><circle cx="50" cy="95" r="1.2"/>'
    '<circle cx="5" cy="50" r="1.2"/><circle cx="95" cy="50" r="1.2"/>'
    '</g></svg>'
)


def capolettera(lettera, classe=""):
    return (f'<div class="capolettera {classe}" aria-hidden="true">{CORNICE}'
            f'<span>{lettera}</span></div>')



# --------------------------------------------------------------------------
# Atlante di Fantàsia
# Capitoli numerati: 0 introduzione, 1 = A … 26 = Z, 27 = tutto il libro.
# chi: a = Atreiu, b = Bastiano, ab = entrambi.
# esiste: da quale capitolo il luogo c'è; dal: quando ci si arriva;
# al: quando sparisce nel Nulla; rinasce: quando riappare nella nuova Fantàsia.
# --------------------------------------------------------------------------
LUOGHI = [
    # id, nome, x, y, chi, esiste, dal, al, rinasce, capitoli, testo
    ("bosco", "Bosco Frusciante", 150, 140, "a", 0, 1, 12, 99, "a",
     "Qui si incontrano i quattro messaggeri, e qui il Nulla si mostra per la prima volta."),
    ("torre", "Torre d'Avorio", 500, 340, "ab", 0, 2, 12, 19, "b j k s v",
     "Il centro di Fantàsia, dimora dell'Infanta, in mezzo a un giardino a labirinto. Nella seconda parte vi si combatte la battaglia tra Bastiano e Atreiu."),
    ("mare-erboso", "Mare Erboso", 120, 410, "a", 0, 2, 12, 99, "b",
     "La prateria dei Pelleverde, il popolo di Atreiu, dove pascolano i bufali di porpora."),
    ("paludi", "Paludi della Tristezza", 240, 570, "a", 0, 3, 12, 99, "c",
     "Chi le attraversa perde la voglia di andare avanti. Qui affonda Artax; qui sorge il Monte Corno, il guscio di Morla."),
    ("abisso", "Profondo Abisso", 440, 615, "a", 0, 4, 12, 99, "d",
     "La gola senza fondo dove Ygramul tende la sua tela e Atreiu trova Fùcur."),
    ("oracolo", "Oracolo Meridionale", 660, 600, "a", 0, 5, 12, 99, "e f g",
     "Le tre porte magiche e la Voce del Silenzio. Vicino vivono i Bisolitari."),
    ("giganti", "Giganti del Vento", 900, 450, "a", 0, 8, 12, 99, "h",
     "Ai margini del mondo, che non ha margini: la tempesta in cui Atreiu perde AURYN."),
    ("fantasmi", "Città dei fantasmi", 870, 220, "a", 0, 9, 12, 99, "h i",
     "Nel Paese della Mala Genìa, circondata dal Nulla: il covo di Mork."),
    ("montagna", "Montagna Vagante", 640, 85, "a", 12, 12, 12, 99, "l",
     "Non sta mai ferma. In cima, il Vecchio scrive tutto ciò che accade."),
    ("perelun", "Perelun, il Bosco Notturno", 330, 200, "b", 13, 13, 99, 99, "m n o",
     "La prima creazione di Bastiano: una foresta di luce nata da un granello di sabbia."),
    ("goab", "Goab e Graogramàn", 230, 300, "b", 14, 14, 99, 99, "n o",
     "Il Deserto Colorato e il suo signore, il leone che muore ogni notte perché il bosco possa vivere."),
    ("tempio", "Tempio delle Mille Porte", 330, 430, "b", 15, 15, 99, 99, "o p",
     "Un labirinto di porte da cui si esce solo seguendo un desiderio."),
    ("amarganta", "Amarganta e il Lago di Muru", 470, 490, "b", 16, 16, 99, 99, "p q r",
     "La città d'argento, il torneo degli eroi, le lacrime degli Acharai."),
    ("horok", "Horok, la Mano che vede", 640, 520, "b", 20, 20, 99, 99, "t",
     "Il castello a forma di mano della maga Xayide."),
    ("monastero", "Monastero delle Stelle", 800, 385, "b", 21, 21, 99, 99, "u",
     "Il rifugio dei monaci sapienti, dove Atreiu tenta di prendere AURYN."),
    ("imperatori", "Città degli Imperatori", 760, 165, "b", 23, 23, 99, 99, "w",
     "Il destino di chi ha speso tutti i ricordi."),
    ("nebbie", "Mare delle Nebbie", 560, 205, "b", 24, 24, 99, 99, "x",
     "Lo attraversano in silenzio gli Yskalnari, che pensano come un solo essere."),
    ("casa", "Casa che Muta", 440, 110, "b", 24, 24, 99, 99, "x",
     "La casa che cambia forma, dove Donna Aiuola accudisce Bastiano."),
    ("minroud", "Minroud", 290, 85, "b", 25, 25, 99, 99, "y",
     "La Miniera delle Immagini, sotto una pianura di neve: i sogni dimenticati degli uomini."),
    ("acque", "Acque della Vita", 85, 265, "b", 26, 26, 99, 99, "z",
     "Al confine di Fantàsia, custodite dai due serpenti di AURYN. Da qui si torna a casa."),
]

VIE = [
    # da, a, chi, capitolo in cui compare, curvatura
    ("torre", "mare-erboso", "atreiu", 2, 50),
    ("mare-erboso", "paludi", "atreiu", 3, -40),
    ("paludi", "abisso", "atreiu", 4, 40),
    ("abisso", "oracolo", "atreiu", 4, -40),
    ("oracolo", "giganti", "atreiu", 8, 50),
    ("giganti", "fantasmi", "atreiu", 9, -60),
    ("fantasmi", "torre", "atreiu", 10, 60),
    ("perelun", "goab", "bastiano", 14, -30),
    ("goab", "tempio", "bastiano", 15, -40),
    ("tempio", "amarganta", "bastiano", 16, 30),
    ("amarganta", "horok", "bastiano", 20, 50),
    ("horok", "monastero", "bastiano", 21, -30),
    ("monastero", "torre", "bastiano", 22, 40),
    ("torre", "imperatori", "bastiano", 23, -60),
    ("imperatori", "nebbie", "bastiano", 24, 30),
    ("nebbie", "casa", "bastiano", 24, -30),
    ("casa", "minroud", "bastiano", 25, 30),
    ("minroud", "acque", "bastiano", 26, -50),
]

MACCHIE_NULLA = [(230, 40, 15, 210), (990, 40, 0, 260), (20, 660, 0, 230),
                 (990, 660, 0, 240), (620, 470, 0, 120), (350, 520, 0, 110),
                 (720, 280, 0, 130), (330, 300, 0, 100), (40, 230, 0, 120),
                 (600, 150, 0, 120)]

STATI_ATLANTE = [
    "Bastiano apre il libro. Fantàsia c'è ancora tutta, ma ha già cominciato a sparire.",
    "Nel Bosco Frusciante i messaggeri si scambiano la notizia: in ogni regione si apre il Nulla.",
    "Dalla Torre d'Avorio, Cairone porta AURYN ad Atreiu, nel Mare Erboso.",
    "Atreiu attraversa le Paludi della Tristezza fino a Morla. Artax non ce la fa.",
    "Nel Profondo Abisso, il morso di Ygramul trasporta Atreiu e Fùcur verso sud.",
    "Ai piedi dell'Oracolo Meridionale, i Bisolitari curano i due feriti.",
    "Le tre porte magiche. Nello specchio, Atreiu vede Bastiano.",
    "Uyulala rivela il rimedio, poi il Nulla inghiotte l'Oracolo.",
    "Ai margini del mondo, i Giganti del Vento. Atreiu cade e perde AURYN.",
    "Nella città dei fantasmi, circondata dal Nulla, Mork spiega che cosa sta succedendo.",
    "Il volo verso il centro. Dall'alto, intere regioni sono sparite.",
    "Alla Torre d'Avorio, l'Infanta aspetta il figlio d'uomo.",
    "Il Vecchio legge la storia da capo. Bastiano grida il nome. Di Fantàsia resta un granello di sabbia.",
    "Dal granello nasce Perelun, il Bosco Notturno. Comincia la nuova Fantàsia.",
    "Il bosco si apre sul deserto di Goab.",
    "Graogramàn: ogni notte il deserto muore e torna il bosco.",
    "Attraverso il Tempio delle Mille Porte, fino ad Amarganta, la città d'argento.",
    "Per l'eroe Inrico, Bastiano inventa il drago Smarg.",
    "Sotto il Lago di Muru, gli Acharai diventano Uzzolini.",
    "La compagnia si mette in viaggio verso la Torre d'Avorio.",
    "Horok, la Mano che vede, e la maga Xayide.",
    "Il Monastero delle Stelle. Atreiu tenta di prendere AURYN.",
    "Battaglia alla Torre d'Avorio. Bastiano ferisce Atreiu.",
    "La Città degli Imperatori, dove finisce chi ha speso tutti i ricordi.",
    "Il Mare delle Nebbie, poi la Casa che Muta di Donna Aiuola.",
    "Minroud, la Miniera delle Immagini, sotto la neve.",
    "Le Acque della Vita, al confine di Fantàsia. Bastiano torna a casa.",
    "Tutto il libro insieme: in verde il viaggio di Atreiu, in rosso quello di Bastiano.",
]

LUOGHI_FILM = [
    # id, nome, x, y, chi, esiste, dal, al, rinasce, scene, testo
    ("bosco", "Il bosco dei messaggeri", 170, 150, "a", 0, 4, 11, 14, "4",
     "Qui, di notte, Mordiroccia, Teeny Weeny e il cavaliere del pipistrello si scambiano la notizia: il Nulla."),
    ("torre", "Torre d'Avorio", 500, 340, "a", 0, 5, 13, 14, "5 12 13 14",
     "Il centro di Fantàsia, un fiore di vetro dove l'Imperatrice Bambina è malata. Da qui Atreyu parte, e qui torna."),
    ("paludi", "Paludi della Tristezza", 210, 520, "a", 0, 6, 11, 14, "6",
     "Chi si lascia prendere dalla tristezza affonda. Qui Artax si ferma e sprofonda."),
    ("morla", "Il guscio di Morla", 330, 615, "a", 0, 7, 11, 14, "7",
     "Una montagna in mezzo alla palude: è la vecchia tartaruga, che non si interessa più di niente."),
    ("engywook", "L'osservatorio di Engywook", 600, 600, "a", 0, 8, 9, 14, "8",
     "La casa dei due gnomi, con il telescopio puntato sulle porte dell'Oracolo."),
    ("oracolo", "Le porte dell'Oracolo del Sud", 800, 520, "a", 0, 9, 9, 14, "9",
     "Le sfingi, lo Specchio Magico, le statue che parlano. Poco dopo, il Nulla arriva anche qui."),
    ("riva", "La riva della caduta", 870, 320, "a", 0, 10, 11, 14, "10",
     "Dove Atreyu si risveglia dopo essere caduto da Falkor, solo e senza Auryn."),
    ("rovine", "Le rovine di Gmork", 790, 150, "a", 0, 11, 11, 14, "11",
     "Rovine circondate dal Nulla, con dipinti che sembrano raccontare il viaggio di Atreyu. Qui aspetta Gmork."),
]

VIE_FILM = [
    # da, a, chi, scena in cui compare, curvatura
    ("torre", "paludi", "atreiu", 6, 50),
    ("paludi", "morla", "atreiu", 7, -30),
    ("morla", "engywook", "atreiu", 8, 40),
    ("engywook", "oracolo", "atreiu", 9, -30),
    ("oracolo", "riva", "atreiu", 10, 40),
    ("riva", "rovine", "atreiu", 11, -30),
    ("rovine", "torre", "atreiu", 12, 60),
]

MACCHIE_FILM = [(230, 40, 15, 210), (990, 40, 0, 260), (20, 660, 0, 230),
                (990, 660, 0, 240), (680, 420, 0, 110), (420, 470, 0, 100),
                (650, 250, 0, 120), (330, 300, 0, 110), (40, 330, 0, 130),
                (450, 120, 0, 130)]

STATI_FILM = [
    "",
    "Il mondo reale. Fantàsia non si vede ancora, ma c'è, intera.",
    "Coreander parla di un libro «non sicuro». Fantàsia aspetta tra le sue pagine.",
    "In soffitta, Bastian apre il libro.",
    "Nel bosco i messaggeri si scambiano la notizia: il Nulla si è aperto ovunque.",
    "Alla Torre d'Avorio, Cairon affida Auryn ad Atreyu.",
    "Le Paludi della Tristezza. Artax non ce la fa.",
    "Morla, nel suo guscio in mezzo alla palude, parla dell'Oracolo del Sud.",
    "Falkor porta Atreyu da Engywook e Urgl, davanti alle porte.",
    "Le sfingi, lo Specchio Magico, l'Oracolo. Il Nulla arriva anche qui.",
    "In volo, il Nulla scaraventa Atreyu giù da Falkor.",
    "Nelle rovine circondate dal Nulla, Gmork aspetta.",
    "Di Fantàsia restano frammenti nel vuoto. Atreyu arriva alla Torre.",
    "Bastian grida il nome. Buio. Resta un granello di sabbia.",
    "Fantàsia rinasce dai desideri di Bastian.",
    "Tutto il film insieme: il viaggio di Atreyu, dalla Torre alla Torre.",
]

MODI_ATLANTE = {
    "libro": dict(luoghi=LUOGHI, vie=VIE, macchie=MACCHIE_NULLA, stati=STATI_ATLANTE,
                  minimo=0, tutto=27, nulla=[1, 12], buio=[12], granello=[12, 13],
                  etichette=list("✦ABCDEFGHIJKLMNOPQRSTUVWXYZ∞"),
                  nomi=["Introduzione"] + [f"Capitolo {l}" for l in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + ["Tutto il libro"],
                  cursore="Sposta il segnalibro: Fantàsia capitolo per capitolo", labirinto=True),
    "film": dict(luoghi=LUOGHI_FILM, vie=VIE_FILM, macchie=MACCHIE_FILM, stati=STATI_FILM,
                 minimo=1, tutto=15, nulla=[4, 12], buio=[13], granello=[13],
                 etichette=[""] + [str(i) for i in range(1, 15)] + ["∞"],
                 nomi=[""] + [f"Scena {i}" for i in range(1, 15)] + ["Tutto il film"],
                 cursore="Scorri la pellicola: Fantàsia scena per scena", labirinto=False),
}


def _curva(x1, y1, x2, y2, k):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    l = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / l * k, my + dx / l * k
    return f"M{x1} {y1} Q{cx:.0f} {cy:.0f} {x2} {y2}"


def atlante(su="", modo="film"):
    import json
    m = MODI_ATLANTE[modo]
    pos = {l[0]: l for l in m["luoghi"]}
    parti = ['<div class="atlante-quadro largo">',
             '<svg class="atlante" viewBox="0 0 1000 680" role="group" aria-label="Mappa immaginaria di Fantàsia">',
             '<defs><filter id="sfuma" x="-50%" y="-50%" width="200%" height="200%">'
             '<feGaussianBlur stdDeviation="9"/></filter></defs>']
    # onde del Mare Erboso e del Mare delle Nebbie, e il labirinto attorno alla Torre
    if m["labirinto"]:
        for i in range(4):
            y = 375 + i * 16
            parti.append(f'<path class="onde" d="M60 {y} q15 -8 30 0 t30 0 t30 0 t30 0"/>')
        for i in range(3):
            y = 185 + i * 15
            parti.append(f'<path class="onde" d="M505 {y} q12 -6 24 0 t24 0 t24 0 t24 0 t24 0"/>')
    else:
        for i in range(3):
            y = 545 + i * 14
            parti.append(f'<path class="onde" d="M150 {y} q12 -6 24 0 t24 0 t24 0 t24 0 t24 0"/>')
    for r in (34, 50, 66):
        parti.append(f'<ellipse class="onde" cx="500" cy="340" rx="{r}" ry="{r * 0.72:.0f}" stroke-dasharray="14 7"/>')
    parti.append('<text x="985" y="660" text-anchor="end" class="cartiglio" '
                 'style="font:italic 18px var(--serif);fill:var(--tenue)">Fantàsia non ha confini</text>')
    for da, a, chi, cap, k in m["vie"]:
        x1, y1 = pos[da][2], pos[da][3]
        x2, y2 = pos[a][2], pos[a][3]
        fine = (12 if chi == "atreiu" else 26) if modo == "libro" else 12
        parti.append(f'<path class="via {chi}" data-cap="{cap}" data-fine="{fine}" d="{_curva(x1, y1, x2, y2, k)}"/>')
    for (id_, nome, x, y, chi, esiste, dal, al, rinasce, caps, testo) in m["luoghi"]:
        destra = x > 760
        tx = x - 14 if destra else x + 14
        anchor = ' text-anchor="end"' if destra else ""
        parti.append(
            f'<g class="tappa {chi}" data-id="luogo-{id_}" data-nome="{html.escape(nome)}" '
            f'data-testo="{html.escape(testo)}" data-esiste="{esiste}" data-dal="{dal}" '
            f'data-al="{al}" data-rinasce="{rinasce}" aria-label="{html.escape(nome)}">'
            f'<circle class="punto" cx="{x}" cy="{y}" r="8"/>'
            f'<text x="{tx}" y="{y + 6}"{anchor}>{html.escape(nome)}</text></g>')
    parti.append('<g class="velo" filter="url(#sfuma)" aria-hidden="true">')
    for x, y, r0, r1 in m["macchie"]:
        parti.append(f'<circle class="macchia" cx="{x}" cy="{y}" r="0" data-r0="{r0}" data-r1="{r1}"/>')
    parti.append('<rect class="buio" x="-40" y="-40" width="1080" height="760" style="opacity:0"/></g>')
    parti.append('<circle class="granello" cx="500" cy="340" r="4" style="opacity:0"/>')
    parti.append('</svg><div class="scheda-luogo" aria-live="polite" hidden></div></div>')
    parti.append('<div class="atlante-comandi" hidden>'
                 f'<label for="cursore-atlante">{m["cursore"]}</label>'
                 f'<input id="cursore-atlante" type="range" min="{m["minimo"]}" max="{m["tutto"]}" step="1" value="{m["tutto"]}">'
                 '<p class="atlante-stato" aria-live="polite"></p></div>')
    parti.append('<script type="application/json" id="dati-atlante">'
                 + json.dumps({k: m[k] for k in ("stati", "tutto", "nulla", "buio", "granello", "etichette", "nomi")},
                            ensure_ascii=False) + "</script>")
    return "\n".join(parti)


def elenco_luoghi(su="", modo="film"):
    m = MODI_ATLANTE[modo]
    righe = ['<ul class="luoghi">']
    for (id_, nome, x, y, chi, esiste, dal, al, rinasce, caps, testo) in m["luoghi"]:
        if modo == "libro":
            chi_txt = {"a": "il viaggio di Atreiu", "b": "il viaggio di Bastiano", "ab": "entrambi i viaggi"}[chi]
            righe.append(f'<li id="luogo-{id_}"><b>{html.escape(nome)}</b> — {html.escape(testo)} '
                         f'<small>({chi_txt})</small> {rimandi(caps, su)}</li>')
        else:
            righe.append(f'<li id="luogo-{id_}"><b>{html.escape(nome)}</b> — {html.escape(testo)} '
                         f'{rimandi_scene(caps, su)}</li>')
    righe.append("</ul>")
    return "\n".join(righe)

# --------------------------------------------------------------------------
# Scheletro delle pagine
# --------------------------------------------------------------------------
ICONE_TEMA = """
    <button type="button" data-tema="light" aria-pressed="false" aria-label="Tema chiaro" title="Tema chiaro"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg></button>
    <button type="button" data-tema="dark" aria-pressed="false" aria-label="Tema scuro" title="Tema scuro"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M20 14.6A8.2 8.2 0 0 1 9.4 4 8.2 8.2 0 1 0 20 14.6z"/></svg></button>
    <button type="button" data-tema="auto" aria-pressed="true" aria-label="Tema come il sistema" title="Come il sistema"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="8.2"/><path d="M12 3.8a8.2 8.2 0 0 1 0 16.4z" fill="currentColor" stroke="none"/></svg></button>"""

FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Cg fill='none' stroke-width='4.5' stroke-linecap='round'%3E"
    "%3Cpath d='M16 4.5a11.5 9 0 0 1 0 23' stroke='%239c2a23'/%3E"
    "%3Cpath d='M16 27.5a11.5 9 0 0 1 0-23' stroke='%231b6a5e'/%3E%3C/g%3E%3C/svg%3E"
)


def pagina(*, percorso: str, titolo: str, descrizione: str, corpo: str, sezione: str = "", base: str = "") -> str:
    profondita = percorso.count("/")
    su = "../" * profondita
    voci = []
    for href, etichetta, chiave in SEZIONI:
        corrente = ' aria-current="true"' if chiave == sezione else ""
        voci.append(f'      <li><a href="{su}{href}"{corrente}>{etichetta}</a></li>')
    titolo_completo = titolo if titolo == TITOLO_SITO else f"{titolo} — {TITOLO_SITO}"
    mini = auryn("auryn", "")
    base = f'\n<base href="{base}">' if base else ""
    return f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">{base}
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f4efe3" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111816" media="(prefers-color-scheme: dark)">
<title>{html.escape(titolo_completo)}</title>
<meta name="description" content="{html.escape(descrizione)}">
<meta property="og:title" content="{html.escape(titolo_completo)}">
<meta property="og:description" content="{html.escape(descrizione)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="it_IT">
<link rel="icon" href="{FAVICON}">
<script>try{{var t=localStorage.getItem("tema");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="preload" href="{su}assets/fonts/alegreya-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{su}assets/style.css?v={VERSIONE}">
</head>
<body>
<a class="salta" href="#testo">Vai al testo</a>
<header class="testata" id="inizio">
  <a class="marchio" href="{su}index.html">{mini}<span>La storia infinita</span></a>
  <div class="tema" role="group" aria-label="Tema" hidden>{ICONE_TEMA}
  </div>
  <nav aria-label="Sezioni del sito">
    <ul>
{chr(10).join(voci)}
    </ul>
  </nav>
</header>

<main id="testo">
{corpo}
</main>

<footer class="piede">
  <p class="formula">Ma questa è un'altra storia, e si dovrà raccontare un'altra volta.</p>
  <p>Guida in italiano alla <cite>Storia infinita</cite>, il film di Wolfgang Petersen (1984), e al romanzo di Michael Ende da cui è tratto (1979).</p>
  <p>Testi e disegni originali di questo sito, che non riproduce immagini del film. Le brevi citazioni sono riportate a scopo di commento.</p>
  <p><a href="#inizio">Torna all'inizio della pagina</a></p>
</footer>
<script src="{su}assets/storia.js?v={VERSIONE}" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Componenti
# --------------------------------------------------------------------------
def href_capitolo(slug, su=""):
    return f"{su}capitoli/{slug}.html"


def inchiostri(mondi):
    pezzi = []
    for parte in mondi.split():
        tipo, peso = parte[0], parte[1:] or "1"
        pezzi.append(f'<i class="{tipo}" style="--q:{peso}"></i>')
    return f'<span class="inchiostri" aria-hidden="true">{"".join(pezzi)}</span>'


def descrivi_mondi(mondi):
    tipi = {p[0] for p in mondi.split()}
    if tipi == {"s"}:
        return "nel mondo degli uomini"
    if tipi == {"f"}:
        return "in Fantàsia"
    return "in Fantàsia e nella soffitta"


def griglia_alfabeto(su=""):
    righe = ['<ol class="alfabeto">']
    for slug, lettera, romano, titolo, parte, mondi, _ in CAPITOLI:
        if slug == "introduzione":
            righe.append(
                f'  <li class="intro"><a href="{href_capitolo(slug, su)}">'
                f'<span class="lettera" aria-hidden="true">✦</span>'
                f'<span class="num">Introduzione</span>'
                f'<span class="titolo">La porta a vetri</span>'
                f'{inchiostri(mondi)}<span class="sr"> — {descrivi_mondi(mondi)}</span></a></li>')
            continue
        righe.append(
            f'  <li class="p{parte}"><a href="{href_capitolo(slug, su)}">'
            f'<span class="lettera" aria-hidden="true">{lettera}</span>'
            f'<span class="num">Capitolo {romano} · {lettera}</span>'
            f'<span class="titolo">{html.escape(titolo)}</span>'
            f'{inchiostri(mondi)}<span class="sr"> — {descrivi_mondi(mondi)}</span></a></li>')
    righe.append("</ol>")
    righe.append('<p class="legenda"><span class="l-s">inchiostro rosso: il mondo degli uomini</span>'
                 '<span class="l-f">inchiostro verde: Fantàsia</span></p>')
    return "\n".join(righe)


def striscia(corrente):
    voci = []
    for slug, lettera, romano, titolo, parte, _, _ in CAPITOLI:
        att = ' aria-current="page"' if slug == corrente else ""
        if slug == "introduzione":
            voci.append(f'<li><a class="intro" href="introduzione.html"{att} title="Introduzione">'
                        f'<span aria-hidden="true">✦</span><span class="sr">Introduzione</span></a></li>')
        else:
            voci.append(f'<li><a class="p{parte}" href="{slug}.html"{att} '
                        f'title="{romano}. {html.escape(titolo)}">'
                        f'<span aria-hidden="true">{lettera}</span>'
                        f'<span class="sr">Capitolo {romano}: {html.escape(titolo)}</span></a></li>')
    return '<nav aria-label="Capitoli"><ol class="striscia">' + "".join(voci) + "</ol></nav>"


def rimandi(lettere, su=""):
    """{{CAP:0 a b}} diventa una riga di collegamenti ai capitoli (0 = introduzione)."""
    per_slug = {c[0]: c for c in CAPITOLI}
    link = []
    for l in lettere.split():
        slug = "introduzione" if l == "0" else l
        c = per_slug[slug]
        if slug == "introduzione":
            link.append(f'<a href="{su}capitoli/introduzione.html" title="Introduzione">✦</a>')
        else:
            link.append(f'<a href="{su}capitoli/{slug}.html" title="Capitolo {c[2]}: {html.escape(c[3])}">{c[1]}</a>')
    return '<span class="cap">Capitoli: ' + " ".join(link) + "</span>"


def rimandi_scene(numeri, su=""):
    """{{SCENA:1 4 9}} diventa una riga di collegamenti alle scene del film."""
    per_num = {int(sc[0]): sc for sc in SCENE}
    link = []
    for n in numeri.split():
        sc = per_num[int(n)]
        link.append(f'<a href="{su}scene/{sc[0]}.html" title="Scena {int(n)}: {html.escape(sc[1])}">{int(n)}</a>')
    return '<span class="cap scn">Scene: ' + " ".join(link) + "</span>"


def sostituisci(testo, su=""):
    testo = testo.replace("{{ALFABETO}}", griglia_alfabeto(su))
    testo = testo.replace("{{SCENE}}", griglia_scene(su))
    testo = testo.replace("{{AURYN}}", auryn())
    testo = testo.replace("{{ATLANTE}}", atlante(su, "film"))
    testo = testo.replace("{{LUOGHI}}", elenco_luoghi(su, "film"))
    testo = testo.replace("{{ATLANTE-LIBRO}}", atlante(su, "libro"))
    testo = testo.replace("{{LUOGHI-LIBRO}}", elenco_luoghi(su, "libro"))
    testo = testo.replace("{{SU}}", su)
    testo = re.sub(r"\{\{CAP:([0a-z ]+)\}\}", lambda m: rimandi(m.group(1), su), testo)
    testo = re.sub(r"\{\{SCENA:([0-9 ]+)\}\}", lambda m: rimandi_scene(m.group(1), su), testo)
    testo = re.sub(r"\{\{CAPOLETTERA:(\w)(?::(\w+))?\}\}",
                   lambda m: capolettera(m.group(1), m.group(2) or ""), testo)
    return testo


def leggi(rel):
    return (SORGENTI / rel).read_text(encoding="utf-8").strip()


def scrivi(rel, contenuto):
    p = RADICE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(contenuto, encoding="utf-8")
    return rel


# --------------------------------------------------------------------------
def genera_capitoli():
    fatti = []
    for i, (slug, lettera, romano, titolo, parte, mondi, riga) in enumerate(CAPITOLI):
        frammento = sostituisci(leggi(f"capitoli/{slug}.html"), "../")
        if slug == "introduzione":
            testa = (
                f'<div class="intestazione">{capolettera("✦", "rosso")}<div>'
                f'<p class="occhiello">Introduzione · nella libreria antiquaria</p>'
                f'<h1>La porta a vetri</h1></div></div>'
                f'<p class="occhiello" style="margin-top:.8rem">Nel romanzo il titolo è la scritta sul vetro, '
                f'vista da dentro: <span style="display:inline-block;transform:scaleX(-1)">'
                f'{html.escape(titolo)}</span></p>')
            h1 = "Introduzione: la porta a vetri"
        else:
            classe = "rosso" if mondi.startswith("s") else ""
            testa = (
                f'<div class="intestazione">{capolettera(lettera, classe)}<div>'
                f'<p class="occhiello">Capitolo {romano} · lettera {lettera} · parte {"prima" if parte == 1 else "seconda"}</p>'
                f'<h1>{html.escape(titolo)}</h1></div></div>')
            h1 = f"Capitolo {romano}: {titolo}"
        due_mondi = len({p[0] for p in mondi.split()}) > 1
        filtro = ""
        if due_mondi:
            filtro = ('<div class="filtro-mondi" role="group" aria-label="Evidenzia un mondo" hidden>'
                      '<span>Evidenzia:</span>'
                      '<button type="button" data-mondo="entrambi" aria-pressed="true">entrambi i mondi</button>'
                      '<button type="button" data-mondo="fantasia" aria-pressed="false">solo Fantàsia</button>'
                      '<button type="button" data-mondo="soffitta" aria-pressed="false">solo la soffitta</button>'
                      '</div>')
        # avanti e indietro: dopo la Z la storia ricomincia
        prec = CAPITOLI[i - 1] if i > 0 else None
        succ = CAPITOLI[i + 1] if i + 1 < len(CAPITOLI) else CAPITOLI[0]

        def etichetta(c):
            return "Introduzione" if c[0] == "introduzione" else f"Capitolo {c[2]} · {c[1]}"

        if prec:
            a_prec = f'<a href="{prec[0]}.html"><small>← {etichetta(prec)}</small><span>{html.escape(prec[3] if prec[0] != "introduzione" else "La porta a vetri")}</span></a>'
        else:
            a_prec = '<a href="index.html"><small>← Indice</small><span>Tutti i capitoli</span></a>'
        if i + 1 < len(CAPITOLI):
            a_succ = f'<a class="succ" href="{succ[0]}.html"><small>{etichetta(succ)} →</small><span>{html.escape(succ[3])}</span></a>'
        else:
            a_succ = ('<a class="succ ricomincia" href="introduzione.html"><small>Da capo →</small>'
                      '<span>La storia ricomincia dalla porta a vetri</span></a>')
        corpo = f"""  {striscia(slug)}
  <article class="capitolo">
    {testa}
    <p class="sommario">{html.escape(riga)}</p>
    {filtro}
{frammento}
  </article>
  <nav class="avanti-indietro" aria-label="Capitolo precedente e successivo">
    {a_prec}
    {a_succ}
  </nav>"""
        desc = f"{h1}. {riga} Riassunto e analisi del capitolo della Storia infinita di Michael Ende."
        fatti.append(scrivi(f"capitoli/{slug}.html", pagina(
            percorso=f"capitoli/{slug}.html", titolo=h1, descrizione=desc,
            corpo=corpo, sezione="libro")))
    return fatti


def genera_indice_capitoli():
    righe = []
    for slug, lettera, romano, titolo, parte, mondi, riga in CAPITOLI:
        if slug == "introduzione":
            etichetta = "Introduzione"
        else:
            etichetta = f"{romano} · {lettera}"
        if slug == "m":
            righe.append('</ul><p class="parte">Seconda parte · Bastiano in Fantàsia</p><ul class="indice">')
        righe.append(f'<li><a href="{slug}.html">{etichetta} — {html.escape(titolo)}</a>'
                     f'<p>{html.escape(riga)}</p></li>')
    corpo = f"""  <h1>I capitoli</h1>
  <p class="sommario">Ventisei capitoli, uno per lettera, dalla A alla Z, più un'introduzione.
  L'alfabeto è il primo segreto della costruzione del libro: la storia «infinita»
  ha un ordine preciso e un'ultima lettera.</p>
  <div class="largo">{griglia_alfabeto("../")}</div>
  <h2>In una riga</h2>
  <p class="parte">Prima parte · La Grande Ricerca di Atreiu</p>
  <ul class="indice">
{chr(10).join(righe)}
  </ul>
  <p class="nota">Nell'edizione originale tedesca ogni capitolo comincia con una grande iniziale
  miniata e le iniziali, lette in fila, compongono l'alfabeto. Qui le lettere sono disegnate
  in caratteri gotici e incorniciate, in omaggio a quella pagina.</p>"""
    return scrivi("capitoli/index.html", pagina(
        percorso="capitoli/index.html", titolo="I capitoli",
        descrizione="I ventisei capitoli della Storia infinita di Michael Ende, dalla A alla Z: riassunto e analisi di ognuno.",
        corpo=corpo, sezione="libro"))


def genera_pagine():
    fatti = []
    for nome, sezione, titolo, descrizione in PAGINE:
        if not (SORGENTI / "pagine" / nome).exists():
            print(f"  (manca ancora sorgenti/pagine/{nome})")
            continue
        corpo = sostituisci(leggi(f"pagine/{nome}"))
        fatti.append(scrivi(nome, pagina(percorso=nome, titolo=titolo, descrizione=descrizione,
                                         corpo=corpo, sezione=sezione)))
    corpo = sostituisci(leggi("pagine/index.html"))
    fatti.append(scrivi("index.html", pagina(
        percorso="index.html", titolo=TITOLO_SITO,
        descrizione="Una guida in italiano alla Storia infinita, il film di Wolfgang Petersen (1984) dal romanzo di Michael Ende: le scene, i personaggi, Fantàsia, i temi, il confronto con il libro, il dietro le quinte.",
        corpo=corpo)))
    corpo = sostituisci(leggi("pagine/404.html"))
    pagina404 = pagina(percorso="404.html", titolo="Pagina inghiottita dal Nulla",
                       descrizione="Questa pagina non esiste più.", corpo=corpo,
                       base="/storia.infinita/")
    # GitHub Pages serve la 404 a qualsiasi profondità: <base> fissa la radice del sito
    fatti.append(scrivi("404.html", pagina404))
    return fatti


# --------------------------------------------------------------------------
# Le scene del film
# --------------------------------------------------------------------------
def fotogramma(numero, classe=""):
    fori = "".join(f'<rect x="{6 + i * 16}" y="4" width="8" height="6" rx="1.5"/>'
                   f'<rect x="{6 + i * 16}" y="90" width="8" height="6" rx="1.5"/>' for i in range(6))
    return (f'<div class="fotogramma {classe}" aria-hidden="true">'
            f'<svg viewBox="0 0 100 100"><rect x="1" y="1" width="98" height="98" rx="4" class="pellicola"/>'
            f'<g class="fori">{fori}</g><rect x="8" y="16" width="84" height="68" rx="2" class="quadro"/></svg>'
            f'<span>{int(numero)}</span></div>')


def pellicola(corrente, su=""):
    voci = []
    for slug, titolo, mondi, _ in SCENE:
        att = ' aria-current="page"' if slug == corrente else ""
        tipo = "s" if mondi.startswith("s") else "f"
        voci.append(f'<li><a class="{tipo}" href="{su}scene/{slug}.html"{att} title="Scena {int(slug)}: {html.escape(titolo)}">'
                    f'<span aria-hidden="true">{int(slug)}</span><span class="sr">Scena {int(slug)}: {html.escape(titolo)}</span></a></li>')
    return '<nav aria-label="Scene"><ol class="striscia pellicola-nav">' + "".join(voci) + "</ol></nav>"


def griglia_scene(su=""):
    righe = ['<ol class="scene-griglia">']
    for slug, titolo, mondi, riga in SCENE:
        righe.append(f'<li><a href="{su}scene/{slug}.html"><span class="n">{int(slug)}</span>'
                     f'<span class="titolo">{html.escape(titolo)}</span>'
                     f'<span class="riga">{html.escape(riga)}</span>{inchiostri(mondi)}'
                     f'<span class="sr"> — {descrivi_mondi(mondi).replace("soffitta", "mondo reale").replace("degli uomini", "reale")}</span></a></li>')
    righe.append("</ol>")
    righe.append('<p class="legenda"><span class="l-s">rosso: il mondo reale</span>'
                 '<span class="l-f">verde: Fantàsia</span></p>')
    return "\n".join(righe)


def genera_scene():
    fatti = []
    for i, (slug, titolo, mondi, riga) in enumerate(SCENE):
        frammento = sostituisci(leggi(f"scene/{slug}.html"), "../")
        classe = "rosso" if mondi.startswith("s") else ""
        due = len({p[0] for p in mondi.split()}) > 1
        filtro = ""
        if due:
            filtro = ('<div class="filtro-mondi" role="group" aria-label="Evidenzia un mondo" hidden>'
                      '<span>Evidenzia:</span>'
                      '<button type="button" data-mondo="entrambi" aria-pressed="true">entrambi i mondi</button>'
                      '<button type="button" data-mondo="fantasia" aria-pressed="false">solo Fantàsia</button>'
                      '<button type="button" data-mondo="soffitta" aria-pressed="false">solo il mondo reale</button>'
                      '</div>')
        if i > 0:
            p = SCENE[i - 1]
            a_prec = f'<a href="{p[0]}.html"><small>← Scena {int(p[0])}</small><span>{html.escape(p[1])}</span></a>'
        else:
            a_prec = '<a href="index.html"><small>← Tutte le scene</small><span>Il film in quattordici scene</span></a>'
        if i + 1 < len(SCENE):
            n = SCENE[i + 1]
            a_succ = f'<a class="succ" href="{n[0]}.html"><small>Scena {int(n[0])} →</small><span>{html.escape(n[1])}</span></a>'
        else:
            a_succ = ('<a class="succ" href="../film-e-libro.html"><small>E dopo? →</small>'
                      '<span>La metà che il film non racconta</span></a>')
        corpo = f"""  {pellicola(slug, "../")}
  <article class="capitolo scena">
    <div class="intestazione">{fotogramma(slug, classe)}<div>
      <p class="occhiello">Scena {int(slug)} di {len(SCENE)} · il film del 1984</p>
      <h1>{html.escape(titolo)}</h1></div></div>
    <p class="sommario">{html.escape(riga)}</p>
    {filtro}
{frammento}
  </article>
  <nav class="avanti-indietro" aria-label="Scena precedente e successiva">
    {a_prec}
    {a_succ}
  </nav>"""
        desc = f"Scena {int(slug)}: {titolo}. {riga} La storia infinita, il film di Wolfgang Petersen (1984), scena per scena."
        fatti.append(scrivi(f"scene/{slug}.html", pagina(
            percorso=f"scene/{slug}.html", titolo=f"Scena {int(slug)}: {titolo}",
            descrizione=desc, corpo=corpo, sezione="scene")))
    corpo = f"""  <h1>Il film, scena per scena</h1>
  <p class="sommario">Novantaquattro minuti, quattordici momenti. Il racconto segue il montaggio del
  film: Bastian nella soffitta in rosso, Fantàsia in verde, come i due inchiostri del romanzo.</p>
  <div class="largo">{griglia_scene("../")}</div>
  <p class="nota">Le scene sono raggruppate per comodità di lettura e non corrispondono ai capitoli del
  libro né a una suddivisione ufficiale del film. I nomi sono quelli dell'edizione italiana del film,
  che a differenza della traduzione del romanzo mantenne quasi sempre i nomi originali.</p>"""
    fatti.append(scrivi("scene/index.html", pagina(
        percorso="scene/index.html", titolo="Il film, scena per scena",
        descrizione="La storia infinita (1984) di Wolfgang Petersen raccontata in quattordici scene: riassunto, analisi, differenze con il libro.",
        corpo=corpo, sezione="scene")))
    return fatti


if __name__ == "__main__":
    tutti = genera_scene() + genera_capitoli() + [genera_indice_capitoli()] + genera_pagine()
    print(f"{len(tutti)} pagine generate")
