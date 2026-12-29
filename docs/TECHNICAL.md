# The Archaeology of Forgotten Software: technical write-up

For a plain-language introduction, start with the [README](../README.md).

**A fossil record of programming languages, frameworks and libraries, built from
real download and release data and rendered as a phylogeny in stratigraphic time.**

Software ecosystems behave like ecosystems. Technologies radiate into empty niches,
compete, get outcompeted, and go extinct. Some persist long after their moment as
living fossils, still downloaded millions of times a week by build systems nobody
has looked at in a decade.

That story is usually told anecdotally. This project measures it: 59 specimens
across 15 clades and two ecosystems, tracked year by year from real npm and PyPI
registry data, with extinction dated from last release rather than from opinion.

The output is a self-contained interactive visualisation. Time runs downward like
sediment. Each vein's width is that technology's popularity in that year. Extinct
species are sealed with a dagger at their year of death.

```
$ python pipeline/mine_registry.py && python pipeline/assemble.py

  specimens        59       across JS and Python ecosystems
  clades           15       dom, util, mvc, component, build, lang, date,
                            test, server, meta, pyweb, pyml, ...
  years            2015-2026
  eras              6
  events           11       dated ecosystem-level shifts
  roots             4       ancestral lineages
  extinct           7       dated by last release

  note: 2026 value annualized from Jan 1 to Jul 16 actuals
```

---

## Why this is interesting

**Extinction is dated from evidence, not from vibes.** A package dies on its last
release, which the registry records. Nobody has to agree that a framework is
"dead" for it to be marked dead, and the epitaph field records what replaced it.

**Living fossils are the interesting category, and they fall out of the data.**
jQuery is marked `living-fossil`: born 2006, no death date, and its peak download
year is **2026**, the most recent year in the record. It is more downloaded now
than at any point in its history, two decades after the arguments about it ended.
Popularity and relevance are different measurements and this makes the gap visible.

**Two ecosystems on one axis.** npm and PyPI have different registry semantics and
different download-counting conventions. Normalising them into one stratigraphic
chart is most of the work, and it is what allows cross-ecosystem lineages to be
drawn at all.

**The visualisation is self-contained.** One HTML file, no server, no build step,
no CDN. Open it in a browser and it works, including offline.

---

## What a specimen records

Each of the 59 carries a full life history, not just a popularity curve.

| Field | Meaning |
|---|---|
| `born`, `death` | First and last release year; `death: null` means still living |
| `status` | living, `living-fossil`, declining, extinct |
| `clade`, `parent`, `eco` | Position in the phylogeny and which ecosystem |
| `peak_year`, `peak_val` | When it was most downloaded, and how much |
| `golden_age` | The span where it dominated its niche |
| `n_versions`, `first_release`, `last_release` | Release cadence |
| `dl`, `releases_by_year`, `latest_dl` | The year-by-year series the chart is drawn from |
| `current_pulse` | Whether it still shows release activity |
| `epitaph`, `replaced`, `note` | What killed it and what took over |

## Architecture

```
   npm registry API  ---\
   PyPI registry API ----+--> pipeline/mine_registry.py
   Stack Overflow    ---/         -> data/npm_registry.json
   (GitHub optional)               -> data/pypi_registry.json
                                          |
   Google BigQuery public PyPI dataset    |    pipeline/bigquery_pypi.py
   (optional, full multi-year history) ---+    pipeline/dist_fetch.py
                                          |    pipeline/fetch_fossil_data.py
                                          v
                              pipeline/assemble.py      merge into specimens
                              pipeline/enrich.py        clades, parents, eras
                              pipeline/enrich2.py       epitaphs, replacements
                                          |
                                          v
                                  data/fossil_data.json
                                          |
                                          v
                                      index.html        self-contained viewer
```

`.github/workflows/refresh-fossils.yml` re-runs the pipeline on a schedule so the
record stays current without manual intervention.

## Running it

Just to look at it, open `index.html`. Hover a stratum to light up its lineage,
click to exhume its record, filter by category, search for a fossil, toggle the
lineage links.

To regenerate from live registry data:

```bash
pip install -r requirements.txt
python pipeline/mine_registry.py     # pull npm + PyPI
python pipeline/assemble.py          # merge into specimens
python pipeline/enrich.py            # clades, parents, eras
python pipeline/enrich2.py           # epitaphs and replacements
```

The core pipeline needs no credentials. `pipeline/bigquery_pypi.py` is optional and
pulls full multi-year PyPI history from Google's public BigQuery dataset, which
needs a GCP project with billing enabled for query costs.

## Layout

| Path | Contents |
|---|---|
| `index.html` | The visualisation, self-contained |
| `data/fossil_data.json` | The assembled record: specimens, clades, eras, events |
| `data/npm_registry.json`, `data/pypi_registry.json` | Raw mined registry data |
| `pipeline/mine_registry.py` | Registry mining, the main ingest |
| `pipeline/assemble.py` | Merge sources into specimens |
| `pipeline/enrich.py`, `enrich2.py` | Phylogeny, epitaphs, replacements |
| `pipeline/bigquery_pypi.py` | Optional full PyPI history via BigQuery |
| `pipeline/fetch_fossil_data.py`, `dist_fetch.py` | Earlier fetchers, kept for reference |
| `.github/workflows/refresh-fossils.yml` | Scheduled refresh |

## Limitations

**Downloads are not usage.** npm and PyPI download counts are dominated by CI
systems and mirrors, not humans choosing a library. A package can show rising
downloads purely because it sits in a widely-cached dependency tree. The jQuery
result above is real and is also partly this.

**59 specimens is a curated sample, not a census.** They were chosen to trace
recognisable lineages, which biases toward technologies that mattered enough to be
remembered. Genuinely forgotten software is, by construction, underrepresented in a
fossil record of forgotten software.

**Extinction by last release is a proxy.** A stable, finished library that needs no
changes looks identical to an abandoned one. `current_pulse` partly compensates and
does not solve it.

**2026 is annualised** from January 1 to July 16 actuals, so the final year of every
series is an extrapolation and should not be read as observed.

## Roadmap

- Widen the specimen set with a systematic sampling rule rather than curation
- Separate CI traffic from human installs where the registry exposes it, which is
  the single biggest improvement available to the download signal
- Add ecosystem three, most likely crates.io or Maven, to test whether the clade
  structure generalises beyond JS and Python
- Date extinctions against deprecation notices and archive flags rather than last
  release alone

## License

MIT. See [LICENSE](../LICENSE).
