# La storia infinita

Una guida in italiano alla *Storia infinita*, il film di Wolfgang Petersen del 1984
(*The NeverEnding Story*), con una sezione dedicata al romanzo di Michael Ende da cui è tratto
(*Die unendliche Geschichte*, 1979): le quattordici scene del film, i personaggi con interpreti
e voci italiane, un atlante di Fantàsia scena per scena, i temi, il set, le differenze con il
libro, e per il romanzo i ventisei capitoli dalla A alla Z.

Come la prima edizione del romanzo, il sito è «stampato» con due inchiostri: **rosso** per il
mondo reale (la soffitta di Bastian), **verde acqua** per Fantàsia.

## Che cosa c'è

Il film:

- `index.html`: la prima pagina, con AURYN e le scene
- `scene/`: le quattordici scene, ognuna con un riquadro «Nel libro»; in ogni scena si può
  evidenziare un mondo solo
- `personaggi.html`: schede con interpreti, voci italiane, nomi del romanzo, ricerca e filtri
- `atlante.html`: mappa immaginaria con un cursore scena per scena (il Nulla avanza, alla
  scena 13 resta un granello di sabbia, alla 14 Fantàsia rinasce)
- `temi.html`, `film-e-libro.html`, `dietro-le-quinte.html`, `eredita.html`
- `404.html`: la pagina inghiottita dal Nulla

Il libro (`libro.html` e le pagine collegate):

- `capitoli/`: introduzione e capitoli A–Z, con riassunto, analisi e domande per discutere
- `personaggi-libro.html`, `atlante-libro.html`, `temi-libro.html`
- `desideri.html`: i desideri di Bastiano e i ricordi che costano
- `ende.html`: l'autore

## Come è fatto

Solo HTML, CSS e un piccolo script facoltativo (`assets/storia.js`): senza JavaScript il sito
resta completo e leggibile. Nessun framework, nessuna risorsa esterna. I caratteri, tutti con
licenza SIL OFL, sono inclusi in `assets/fonts/`: Alegreya e Alegreya SC per il testo,
UnifrakturMaguntia per le capilettera. Tema chiaro, scuro o come il sistema.

Le pagine sono generate da `strumenti/genera.py` (Python 3, nessuna dipendenza) a partire dai
frammenti in `sorgenti/`: le scene del film in `sorgenti/scene/`, i capitoli del libro in
`sorgenti/capitoli/`, le altre pagine in `sorgenti/pagine/`. Testata, navigazione, pellicola delle scene, alfabeto, capilettera, AURYN e atlanti sono costruiti
dallo script. Dopo una modifica:

```sh
python3 strumenti/genera.py
```

e si committano anche le pagine generate. Se `style.css` o `storia.js` cambiano, aumentare
`VERSIONE` in `genera.py` per aggiornare la cache dei browser.

## Vederlo in locale

```sh
python3 -m http.server 8000
```

poi apri <http://localhost:8000>. Funziona anche aprendo direttamente `index.html`.

## Pubblicazione

Il workflow `.github/workflows/pages.yml` controlla che le pagine siano aggiornate e pubblica il
sito su GitHub Pages a ogni push su `main`. Va abilitato una volta sola:
**Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Testi

Tutti i testi sono originali. Il film e il romanzo sono protetti dal diritto d'autore: il sito
ne riporta solo brevi citazioni a scopo di commento e i nomi della traduzione italiana di Amina
Pandolfi (Longanesi, 1981). Nessuna immagine dei film o delle edizioni a stampa è riprodotta:
AURYN, le cornici e la mappa sono disegni originali in SVG.
