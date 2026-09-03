#!/usr/bin/env python3
"""
fetch_fossil_data.py  --  The Archaeology of Forgotten Software
================================================================
Pulls REAL popularity signals for programming languages / frameworks / libraries
and regenerates the fossil-record visualization from measured data.

Data sources (all free, no scraping):
  * npm    -- daily download counts        https://api.npmjs.org/downloads/range
             (history back to ~2015-01-10; JS packages)
  * PyPI   -- recent + historical downloads https://pypistats.org/api  (Python packages)
  * Stack  -- yearly question volume per    https://api.stackexchange.com/2.3/questions
    Overflow tag (filter=total)             (history back to SO's launch, 2008)
  * GitHub -- (optional) repos created per   https://api.github.com/search/repositories
    year for a language (needs a token)

Each source is normalized to a 0-100 index (per-source global max = 100), the
available sources are blended per tech-year, and birth / peak / decline / death /
status are derived from the resulting curve. The measured yearly series is written
straight into the ribbon renderer, so ribbon width == real popularity that year.

Techs with no API coverage (Fortran, COBOL, Lisp, C, ...) keep their curated
*modelled* curve, so the fossil record stays complete. This is a deliberate hybrid:
real data where it exists, honest models where the instruments can't reach.

USAGE
  python fetch_fossil_data.py                 # fetch everything, rebuild live HTML
  python fetch_fossil_data.py --so-key KEY    # Stack Exchange key = 10x quota
  python fetch_fossil_data.py --gh-token TOK  # enable GitHub repo-creation signal
  python fetch_fossil_data.py --offline       # use ./cache only, don't hit network
  python fetch_fossil_data.py --only react,vue,jquery   # subset (debugging)

OUTPUT
  fossil-data.json                 # merged specimen array (real + modelled)
  software-fossil-record.live.html # self-contained page driven by the real data
"""

import argparse, json, os, sys, time, urllib.request, urllib.error, urllib.parse
from datetime import date, datetime

HERE       = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR  = os.path.join(HERE, "cache")
TEMPLATE   = os.path.join(HERE, "software-fossil-record.html")
OUT_JSON   = os.path.join(HERE, "fossil-data.json")
OUT_HTML   = os.path.join(HERE, "software-fossil-record.live.html")
THIS_YEAR  = date.today().year
NPM_EPOCH  = 2015          # npm download API has ~no data before this
SO_EPOCH   = 2008          # Stack Overflow launched Sept 2008

# ---------------------------------------------------------------------------
# SPECIMEN REGISTRY
# curated identity + lineage + epitaph, plus the source keys used to fetch signal.
#   npm  : npm package name          (None if not on npm)
#   pypi : PyPI package name          (None if not on PyPI)
#   so   : Stack Overflow tag         (None to skip SO)
#   gh   : GitHub `language:` value   (None to skip GitHub)
#   birth: hard-coded first appearance (APIs can't see pre-2008/pre-2015 history)
# Anything left without npm/pypi/so keeps its curated modelled curve.
# ---------------------------------------------------------------------------
SPECIMENS = [
 # id            name            cat          birth parent      status0      npm                pypi       so                 gh          epitaph
 ("fortran","Fortran","language",1957,None,"endangered",None,None,"fortran","Fortran","Still crunching numbers in labs that time forgot."),
 ("cobol","COBOL","language",1959,None,"endangered",None,None,"cobol","COBOL","Undead. Runs the banks. Cannot be killed, only feared."),
 ("lisp","Lisp","language",1958,None,"endangered",None,None,"common-lisp","Common Lisp","The language that ate its own parentheses. Elegant, eternal, alone."),
 ("pascal","Pascal","language",1970,None,"extinct",None,None,"pascal","Pascal","Taught a generation to program, then quietly excused itself."),
 ("c","C","language",1972,None,"extant",None,None,"c","C","The bedrock. Everything sits on it. It sits on nothing."),
 ("cpp","C++","language",1985,"c","extant",None,None,"c++","C++","Added objects to C and never stopped adding."),
 ("objc","Objective-C","language",1984,"c","extinct",None,None,"objective-c","Objective-C","Ruled the iPhone, then Swift showed it the door."),
 ("java","Java","language",1995,"cpp","extant",None,None,"java","Java","Write once, run everywhere, deprecate never."),
 ("csharp","C#","language",2000,"java","extant",None,None,"c#","C#","Microsoft's answer to Java. Grew up, went open source, thrived."),
 ("swift","Swift","language",2014,"objc","extant",None,None,"swift","Swift","Born to replace Objective-C. Succeeded within a decade."),
 ("go","Go","language",2009,"c","extant",None,None,"go","Go","Google's cure for C++ compile times and human ambition."),
 ("rust","Rust","language",2010,"cpp","extant",None,None,"rust","Rust","Fought the borrow checker. The borrow checker won. We're all better for it."),
 ("kotlin","Kotlin","language",2011,"java","extant",None,None,"kotlin","Kotlin","Made Android tolerable. Java in a nicer coat."),
 ("perl","Perl","language",1987,None,"endangered",None,None,"perl","Perl","The duct tape of the Internet. The tape dried out."),
 ("php","PHP","language",1995,None,"extant",None,None,"php","PHP","Powers 70% of the web and 100% of the jokes about it."),
 ("python","Python","language",1991,None,"extant",None,None,"python","Python","Started as a hobby over Christmas. Now runs the world."),
 ("ruby","Ruby","language",1995,None,"endangered",None,None,"ruby","Ruby","Optimized for developer happiness. Developers moved on anyway."),
 ("vb","Visual Basic","language",1991,None,"extinct",None,None,"vb.net","Visual Basic .NET","Empowered a million office workers to build magnificent monsters."),
 ("scala","Scala","language",2004,"java","endangered",None,None,"scala","Scala","Functional and object-oriented and complicated and clever."),
 ("haskell","Haskell","language",1990,None,"endangered",None,None,"haskell","Haskell","Pure, lazy, and academically immortal."),
 ("js","JavaScript","language",1995,None,"extant",None,None,"javascript","JavaScript","Written in ten days. Regretted for thirty years. Unkillable."),
 ("coffee","CoffeeScript","language",2009,"js","extinct","coffeescript",None,"coffeescript","CoffeeScript","Made JavaScript pretty, then ES6 stole its whole personality."),
 ("ts","TypeScript","language",2012,"js","extant","typescript",None,"typescript","TypeScript","JavaScript that finally admits it has types."),
 ("as","ActionScript","language",1998,"js","extinct",None,None,"actionscript-3",None,"Died with Flash on Dec 31, 2020. RIP the animated web."),
 ("prototype","Prototype.js","library",2005,"js","extinct",None,None,"prototypejs",None,"Extended Object.prototype. That was the whole problem."),
 ("mootools","MooTools","library",2006,"prototype","extinct","mootools-core",None,"mootools",None,"Sleeker than Prototype. Still fossilized by jQuery."),
 ("jquery","jQuery","library",2006,"prototype","endangered","jquery",None,"jquery",None,"$('#everything'). Still clinging to three quarters of the web."),
 ("backbone","Backbone.js","framework",2010,"jquery","extinct","backbone",None,"backbone.js",None,"The first MV* that mattered. Then frameworks grew opinions."),
 ("knockout","Knockout.js","framework",2010,"js","extinct","knockout",None,"knockout.js",None,"Two-way binding before it was cool. Then it wasn't cool."),
 ("angularjs","AngularJS","framework",2010,"js","extinct","angular",None,"angularjs",None,"Google made it. Google killed it. Jan 2022, official time of death."),
 ("angular","Angular","framework",2016,"angularjs","extant","@angular/core",None,"angular",None,"Rewrote AngularJS from scratch and broke everyone's heart exactly once."),
 ("react","React","framework",2013,"js","extant","react",None,"reactjs",None,"Made the DOM a function of state, and the web a pile of hooks."),
 ("vue","Vue","framework",2014,"angularjs","extant","vue",None,"vue.js",None,"One developer's side project that out-designed billion-dollar teams."),
 ("ember","Ember","framework",2011,"backbone","endangered","ember-source",None,"ember.js",None,"Convention over configuration. Then React offered neither and won."),
 ("rails","Ruby on Rails","framework",2005,"ruby","endangered",None,None,"ruby-on-rails",None,"Made web startups possible. Then startups discovered JavaScript."),
 ("django","Django","framework",2005,"python","extant",None,"Django","django",None,"The web framework for perfectionists with deadlines. Still shipping."),
 ("flask","Flask","framework",2010,"python","extant",None,"Flask","flask",None,"Started as an April Fools' joke. Nobody's laughing now."),
 ("express","Express","framework",2010,"js","extant","express",None,"express",None,"The unopinionated spine of Node. Still holding it all up."),
 ("bootstrap","Bootstrap","tooling",2011,"jquery","extant","bootstrap",None,"twitter-bootstrap",None,"Made every website look the same. We were grateful."),
 ("silverlight","Silverlight","framework",2007,"csharp","extinct",None,None,"silverlight",None,"Microsoft's Flash. Outlived Flash by exactly nothing."),
 ("flex","Adobe Flex","framework",2004,"as","extinct",None,None,"apache-flex",None,"Enterprise Flash apps -- a phrase that now sounds like a curse."),
 ("grunt","Grunt","tooling",2012,"js","extinct","grunt",None,"gruntjs",None,"The first task runner everyone loved to configure and hated to configure."),
 ("gulp","Gulp","tooling",2013,"grunt","extinct","gulp",None,"gulp",None,"Streams over config. Then bundlers ate task runners whole."),
 ("webpack","Webpack","tooling",2012,"grunt","endangered","webpack",None,"webpack",None,"Bundled everything, including its own reputation for complexity."),
 ("vite","Vite","tooling",2020,"webpack","extant","vite",None,"vite",None,"Made the dev server instant. Killed Webpack's vibe overnight."),
 ("bower","Bower","tooling",2012,"jquery","extinct","bower",None,"bower",None,"A package manager for the front end, until npm ate the front end."),
 ("jqmobile","jQuery Mobile","tooling",2010,"jquery","extinct",None,None,"jquery-mobile",None,"Mobile web before mobile web was ready. Or good."),
]
COLS = ["id","name","cat","birth","parent","status0","npm","pypi","so","gh","epitaph"]

# hard historical facts that override signal-based death detection
DEATH_OVERRIDE = {"as":2020,"coffee":2018,"angularjs":2022,"silverlight":2021,
                  "flex":2015,"bower":2017,"grunt":2019,"gulp":2021,"jqmobile":2017,
                  "objc":2019,"backbone":2018,"knockout":2019,"mootools":2014,
                  "prototype":2013,"vb":2020,"pascal":2010}
NEVER_DEAD = {"c","cpp","java","python","js","php","go","rust","react","vue",
              "django","flask","express","typescript","ts","kotlin","swift",
              "csharp","fortran","cobol","lisp","perl","ruby","haskell","scala",
              "jquery","bootstrap","webpack","vite","angular"}

# ---------------------------------------------------------------------------
# HTTP with on-disk cache + polite backoff
# ---------------------------------------------------------------------------
def http_json(url, offline=False, tries=4):
    os.makedirs(CACHE_DIR, exist_ok=True)
    key = urllib.parse.quote(url, safe="")[:180] + ".json"
    cp  = os.path.join(CACHE_DIR, key)
    if os.path.exists(cp):
        with open(cp) as f: return json.load(f)
    if offline:
        return None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"fossil-record/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            with open(cp,"w") as f: json.dump(data,f)
            return data
        except urllib.error.HTTPError as e:
            if e.code in (429,502,503):           # throttled -> back off
                time.sleep(2*(attempt+1)); continue
            if e.code == 404: return None
            time.sleep(1+attempt)
        except Exception:
            time.sleep(1+attempt)
    return None

# ---------------------------------------------------------------------------
# SOURCE FETCHERS  ->  {year:int : value:float}
# ---------------------------------------------------------------------------
def fetch_npm_yearly(pkg, offline=False):
    """Daily npm downloads aggregated per calendar year (from 2015)."""
    out = {}
    for yr in range(NPM_EPOCH, THIS_YEAR+1):
        start = f"{yr}-01-01"
        end   = f"{yr}-12-31" if yr < THIS_YEAR else date.today().isoformat()
        url   = f"https://api.npmjs.org/downloads/range/{start}:{end}/{urllib.parse.quote(pkg)}"
        d = http_json(url, offline)
        if not d or "downloads" not in d: continue
        total = sum(pt["downloads"] for pt in d["downloads"])
        if yr == THIS_YEAR:                       # annualize partial current year
            frac = date.today().timetuple().tm_yday/365.0
            if frac > 0: total = total/frac
        if total > 0: out[yr] = float(total)
    return out

# Full multi-year PyPI history comes from BigQuery via the companion script
# `bigquery_pypi.py`, which writes cache/pypi_bq.json = {project: {year: downloads}}.
# If that file exists we prefer it; otherwise we fall back to pypistats' ~180d window.
_PYPI_BQ = {}
def load_pypi_bq():
    global _PYPI_BQ
    p = os.path.join(CACHE_DIR, "pypi_bq.json")
    if os.path.exists(p):
        try:
            _PYPI_BQ = {k.lower(): {int(y): float(v) for y, v in s.items()}
                        for k, s in json.load(open(p)).items()}
            print(f"  (using BigQuery PyPI history for {len(_PYPI_BQ)} packages)")
        except Exception as e:
            print(f"  (could not read cache/pypi_bq.json: {e})")

def fetch_pypi_yearly(pkg, offline=False):
    """PyPI downloads per year. Prefers full BigQuery history (cache/pypi_bq.json,
    produced by bigquery_pypi.py); falls back to pypistats' ~180-day window."""
    if pkg.lower() in _PYPI_BQ:
        return dict(_PYPI_BQ[pkg.lower()])
    url = f"https://pypistats.org/api/packages/{urllib.parse.quote(pkg.lower())}/overall"
    d = http_json(url, offline)
    if not d or "data" not in d: return {}
    buckets = {}
    for row in d["data"]:
        if row.get("category") != "with_mirrors":  # avoid double counting
            continue
        yr = int(row["date"][:4])
        buckets[yr] = buckets.get(yr,0) + row["downloads"]
    # annualize a partial current year
    if THIS_YEAR in buckets:
        frac = date.today().timetuple().tm_yday/365.0
        if frac>0: buckets[THIS_YEAR] = buckets[THIS_YEAR]/frac
    return {y:float(v) for y,v in buckets.items() if v>0}

def fetch_so_yearly(tag, so_key=None, offline=False):
    """Stack Overflow question count per year for a tag (filter=total)."""
    out = {}
    for yr in range(SO_EPOCH, THIS_YEAR+1):
        frm = int(datetime(yr,1,1).timestamp())
        to  = int(datetime(yr,12,31,23,59,59).timestamp())
        params = {"fromdate":frm,"todate":to,"tagged":tag,"site":"stackoverflow","filter":"total"}
        if so_key: params["key"] = so_key
        url = "https://api.stackexchange.com/2.3/questions?" + urllib.parse.urlencode(params)
        d = http_json(url, offline)
        if not d or "total" not in d: continue
        n = d["total"]
        if yr == THIS_YEAR:
            frac = date.today().timetuple().tm_yday/365.0
            if frac>0: n = n/frac
        if n>0: out[yr] = float(n)
        time.sleep(0.05)                          # be nice to the API
    return out

def fetch_gh_yearly(lang, gh_token=None, offline=False):
    """GitHub repositories *created* per year for a language (needs a token)."""
    if not gh_token: return {}
    out = {}
    for yr in range(2008, THIS_YEAR+1):
        q = f'language:"{lang}" created:{yr}-01-01..{yr}-12-31'
        url = "https://api.github.com/search/repositories?per_page=1&q=" + urllib.parse.quote(q)
        # NB: token goes in the header; http_json is header-light, so inline here:
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent":"fossil-record/1.0","Authorization":f"Bearer {gh_token}",
                "Accept":"application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            n = d.get("total_count",0)
            if n>0: out[yr]=float(n)
            time.sleep(2.0)                        # GH search: 30 req/min
        except Exception:
            time.sleep(3.0)
    return out

# ---------------------------------------------------------------------------
# TRANSFORM: raw source series -> blended 0-100 index -> curve parameters
# ---------------------------------------------------------------------------
SOURCE_WEIGHTS = {"so":0.5, "npm":0.3, "pypi":0.3, "gh":0.4}

def normalize_source(series_by_tech):
    """Per-source: divide every value by the global max across all techs -> 0..100."""
    gmax = max((v for s in series_by_tech.values() for v in s.values()), default=0)
    if gmax <= 0: return {}
    return {tid:{y:100.0*v/gmax for y,v in s.items()} for tid,s in series_by_tech.items()}

def blend(per_source_norm, tid):
    """Weighted average across whichever sources have a value for that tech-year."""
    years = set()
    for src in per_source_norm.values():
        if tid in src: years |= set(src[tid].keys())
    out = {}
    for y in sorted(years):
        num = den = 0.0
        for name, src in per_source_norm.items():
            if tid in src and y in src[tid]:
                w = SOURCE_WEIGHTS.get(name,0.3)
                num += w*src[tid][y]; den += w
        if den>0: out[y] = round(num/den, 1)
    return out

def derive_params(series, birth, tid):
    """From a measured {year:index} series, recover peak / decline / death / status."""
    if not series:
        return None
    ys = sorted(series)
    peakH  = max(series.values())
    peak   = max(ys, key=lambda y: series[y])
    # decline: first post-peak year that falls below 70% of peak and stays under 85%
    decline = None
    for y in [y for y in ys if y>peak]:
        if series[y] < 0.70*peakH and all(series[z] < 0.85*peakH for z in ys if z>=y):
            decline = y; break
    # death: signal-based (fades below 6% of peak and stays) unless overridden / immortal
    death = DEATH_OVERRIDE.get(tid)
    if death is None and tid not in NEVER_DEAD:
        tail = [y for y in ys if y >= peak]
        for y in tail:
            if series[y] < 0.06*peakH and all(series[z] < 0.08*peakH for z in ys if z>=y):
                death = y; break
    last = series[ys[-1]]
    if death:                        status = "extinct"
    elif decline and last < 0.5*peakH: status = "endangered"
    else:                            status = "extant"
    return dict(peak=peak, peakH=int(round(peakH)), decline=decline,
                death=death, status=status,
                series={y:series[y] for y in ys})

# ---------------------------------------------------------------------------
# DRIVER
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so-key");   ap.add_argument("--gh-token")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--only", help="comma list of ids to fetch (debug)")
    args = ap.parse_args()
    only = set(args.only.split(",")) if args.only else None

    specs = [dict(zip(COLS,row)) for row in SPECIMENS]
    load_pypi_bq()                                # prefer BigQuery PyPI history if present

    # 1. fetch every source into {source: {tech_id: {year:value}}}
    raw = {"npm":{}, "pypi":{}, "so":{}, "gh":{}}
    for s in specs:
        if only and s["id"] not in only: continue
        tid = s["id"]
        if s["npm"]:
            print(f"  npm   {tid:12s} <- {s['npm']}"); sys.stdout.flush()
            r = fetch_npm_yearly(s["npm"], args.offline)
            if r: raw["npm"][tid]=r
        if s["pypi"]:
            print(f"  pypi  {tid:12s} <- {s['pypi']}"); sys.stdout.flush()
            r = fetch_pypi_yearly(s["pypi"], args.offline)
            if r: raw["pypi"][tid]=r
        if s["so"]:
            print(f"  so    {tid:12s} <- {s['so']}"); sys.stdout.flush()
            r = fetch_so_yearly(s["so"], args.so_key, args.offline)
            if r: raw["so"][tid]=r
        if s["gh"] and args.gh_token:
            print(f"  gh    {tid:12s} <- {s['gh']}"); sys.stdout.flush()
            r = fetch_gh_yearly(s["gh"], args.gh_token, args.offline)
            if r: raw["gh"][tid]=r

    # 2. normalize each source to 0-100 by its own global max
    norm = {name: normalize_source(sd) for name,sd in raw.items() if sd}

    # 3. per specimen: blend -> derive params, else fall back to curated model
    out = []
    for s in specs:
        rec = {"id":s["id"],"name":s["name"],"cat":s["cat"],"birth":s["birth"],
               "parent":s["parent"],"epitaph":s["epitaph"]}
        blended = blend(norm, s["id"]) if norm else {}
        params  = derive_params(blended, s["birth"], s["id"])
        if params and len([y for y in params["series"] if params["series"][y]>3])>=3:
            # ensure derived peak year isn't before curated birth
            params["peak"] = max(params["peak"], s["birth"])
            rec.update(params)
            rec["source"] = "measured"
        else:
            rec.update(_curated_fallback(s["id"]))   # modelled curve
            rec["source"] = "modelled"
        out.append(rec)

    with open(OUT_JSON,"w") as f: json.dump(out,f,indent=1)
    n_meas = sum(1 for r in out if r.get("source")=="measured")
    print(f"\n  wrote {OUT_JSON}  ({n_meas}/{len(out)} specimens from measured data)")

    _rebuild_html(out)
    print(f"  wrote {OUT_HTML}")

# curated modelled parameters (mirror of the values baked into the template),
# used when a specimen has no usable live signal.
_CURATED = {
 "fortran":(1975,55,1990,None,"endangered"),"cobol":(1985,60,1995,None,"endangered"),
 "lisp":(1985,40,1995,None,"endangered"),"pascal":(1990,45,1998,2010,"extinct"),
 "c":(1990,85,2005,None,"extant"),"cpp":(2000,78,2012,None,"extant"),
 "objc":(2012,55,2015,2019,"extinct"),"java":(2008,90,2016,None,"extant"),
 "csharp":(2013,75,2018,None,"extant"),"swift":(2020,65,None,None,"extant"),
 "go":(2019,70,None,None,"extant"),"rust":(2024,68,None,None,"extant"),
 "kotlin":(2019,60,None,None,"extant"),"perl":(2000,65,2005,None,"endangered"),
 "php":(2009,80,2015,None,"extant"),"python":(2024,98,None,None,"extant"),
 "ruby":(2011,62,2016,None,"endangered"),"vb":(2000,55,2008,2020,"extinct"),
 "scala":(2015,48,2019,None,"endangered"),"haskell":(2015,30,None,None,"endangered"),
 "js":(2024,99,None,None,"extant"),"coffee":(2013,45,2015,2018,"extinct"),
 "ts":(2024,88,None,None,"extant"),"as":(2008,58,2012,2020,"extinct"),
 "prototype":(2008,40,2010,2013,"extinct"),"mootools":(2009,38,2011,2014,"extinct"),
 "jquery":(2013,92,2017,None,"endangered"),"backbone":(2013,42,2015,2018,"extinct"),
 "knockout":(2013,35,2016,2019,"extinct"),"angularjs":(2015,80,2017,2022,"extinct"),
 "angular":(2019,62,None,None,"extant"),"react":(2024,95,None,None,"extant"),
 "vue":(2021,70,None,None,"extant"),"ember":(2014,40,2017,None,"endangered"),
 "rails":(2012,72,2016,None,"endangered"),"django":(2020,75,None,None,"extant"),
 "flask":(2021,68,None,None,"extant"),"express":(2019,78,None,None,"extant"),
 "bootstrap":(2016,82,2020,None,"extant"),"silverlight":(2010,45,2013,2021,"extinct"),
 "flex":(2009,38,2012,2015,"extinct"),"grunt":(2014,50,2016,2019,"extinct"),
 "gulp":(2015,52,2018,2021,"extinct"),"webpack":(2019,80,2023,None,"endangered"),
 "vite":(2024,78,None,None,"extant"),"bower":(2014,40,2016,2017,"extinct"),
 "jqmobile":(2013,35,2015,2017,"extinct"),
}
def _curated_fallback(tid):
    peak,peakH,decline,death,status = _CURATED[tid]
    return dict(peak=peak,peakH=peakH,decline=decline,death=death,status=status)

def _rebuild_html(records):
    """Splice the measured DATA array into the template between the markers."""
    if not os.path.exists(TEMPLATE):
        print("  (template not found; skipping HTML rebuild)"); return
    tpl = open(TEMPLATE, encoding="utf-8").read()
    A,B = "/* @@FOSSIL_DATA_START@@", "/* @@FOSSIL_DATA_END@@ */"
    i, j = tpl.find(A), tpl.find(B)
    if i<0 or j<0:
        print("  (markers missing; skipping HTML rebuild)"); return
    block = ("/* @@FOSSIL_DATA_START@@  --  regenerated from live data "
             f"on {date.today().isoformat()} */\nconst DATA = "
             + json.dumps(records, ensure_ascii=False) + ";\n")
    new = tpl[:i] + block + tpl[j:]
    open(OUT_HTML,"w",encoding="utf-8").write(new)

if __name__ == "__main__":
    main()
