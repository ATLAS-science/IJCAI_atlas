# IJCAI Authors Atlas

**Open the atlas: https://atlas-science.github.io/IJCAI_atlas/**

A map of the people of **IJCAI, the International Joint Conference on Artificial Intelligence**: the oldest large meeting on
artificial intelligence, that is, how to make a computer do what people need their mind for: play chess, prove a theorem,
understand a sentence.

- Every circle is a person who took part in IJCAI.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's IJCAI papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

All 35 conferences, from the first one in Washington in 1969 to IJCAI-26 in Bremen (every second year until 2015, every year since 2016).

- **Papers**: the papers of the proceedings. The person card names the section, for example "Machine Learning", in all years but six.
- **Demonstrations and videos**, papers of the **doctoral consortium** (shown as posters), **journal papers** presented at the
  conference, **invited talks**, **panels** and the **tutorials** with their teachers. For 2026 also the chairs of the sessions.
- **Workshops**: 41 workshops that were held only together with IJCAI are atlases of their own, because they have their own
  organizers and committees. The list is in [WORKSHOPS.md](WORKSHOPS.md). Workshops that were also held with other conferences are in
  [ML-Workshops_atlas](https://github.com/ATLAS-science/ML-Workshops_atlas) (for example AI4KM, FCA4AI, Computer Games),
  [NLP-Workshops_atlas](https://github.com/ATLAS-science/NLP-Workshops_atlas) and
  [CV-Workshops_atlas](https://github.com/ATLAS-science/CV-Workshops_atlas).
- In 1995, 2001, 2003 and 2009 the conference [IAAI](https://github.com/ATLAS-science/IAAI_atlas) (artificial intelligence in use) met with IJCAI.

The exact numbers of the current build are in [`data/stats.json`](data/stats.json).

## Where the data come from

- [dblp](https://dblp.org/db/conf/ijcai/), the computer science bibliography (dump of 2026-12-28, licence CC0).
  dblp gives every author an id of their own, so two people with the same name stay two circles.
- [ijcai.org](https://www.ijcai.org/past_proceedings), the publisher: the contents pages of all years were compared with dblp on
  2026-12-28. dblp lacked about 25 works; they were added (`data/sources/extra.tsv`). The sections of the papers come from there too.
- The web sites of the conferences 1997-2026: invited talks, panels, tutorials (`data/sources/talks.tsv`).
- The workshops: their books in dblp, [CEUR-WS](https://ceur-ws.org/) and the [ACL Anthology](https://aclanthology.org/); the organizers are
  the editors of the books or are named on the web sites of the conferences.

## What is missing

- The sections of 1971, 1979, 2003, 2005, 2007 and 2016, and the session chairs of all years except 2026.
- The invited talks of 1969-1975, 1979, 1983, 1985, 1989, 2003 and 2005; the tutorials before 1997, of 2003-2007, 2011, 2019 and 2020.
- The papers of most workshops: many had no open book. In the books that hold two workshops at once (AMEC and TADA 2005, 2009, 2011;
  COIN 2009, 2015) nobody could tell which paper belongs to which, so they are not here.

Do you know something that is missing or wrong? Press "Suggestions & corrections" on the page, or open an
[issue](https://github.com/ATLAS-science/IJCAI_atlas/issues).

## Files

| File | What it is |
|---|---|
| `docs/` | the web page and its data |
| `data/programs/ijcai<year>.txt` | the papers of one conference, one line each, with the sections of the proceedings |
| `data/workshops.yaml` | the list of conferences: number, dates, place |
| `data/sources/parts.tsv` | which works belong to IJCAI, their kind and section |
| `data/sources/extra.tsv` | the works dblp lacks |
| `data/sources/talks.tsv`, `chairs.tsv` | invited talks, panels, tutorials; session chairs |
| `data/sources/workshop-*.tsv`, `hosts.tsv` | the workshops and what was given there |
| `<workshop>/data/`, `docs/<workshop>/` | the data and the page of one workshop |
| `tools/import_workshops.py`, `tools/build_workshops.sh` | write and build the workshops |
| `tools/import_dblp.py` | writes the programme files |
| `tools/build_atlas.py`, `tools/check_atlas.py` | build and check the atlas (the same in all [conference atlases](CONFERENCE-ATLAS.md)) |

To rebuild: `pip install -r requirements.txt`, then `python3 tools/check_atlas.py && python3 tools/build_atlas.py`.
