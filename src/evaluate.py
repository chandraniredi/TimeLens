"""Run the pre-specified payroll extension. See PROTOCOL.md for the estimands."""
import argparse
from hashlib import sha256
from pathlib import Path
from statistics import fmean

from audit import ROOT, save, require
from extended_audit import archive, lineage, START, STOP
from operational import replay_period


def evaluate(out):
    data = archive()
    fs, traces, decisions = replay_period(data, START, STOP)
    file = out/"forecasts.csv"
    save(file, fs)
    digest = sha256(file.read_bytes()).hexdigest()
    (out/"forecast.sha256").write_text(digest+"  forecasts.csv\n", encoding="ascii")
    print(f"Saved {len(fs)} origin forecasts before joining outcomes. SHA-256 {digest}")

    # Evaluation sees all vintages. It cannot select which forecasts get made.
    from diagnostic import score, summarize
    from reference import crosscheck
    from influence import influence
    errors, cells = score(data, fs, START, STOP)
    n, residual = crosscheck(fs, traces, cells)
    print(f"Cross-checked {n} prediction entries and 24 choices. Max deviation {residual:.3g}k.")
    tables = summarize(fs, errors, cells)
    changes = sum(r["original_choice"] != r["refreshed_choice"] for r in tables["annual"])
    policy = [dict(n_months=len(errors), n_years=len(tables["annual"]), switches=changes,
                   reversals=sum(r["comparison"]=="reversal" for r in errors),
                   ties=sum(r["comparison"]=="tie" for r in errors),
                   original_mae_k=fmean(r["original_k"] for r in errors),
                   refreshed_mae_k=fmean(r["refreshed_k"] for r in errors),
                   gap_k=fmean(r["gap_k"] for r in errors))]
    tables["influence"] = influence(data, fs, errors, cells, START)
    tables.update(ledger=lineage(data), validation=traces, decisions=decisions,
                  errors=errors, paired=cells, policy=policy)
    for name, rows in tables.items():
        save(out/f"{name}.csv", rows)
    require(sha256(file.read_bytes()).hexdigest() == digest, "Forecast file changed")
    print(f"Annual choices differ {changes}/12. Mean forward gap {policy[0]['gap_k']:+.3f}k.")
    print(f"Primary Ridge MAE difference {tables['contrasts'][0]['loss_total_k']:+.3f}k.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"reproduced"/"extension")
    evaluate(parser.parse_args().out)
