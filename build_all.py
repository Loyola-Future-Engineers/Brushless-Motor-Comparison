#!/usr/bin/env python3
"""Rebuild every motor folder, the test rig and the comparison.

    python build_all.py            # all ten motors + rig + comparison (about 10 min on 4 cores)
    python build_all.py M03 M08    # selected motors, then the comparison
    python build_all.py --compare  # comparison only (from M*/data/summary.json)
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from motorlib.catalog import SPECS  # noqa: E402

SLUGS = [s["slug"] for s in SPECS]


def _one(slug):
    import warnings
    warnings.filterwarnings("ignore")
    from motorlib.build import build
    t = time.time()
    return slug, build(slug, log=lambda *a: None), time.time() - t


def main(argv):
    only = [a for a in argv if not a.startswith("-")]
    todo = [s for s in SLUGS if not only or s[:3] in only]
    if "--compare" not in argv:
        with ProcessPoolExecutor(max_workers=4) as ex:
            for slug, s, dt in ex.map(_one, todo):
                print(f"{slug:26s} Kv {s['Kv']:6.0f}  eff_pk {s['eff_peak_111'] * 100:4.1f} %  limit {s['rpm_limit']:5.0f} rpm  "
                      f"cost ${s['cost_cad']:.2f}  interference {list(s['interference'].values())}  ({dt:.0f} s)", flush=True)
    from motorlib.compare import compare
    summaries = [json.loads((ROOT / s / "data" / "summary.json").read_text()) for s in SLUGS if (ROOT / s / "data" / "summary.json").exists()]
    compare(summaries, ROOT)
    print("comparison written")


if __name__ == "__main__":
    main(sys.argv[1:])
