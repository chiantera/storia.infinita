# La storia infinita

Una guida in italiano alla *Storia infinita* di Michael Ende (*Die unendliche Geschichte*, 1979):
i ventisei capitoli dalla A alla Z, i personaggi, un atlante di Fantàsia che cambia capitolo per
capitolo, la via dei desideri di Bastiano, i temi, l'autore e la fortuna dell'opera.

Come la prima edizione del romanzo, il sito è «stampato» con due inchiostri: **rosso** per il
mondo degli uomini (la soffitta di Bastiano), **verde acqua** per Fantàsia. Ogni capitolo si apre
con una capolettera gotica incorniciata, e dopo la Z la storia ricomincia dalla porta a vetri.

## Che cosa c'è

- `index.html`: la porta a vetri della libreria, AURYN, l'alfabeto dei capitoli
- `capitoli/`: introduzione e capitoli A–Z, con riassunto, analisi e domande per discutere;
  nei capitoli della prima parte si può evidenziare un mondo solo
- `personaggi.html`: schede con ricerca e filtri, rimandi ai capitoli
- `atlante.html`: mappa immaginaria con un cursore capitolo per capitolo (il Nulla avanza,
  alla L resta un granello di sabbia, dalla M Fantàsia rinasce)
- `desideri.html`: i desideri di Bastiano e i ricordi che costano, con un pannello che si
  svuota mentre si scorre
- `temi.html`, `ende.html`, `eredita.html`, `404.html` (la pagina inghiottita dal Nulla)

## Come è fatto

Solo HTML, CSS e un piccolo script facoltativo (`assets/storia.js`): senza JavaScript il sito
resta completo e leggibile. Nessun framework, nessuna risorsa esterna. I caratteri, tutti con
licenza SIL OFL, sono inclusi in `assets/fonts/`: Alegreya e Alegreya SC per il testo,
UnifrakturMaguntia per le capilettera. Tema chiaro, scuro o come il sistema.

Le pagine sono generate da `strumenti/genera.py` (Python 3, nessuna dipendenza) a partire dai
frammenti in `sorgenti/`: i testi dei capitoli in `sorgenti/capitoli/`, le altre pagine in
`sorgenti/pagine/`. Testata, navigazione, alfabeto, capilettera, AURYN e atlante sono costruiti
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

Tutti i testi sono originali. Il romanzo di Michael Ende è protetto dal diritto d'autore: il sito
ne riporta solo brevi citazioni a scopo di commento e i nomi della traduzione italiana di Amina
Pandolfi (Longanesi, 1981). Nessuna immagine dei film o delle edizioni a stampa è riprodotta:
AURYN, le cornici e la mappa sono disegni originali in SVG.
