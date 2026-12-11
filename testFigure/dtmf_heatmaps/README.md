# DTMF-heatmaps

To 6 x 6 heatmaps for Hann-vinduet (bug fixed), henholdsvis med og uden støj. Hver celle repræsenterer 12 forsøg. Farveskalaen er fælles og viser succesrate i procent fra 0 til 100. Tallene i cellerne viser som standard antal korrekte ud af 12.

## Installation og kørsel (Ubuntu)

Åbn en terminal i denne mappe:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python heatmap.py
```

Hvis du kun vil gemme figurerne og ikke vise dem i et vindue:

```bash
python heatmap.py --no-show
```

## Filer

- `config.py`: Fælles Matplotlib-stil, skrifttype, skriftstørrelser, figurstørrelse, DPI, farveskala, titler, akser, celleformatering og eksportformater.
- `data.py`: Rå testdata og antal forsøg pr. celle.
- `heatmap.py`: Genanvendelig funktion og script til at generere begge figurer.
- `figures/`: De genererede figurer som PNG og SVG (vektorformat til rapporter).

Ændr `X_TICKS`, `Y_TICKS`, `X_LABEL` og `Y_LABEL` i `config.py`, når de rigtige fysiske akser er kendt. De er ikke angivet i kildetabellen, så standarden er række og kolonne 1–6. Første række i tabellen vises øverst. Hvis du ændrer farvegrænserne, bør du beholde dem ens for begge forsøg, så figurerne kan sammenlignes direkte.

`ANNOTATION_FORMAT` kan sættes til `fraction`, `percent` eller `both`. `SHOW_TITLE` kan slås fra til rapportbrug. De genererede SVG-filer beholder teksten som redigerbar tekst; den valgte skrifttype skal være tilgængelig i programmet, der åbner filen.
