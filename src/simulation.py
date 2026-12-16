"""Synthetic pilot: forecast bin fill, recover missing readings, route safely on a simulated graph."""
import random
import heapq
from dataclasses import dataclass

@dataclass(frozen=True)
class Bin:
    node: int
    history: tuple
    actual: float


def scenario(seed=42, missing=0.3, flood=0.2, size=6):
    if not (0 <= missing <= 1 and 0 <= flood <= 1 and size >= 3):
        raise ValueError('Invalid scenario parameters')
    rng = random.Random(seed)
    graph = {i: {} for i in range(size * size)}
    for i in graph:
        for j in (i+1, i+size):
            if j not in graph or (j == i+1 and i//size != j//size):
                continue
            if rng.random() >= flood:
                graph[i][j] = graph[j][i] = 1.0
    bins = []
    for i in rng.sample(list(range(1, size*size)), min(20,size*size-1)):
        start, rate = rng.uniform(5,65), rng.uniform(3,12)
        values = [min(100,max(0,start+t*rate+rng.uniform(-3,3))) for t in range(5)]
        history = tuple(None if rng.random()<missing else v for v in values[:4])
        bins.append(Bin(i,history,values[4]))
    return graph,bins


def forecast(history, fallback=50.0):
    observed = [(i,x) for i,x in enumerate(history) if x is not None]
    if not observed:
        return fallback
    first,last = observed[0],observed[-1]
    slope = (last[1]-first[1])/(last[0]-first[0]) if last[0]>first[0] else 0
    return min(100,max(0,last[1]+slope*(len(history)-last[0])))


def distances(graph, source):
    d={source:0.0}; q=[(0.0,source)]
    while q:
        cost,u=heapq.heappop(q)
        if cost!=d[u]: continue
        for v,w in graph[u].items():
            new=cost+w
            if new<d.get(v,float('inf')):
                d[v]=new; heapq.heappush(q,(new,v))
    return d


def plan(graph, scores, budget=24, threshold=70, depot=0):
    """Greedy priority/distance routing with a guaranteed return within budget."""
    remaining={n for n,s in scores.items() if s>=threshold and n!=depot}
    home=distances(graph,depot); current=depot; length=0.0; stops=[]
    while remaining:
        d=distances(graph,current)
        feasible=[n for n in remaining if length+d.get(n,float('inf'))+home.get(n,float('inf'))<=budget]
        if not feasible: break
        n=max(feasible,key=lambda n:(scores[n]/max(d[n],1e-9),-n))
        length+=d[n]; stops.append(n); remaining.remove(n); current=n
    return stops,length+home[current]


def evaluate(graph,bins,method,budget=24,threshold=70):
    if method=='predictive': scores={b.node:forecast(b.history) for b in bins}
    elif method=='last_observed': scores={b.node:next((v for v in reversed(b.history) if v is not None),50.0) for b in bins}
    elif method=='oracle': scores={b.node:b.actual for b in bins}
    else: raise ValueError('Unknown method')
    stops,length=plan(graph,scores,budget,threshold)
    urgent={b.node for b in bins if b.actual>=threshold}
    collected=set(stops); hits=len(urgent & collected)
    return {'method':method,'distance':length,'stops':len(stops),'urgent_total':len(urgent),'urgent_served':hits,'urgent_recall':hits/len(urgent) if urgent else None,'fill_mae':sum(abs(scores[b.node]-b.actual) for b in bins)/len(bins),'unreachable_urgent':len(urgent-set(distances(graph,0)))}
