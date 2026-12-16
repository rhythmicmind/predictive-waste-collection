"""Run a deterministic experiment grid and export raw and aggregate CSVs."""
import argparse,csv,statistics
from pathlib import Path
from .simulation import scenario,evaluate

def main():
    p=argparse.ArgumentParser(); p.add_argument('--seeds',type=int,default=30); p.add_argument('--output',type=Path,default=Path('results')); a=p.parse_args()
    if a.seeds<1: p.error('--seeds must be positive')
    a.output.mkdir(parents=True,exist_ok=True); rows=[]; summary=[]
    for missing in (0,.3,.6):
        for flood in (0,.2,.4):
            group=[]
            for seed in range(a.seeds):
                graph,bins=scenario(seed,missing,flood)
                for method in ('last_observed','predictive','oracle'):
                    group.append(dict(seed=seed,missing=missing,flood=flood,**evaluate(graph,bins,method)))
            rows.extend(group)
            for method in ('last_observed','predictive','oracle'):
                subset=[r for r in group if r['method']==method]
                item={'missing':missing,'flood':flood,'method':method,'runs':len(subset)}
                for k in ('distance','stops','urgent_total','urgent_served','urgent_recall','fill_mae','unreachable_urgent'):
                    vals=[r[k] for r in subset if r[k] is not None]; item['mean_'+k]=statistics.mean(vals) if vals else None
                summary.append(item)
    for name,records in [('runs.csv',rows),('summary.csv',summary)]:
        with (a.output/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    print(f'Exported {len(rows)} runs and {len(summary)} aggregate rows')
if __name__=='__main__': main()
