#!/usr/bin/env python3
"""
bigquery_pypi.py  --  full multi-year PyPI download history for the fossil record
=================================================================================
pypistats.org only exposes ~180 days. For a real decline/extinction curve you want
the whole history, which lives in Google's free public dataset:

    bigquery-public-data.pypi.file_downloads   (daily rows, 2016-01-01 -> present)

This script runs ONE grouped query for all the PyPI packages the fossil record
tracks and writes:

    cache/pypi_bq.json  =  { "<project>": { "<year>": <downloads>, ... }, ... }

fetch_fossil_data.py picks that file up automatically on its next run and uses it
in place of the pypistats fallback.

------------------------------------------------------------------------------
COST WARNING  (read this before running)
------------------------------------------------------------------------------
`file_downloads` is a very large table. The query below filters by
`file.project IN (...)`, but BigQuery still bills for the *timestamp partitions*
it scans, so restrict the years with --from / --to. Always --dry-run first: it
prints the estimated bytes (and $) without spending anything. BigQuery's free
tier is 1 TB of query processing per month.

------------------------------------------------------------------------------
SETUP
------------------------------------------------------------------------------
    pip install google-cloud-bigquery
    # auth (any one of):
    gcloud auth application-default login        # easiest for a laptop
    #   ...or set GOOGLE_APPLICATION_CREDENTIALS to a service-account json
    # you also need a GCP project with the BigQuery API enabled (billing on,
    # but the free 1 TB/month tier covers this if you bound the years).

USAGE
    python bigquery_pypi.py --project MY_GCP_PROJECT --dry-run
    python bigquery_pypi.py --project MY_GCP_PROJECT --from 2016 --to 2026
    python bigquery_pypi.py --project MY_GCP_PROJECT --packages django,flask,vue
"""
import argparse, json, os, sys

HERE      = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(HERE, "cache")
OUT       = os.path.join(CACHE_DIR, "pypi_bq.json")

# PyPI packages tracked by the fossil record (mirror of the `pypi` column in
# fetch_fossil_data.py's SPECIMENS). Extend freely.
DEFAULT_PACKAGES = ["django", "flask"]   # add any PyPI project you attach a `pypi` key to

QUERY = """
SELECT
  file.project              AS project,
  EXTRACT(YEAR FROM `timestamp`) AS yr,
  COUNT(*)                  AS downloads
FROM `bigquery-public-data.pypi.file_downloads`
WHERE file.project IN UNNEST(@packages)
  AND `timestamp` >= TIMESTAMP(@from_ts)
  AND `timestamp` <  TIMESTAMP(@to_ts)
GROUP BY project, yr
ORDER BY project, yr
"""

def human_bytes(n):
    for u in ["B","KB","MB","GB","TB","PB"]:
        if n < 1024: return f"{n:.2f} {u}"
        n /= 1024
    return f"{n:.2f} EB"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="your GCP billing/project id")
    ap.add_argument("--packages", help="comma list (default: DEFAULT_PACKAGES)")
    ap.add_argument("--from", dest="yfrom", type=int, default=2016)
    ap.add_argument("--to",   dest="yto",   type=int, default=2027)
    ap.add_argument("--dry-run", action="store_true",
                    help="estimate bytes/cost only; run nothing, spend nothing")
    args = ap.parse_args()

    try:
        from google.cloud import bigquery
    except ImportError:
        sys.exit("Missing dependency. Run:  pip install google-cloud-bigquery")

    pkgs = (args.packages.split(",") if args.packages else DEFAULT_PACKAGES)
    pkgs = [p.strip().lower() for p in pkgs if p.strip()]
    client = bigquery.Client(project=args.project)

    params = [
        bigquery.ArrayQueryParameter("packages", "STRING", pkgs),
        bigquery.ScalarQueryParameter("from_ts", "STRING", f"{args.yfrom}-01-01 00:00:00"),
        bigquery.ScalarQueryParameter("to_ts",   "STRING", f"{args.yto}-01-01 00:00:00"),
    ]

    # 1. dry run first -> show the bill before you pay it
    dry_cfg = bigquery.QueryJobConfig(query_parameters=params, dry_run=True, use_query_cache=False)
    job = client.query(QUERY, job_config=dry_cfg)
    gib = job.total_bytes_processed
    # BigQuery on-demand pricing ~ $6.25 / TiB (check current pricing for your region)
    usd = job.total_bytes_processed / (1024**4) * 6.25
    print(f"scan estimate: {human_bytes(gib)}  (~${usd:.2f}; free tier = 1 TiB/month)")
    print(f"packages ({len(pkgs)}): {', '.join(pkgs)}   years: {args.yfrom}-{args.yto-1}")
    if args.dry_run:
        print("dry run only -- nothing was executed."); return

    # 2. real run
    cfg = bigquery.QueryJobConfig(query_parameters=params)
    rows = client.query(QUERY, job_config=cfg).result()
    out = {}
    for r in rows:
        out.setdefault(r["project"], {})[str(r["yr"])] = int(r["downloads"])

    os.makedirs(CACHE_DIR, exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    total = sum(sum(s.values()) for s in out.values())
    print(f"wrote {OUT}: {len(out)} packages, {total:,} downloads across {args.yfrom}-{args.yto-1}")
    print("now run:  python fetch_fossil_data.py   (it will use this history automatically)")

if __name__ == "__main__":
    main()
