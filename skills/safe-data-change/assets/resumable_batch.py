#!/usr/bin/env python3
"""Example data script: dry run by default, resumable, batched, one result per line.

  resumable_batch.py run                 dry run: logs planned writes, changes nothing
  resumable_batch.py run --limit 1       dry run on one item
  resumable_batch.py run --write         real run
  resumable_batch.py selftest            prove dry run, resume and empty-result handling

For a real job, copy this file, set the paths below, and replace process() and apply_batch().
Input is JSON Lines, one object with an "id" per line.
A result is saved when its batch lands. Use --batch 1 for slow or paid work.
apply_batch() must be idempotent: a crash mid-batch reruns that whole batch.
A dry run still calls process() on every item. When process() costs money, dry run with --limit.
"""
import argparse
import json
import os
import sys
import tempfile
from typing import Callable, Optional

INPUT_PATH = "input.jsonl"
OUTPUT_DIR = "out"
BATCH_SIZE = 100
RETRIES = 2
PROGRESS_EVERY = 10

Result = Optional[dict]


class EmptyResult(Exception):
    """A result that should never be empty. It is an error, never saved."""


def process(item: dict) -> Result:
    """Replace. Return the fields to write, None when the record is not found."""
    raise NotImplementedError("replace process() with the real lookup or transform")


def apply_batch(results: list) -> None:
    """Replace. Write only the fields in each result, as one bulk statement."""
    raise NotImplementedError("replace apply_batch() with the real bulk write")


def paths(out_dir: str) -> dict:
    names = ("results", "not_found", "errors", "plan")
    return {n: os.path.abspath(os.path.join(out_dir, n + ".jsonl")) for n in names}


def read_ids(path: str) -> set:
    if not os.path.exists(path):
        return set()
    with open(path) as f:
        return {json.loads(line)["id"] for line in f if line.strip()}


def append(path: str, row: dict) -> None:
    with open(path, "a") as f:
        f.write(json.dumps(row) + "\n")


def process_with_retry(item: dict, process_fn: Callable) -> Result:
    for attempt in range(RETRIES + 1):
        try:
            result = process_fn(item)
            if result is not None and not result:
                raise EmptyResult(f"empty result for {item['id']}")
            return result
        except NotImplementedError:
            raise
        except Exception:
            if attempt == RETRIES:
                raise


def run(input_path: str, out_dir: str, write: bool, limit: Optional[int] = None,
        batch_size: int = BATCH_SIZE, process_fn: Callable = process,
        apply_fn: Callable = apply_batch) -> dict:
    if not os.path.isfile(input_path):
        sys.exit(f"input not found: {os.path.abspath(input_path)}")
    os.makedirs(out_dir, exist_ok=True)
    p = paths(out_dir)
    finished = read_ids(p["results"]) | read_ids(p["not_found"])
    if not write and os.path.exists(p["plan"]):
        os.remove(p["plan"])
    with open(input_path) as f:
        total = sum(1 for line in f if line.strip())
    counts = {"done": 0, "not_found": 0, "errors": 0, "skipped": 0, "not_attempted": 0}
    print(f"{'WRITE' if write else 'DRY RUN'} input={os.path.abspath(input_path)} total={total}")
    print("outputs:", *p.values(), sep="\n  ")
    batch = []

    def flush() -> None:
        if write and batch:
            apply_fn([r for _, r in batch])
            for item_id, r in batch:
                append(p["results"], {"id": item_id, "result": r})
        counts["done"] += len(batch)
        batch.clear()

    attempted = 0
    with open(input_path) as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            if item["id"] in finished:
                counts["skipped"] += 1
                continue
            if limit is not None and attempted >= limit:
                counts["not_attempted"] += 1
                continue
            finished.add(item["id"])
            attempted += 1
            try:
                result = process_with_retry(item, process_fn)
            except NotImplementedError:
                raise
            except Exception as e:
                counts["errors"] += 1
                if write:
                    append(p["errors"], {"id": item["id"], "error": repr(e)})
            else:
                if result is None:
                    counts["not_found"] += 1
                    if write:
                        append(p["not_found"], {"id": item["id"]})
                else:
                    if not write:
                        append(p["plan"], {"id": item["id"], "would_write": result})
                    batch.append((item["id"], result))
                    if len(batch) >= batch_size:
                        flush()
            if attempted % PROGRESS_EVERY == 0:
                print("progress", counts, f"pending_batch={len(batch)} of {total}")
    flush()
    open_errors = read_ids(p["errors"]) - read_ids(p["results"]) - read_ids(p["not_found"])
    print("final", counts, f"of {total}, open errors={len(open_errors)}")
    assert sum(counts.values()) == total, "counts do not add up to the input size"
    return counts


def selftest() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.jsonl")
        out = os.path.join(tmp, "out")
        with open(src, "w") as f:
            for i in range(1, 6):
                f.write(json.dumps({"id": str(i)}) + "\n")
        seen, writes = [], []

        def fake_process(item: dict) -> Result:
            seen.append(item["id"])
            return {"3": {}, "4": None}.get(item["id"], {"score": int(item["id"])})

        def no_apply(results: list) -> None:
            raise AssertionError("a dry run must not write")

        dry = run(src, out, write=False, process_fn=fake_process, apply_fn=no_apply)
        assert not os.path.exists(paths(out)["results"]), "dry run must not mark items done"
        assert not os.path.exists(paths(out)["errors"])
        assert dry["done"] == 3 and dry["errors"] == 1 and dry["not_found"] == 1

        one = run(src, out, write=True, limit=1, process_fn=fake_process, apply_fn=writes.extend)
        assert one["done"] == 1 and one["not_attempted"] == 4 and len(writes) == 1

        rest = run(src, out, write=True, batch_size=2, process_fn=fake_process, apply_fn=writes.extend)
        assert rest["skipped"] == 1 and rest["done"] == 2 and rest["errors"] == 1
        assert "3" not in read_ids(paths(out)["results"]), "an empty result must not be saved"
        assert read_ids(paths(out)["errors"]) == {"3"}

        seen.clear()
        writes.clear()
        again = run(src, out, write=True, process_fn=fake_process, apply_fn=writes.extend)
        assert set(seen) == {"3"}, "a rerun retries only errors"
        assert not writes and again["skipped"] == 4

        with open(src, "a") as f:
            f.write(json.dumps({"id": "6"}) + "\n" + json.dumps({"id": "6"}) + "\n")
        seen.clear()
        dup = run(src, out, write=True, process_fn=fake_process, apply_fn=writes.extend)
        assert seen.count("6") == 1 and dup["skipped"] == 5, "a duplicate id is processed once"
    print("selftest OK")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run", help="dry run unless --write")
    r.add_argument("--write", action="store_true", help="really write")
    r.add_argument("--limit", type=int, help="process at most N unfinished items")
    r.add_argument("--batch", type=int, default=BATCH_SIZE)
    sub.add_parser("selftest")
    args = ap.parse_args()
    if args.cmd == "run":
        run(INPUT_PATH, OUTPUT_DIR, args.write, args.limit, args.batch)
    elif args.cmd == "selftest":
        selftest()
    else:
        ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
