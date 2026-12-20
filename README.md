<div align="center">

# Personal Site — Nicola Grillo

**Sito personale e blog di Nicola Grillo, Director of Data, AI & CRM Systems.**

Sito statico (nessun framework, nessun build step) che ospita il profilo
professionale, il blog tecnico/divulgativo su adozione dell'AI e governance
dei dati, e la pipeline editoriale che lo alimenta.

[![Live site](https://img.shields.io/badge/live-nicolagrillo1984.github.io-24292F?logo=githubpages&logoColor=white)](https://nicolagrillo1984.github.io/personalsite/)

</div>

## Indice

- [Panoramica](#panoramica)
- [Funzionalità](#funzionalità)
- [Stack tecnico](#stack-tecnico)
- [Avvio locale](#avvio-locale)
- [Struttura del progetto](#struttura-del-progetto)
- [Pipeline editoriale](#pipeline-editoriale)
- [Contribuire](#contribuire)
- [Licenza](#licenza)

## Panoramica

Il sito è la vetrina pubblica di Nicola Grillo: chi è, cosa fa, e un blog
dove scrive di adozione dell'AI in azienda, data governance e tutto ciò che
serve per portare l'AI dalla sperimentazione al valore misurabile. È servito
da GitHub Pages sul dominio di default del progetto, senza dominio custom.

## Funzionalità

- **Blog multilingua** — articoli in italiano (`blog/`) e in inglese (`en/`),
  con feed RSS (`feed.xml`) e sitemap (`sitemap.xml`) generati per ciascun
  articolo.
- **Copertine e audio generati** — ogni articolo ha una copertina animata
  renderizzata via script (`scripts/render_cover.py`) e una versione audio
  (`scripts/generate_article_audio.py`).
- **Pannello di amministrazione minimale** (`admin/`) per la gestione dei
  contenuti.
- **Ottimizzato per essere letto anche dalle AI** — `llms.txt` espone in
  chiaro la struttura dei contenuti ai modelli/answer engine che indicizzano
  il sito (SEO/GEO).
- **Generazione automatica dei post LinkedIn** — `scripts/render_linkedin_post.py`
  produce la GIF di copertina e il testo pronto da incollare per promuovere
  ogni nuovo articolo, nel formato che l'autore usa davvero su LinkedIn.

## Stack tecnico

HTML/CSS/JS statico, nessun framework e nessun passaggio di build: le
pagine sono servite così come sono da GitHub Pages. La generazione di
copertine, audio e post social è affidata a script Python standalone in
`scripts/`, eseguiti manualmente (o da un agente Claude Code) al momento
della pubblicazione, mai in CI.

## Avvio locale

```bash
python -m http.server 4173
# oppure, se presente, la configurazione "static-preview" in .claude/launch.json
```

Nessuna installazione di dipendenze è necessaria per vedere il sito: è
HTML statico servito direttamente.

## Struttura del progetto

| Percorso | Contenuto |
|---|---|
| `index.html` | Home page |
| `blog/` | Articoli in italiano, uno per cartella |
| `en/` | Versione inglese del sito/blog |
| `admin/` | Pannello di gestione contenuti |
| `assets/` | Immagini, stili, font |
| `scripts/` | Generazione copertine, audio e post LinkedIn per gli articoli |
| `feed.xml`, `sitemap.xml`, `llms.txt`, `robots.txt` | Metadata per feed reader, motori di ricerca e answer engine AI |

## Pipeline editoriale

Il sito è sviluppato e mantenuto in modalità agentica: `.claude/agents/`
definisce 12 ruoli specializzati (architettura, scrittura contenuti, AI/dati,
UX/UI, sviluppo, QA, analytics, marketing, post LinkedIn, SEO/GEO,
compliance, sicurezza) e `.claude/skills/publish-article/SKILL.md` orchestra
la pubblicazione di un nuovo articolo attraverso di loro, con due gate di
approvazione umana prima del push. Dettagli completi in [`CLAUDE.md`](CLAUDE.md).

## Contribuire

Repo personale: non è aperto a contributi esterni. Segnalazioni di errori
(refusi, link rotti) sono comunque benvenute via Issue.

## Licenza

Nessuna licenza open source: contenuti e codice sono proprietà dell'autore,
tutti i diritti riservati.
