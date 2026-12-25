"""Exploratory candidate-set check. Does not write to the four-rule study."""
from statistics import fmean, median

from audit import cutoff, month, require
from extended_audit import START, STOP, archive
from models import History, POLICIES, predict, select


def median12(history, target, version):
    """Always use the preceding 12 reference months, even when refreshing."""
    require(version in ("first", "latest"), "Unknown median policy")
    release = 1 if version == "first" else None
    return median(history.get(i, release).value for i in range(target-12, target))


def comparison(ledger):
    cases = ("original_pool", "first", "latest")
    annual = []
    for start in range(START, STOP, 12):
        decision = History(ledger, cutoff(ledger, start))
        original, scores, _ = select(ledger, start)
        choices = {"original_pool": original}
        validation = range(start-24, start)
        origins = {i: History(ledger, cutoff(ledger, i)) for i in validation}
        for version in cases[1:]:
            choices[version] = {}
            for policy in POLICIES:
                # The current validation target never enters its own rolling window.
                mae = fmean(abs(median12(origins[i] if policy == "original" else decision,
                                         i, version) - decision.get(i, 1).value)
                            for i in validation)
                # Append the median last in the original deterministic tie order.
                best = original[policy]
                choices[version][policy] = "median12" if mae < scores[policy][best] else best

        # Forward predictions use information at each monthly cutoff under both policies.
        forward = {}
        for t in range(start, start+12):
            h = History(ledger, cutoff(ledger, t))
            forward[t] = {**predict(h, t),
                          **{version: median12(h, t, version) for version in cases[1:]}}
        outcomes = {e.index: e.value for e in ledger
                    if e.release == 1 and start <= e.index < start+12}
        for case, pair in choices.items():
            row = {"year": month(start)[:4], "case": case}
            for policy in POLICIES:
                name = pair[policy]
                key = case if name == "median12" else name
                row[policy] = name
                row[policy+"_mae_k"] = fmean(abs(f[key]-outcomes[t]) for t, f in forward.items())
            annual.append(row)
    return annual


def summarize(rows):
    for case in dict.fromkeys(r["case"] for r in rows):
        group = [r for r in rows if r["case"] == case]
        changed = [r["year"] for r in group if r["original"] != r["refreshed"]]
        chosen = sum(r[p] == "median12" for r in group for p in POLICIES)
        gap = fmean(r["refreshed_mae_k"]-r["original_mae_k"] for r in group)
        yield case, changed, chosen, gap


if __name__ == "__main__":
    rows = comparison(archive())
    for r in rows:
        print(r["case"], r["year"], r["original"], r["refreshed"],
              f'{r["original_mae_k"]:.4f}', f'{r["refreshed_mae_k"]:.4f}')
    for case, years, count, gap in summarize(rows):
        print(case, "disagreements", years, "median choices", count, "MAE gap (k)", f"{gap:+.6f}")
