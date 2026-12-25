"""Optional second calculation. Uses NumPy and the BLS table, without importing the study."""
from pathlib import Path
import csv
import numpy as np

root = Path(__file__).resolve().parents[1]


def read(path):
    with (root/path).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def calculate(t, refresh_as_of=None):
    # Month index 0 = January 2004. An estimate k of month i is first visible
    # in report number i+k-1 (zero-based), and the selection report is S-1.
    idx = np.arange(2,t+1)
    def lag_column(j):
        lag = idx-j
        rank = j if refresh_as_of is None else np.minimum(3,refresh_as_of-lag)
        return changes[lag,rank-1]
    features = np.column_stack((lag_column(1),lag_column(2)))
    X = features[:-1]
    y = changes[idx[:-1],0]
    ar = np.linalg.lstsq(np.column_stack((np.ones(len(y)),X[:,0])), y,rcond=None)[0]
    z = (features-X.mean(axis=0)) / X.std(axis=0)
    # Independent numerical solve via square-root penalty rows, free intercept.
    A = np.column_stack([np.ones(len(y)), z[:-1]])
    penalty = np.diag([0,np.sqrt(0.1*len(y)),np.sqrt(0.1*len(y))])
    ridge = np.linalg.lstsq(np.vstack([A,penalty]),np.r_[y,0,0,0],rcond=None)[0]
    return [features[-1,0],features[-1].mean(),np.r_[1,features[-1,0]]@ar,
            np.r_[1,z[-1]]@ridge]


if __name__=="__main__":
    table=read("data/revisions.csv")
    changes=np.array([[r[k+"_k"] for k in ("first","second","third")] for r in table],float)
    rules = ["persistence","mean2","ar1","ridge2"]
    forecasts=read("results/forecasts.csv")
    validation=read("results/validation.csv")
    summary=read("results/annual.csv")
    assert (len(forecasts),len(validation),len(summary)) == (36,288,3)
    checks=[]
    for ix,row in enumerate(summary):
        start=72+12*ix
        choices=[]
        for policy,cut in [("original",None),("refreshed",start)]:
            estimates=np.array([calculate(t,cut) for t in range(start-24,start)])
            scores=abs(estimates-changes[start-24:start,0:1]).mean(axis=0)
            choices.append(scores.argmin())
            assert rules[choices[-1]]==row[policy+"_choice"]
            for i,months in enumerate(estimates):
                for j,value in enumerate(months):
                    point=validation[ix*96+i*4+j]
                    assert point['validation_month']==table[start-24+i]['month'] and point['model']==rules[j]
                    checks.append(abs(value-float(point[policy+"_k"])))
        ff=np.array([calculate(t) for t in range(start,start+12)])
        for i,values in enumerate(ff):
            r=forecasts[12*ix+i]
            assert r["month"] == table[start+i]["month"]
            checks.extend(abs(np.array([float(r[m]) for m in rules])-values))
        losses=abs(ff-changes[start:start+12,0:1]).mean(axis=0)
        np.testing.assert_allclose(losses,[float(row[m]) for m in rules],rtol=0,atol=1e-9)
        np.testing.assert_allclose(losses[choices[1]]-losses[choices[0]],float(row["gap_k"]),rtol=0,atol=1e-9)
    assert len(checks)==720 and np.isfinite(checks).all() and max(checks)<1e-9
    print("Matched 720 forecast entries, six choices and three gaps. Largest absolute difference in thousands:",max(checks))
