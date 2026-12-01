# Daniele Agostini e RivenLabs

Sorgente del profilo accademico di Daniele Agostini e del laboratorio RivenLabs.
L'inglese (britannico) sta nella radice del sito, l'italiano in `/it/`.

## Come si aggiorna

Tutti i contenuti stanno nella cartella `content/`, in file YAML leggibili:

| File | Cosa contiene |
|---|---|
| `talks.yml` | interventi e link alle slide |
| `publications.yml` | pubblicazioni selezionate |
| `projects.yml` | progetti |
| `profile.yml` | testi del profilo: presentazione, ricerca, percorso |
| `experiments.yml` | esperimenti di RivenLabs con il loro stato |
| `lab.yml` | testi di RivenLabs e l'esercizio sul feedback |
| `site.yml` | indirizzi dei due siti, foto, CV, contatti |

Per aggiungere un intervento: apri `content/talks.yml` su GitHub, premi la matita,
copia un blocco esistente in cima e cambia i valori. Per le slide incolla il link in `slides:`.
Dopo il salvataggio (commit) il sito si ricostruisce da solo in circa un minuto.

Foto e CV: carica `assets/daniele.jpg` (quadrata) e `assets/Daniele_Agostini_CV.pdf`.
Se un file manca, la parte corrispondente non compare.

Attenzione al formato YAML: l'indentazione conta, e un testo che contiene `:` o `?`
va messo tra virgolette doppie.

## Come funziona

`build.py` legge i file YAML e genera le pagine HTML statiche. Il workflow in
`.github/workflows/pages.yml` lo esegue a ogni modifica e pubblica il risultato su GitHub Pages
(in Settings > Pages la sorgente deve essere "GitHub Actions").

Anteprima in locale:

    pip install pyyaml
    python build.py --preview --out anteprima

## Licenze

Font Jersey 10 e Schibsted Grotesk, SIL Open Font License 1.1.
