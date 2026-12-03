"""Genetic algorithm for the grid-path problem (no external libraries).
Run:  python ga.py   -> prints a quick demo run."""
import random
from collections import deque

GRID = ["S.......",
        ".11.....",
        "..1..11.",
        "..1...1.",
        "....1.1.",
        "11..1...",
        "........",
        ".......G"]
R, C = len(GRID), len(GRID[0])
START, GOAL = (0, 0), (R - 1, C - 1)
WALL = {(r, c) for r in range(R) for c in range(C) if GRID[r][c] == '1'}
MOVES = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
GENES = 'UDLR'
L = 30  # chromosome length

# BFS distance to goal (true path distance, walls respected)
DIST = {GOAL: 0}
_q = deque([GOAL])
while _q:
    r, c = _q.popleft()
    for dr, dc in MOVES.values():
        n = (r + dr, c + dc)
        if 0 <= n[0] < R and 0 <= n[1] < C and n not in WALL and n not in DIST:
            DIST[n] = DIST[(r, c)] + 1
            _q.append(n)
DMAX = DIST[START]  # 14 = shortest path
FMAX = 10 * DMAX + 100 + 5 * (L - DMAX)


def simulate(ch):
    pos, invalid, t = START, 0, None
    path = [pos]
    for i, g in enumerate(ch):
        dr, dc = MOVES[g]
        n = (pos[0] + dr, pos[1] + dc)
        if 0 <= n[0] < R and 0 <= n[1] < C and n not in WALL:
            pos = n
        else:
            invalid += 1
        path.append(pos)
        if pos == GOAL:
            t = i + 1
            break
    return pos, invalid, t, path


def fitness(ch):
    pos, invalid, t, _ = simulate(ch)
    f = 10 * (DMAX - DIST[pos]) - invalid
    if t is not None:
        f += 100 + 5 * (L - t)
    return f


# ---------- selection ----------
def shifted(fits):
    m = min(fits)
    return [f - m + 1 for f in fits]


def sel_roulette(pop, fits, rng, n):
    return rng.choices(pop, weights=shifted(fits), k=n)


def sel_tournament(pop, fits, rng, n, k=3):
    out = []
    for _ in range(n):
        idx = rng.sample(range(len(pop)), k)
        out.append(pop[max(idx, key=lambda i: fits[i])])
    return out


def sel_rank(pop, fits, rng, n):
    order = sorted(range(len(pop)), key=lambda i: fits[i])
    w = [0] * len(pop)
    for rank, i in enumerate(order):
        w[i] = rank + 1
    return rng.choices(pop, weights=w, k=n)


def sel_sus(pop, fits, rng, n):
    w = shifted(fits)
    step = sum(w) / n
    ptr = rng.uniform(0, step)
    out, cum, i = [], w[0], 0
    for j in range(n):
        p = ptr + j * step
        while cum < p and i < len(w) - 1:
            i += 1
            cum += w[i]
        out.append(pop[i])
    rng.shuffle(out)
    return out


def sel_truncation(pop, fits, rng, n, frac=0.5):
    order = sorted(range(len(pop)), key=lambda i: -fits[i])
    top = [pop[i] for i in order[:max(2, int(len(pop) * frac))]]
    return [rng.choice(top) for _ in range(n)]


SELECTIONS = {'Roulette': sel_roulette, 'Tournament (k=3)': sel_tournament,
              'Rank': sel_rank, 'SUS': sel_sus, 'Truncation (50%)': sel_truncation}


# ---------- crossover / mutation ----------
def cx_one(a, b, rng):
    p = rng.randint(1, L - 1)
    return a[:p] + b[p:], b[:p] + a[p:]


def cx_two(a, b, rng):
    p, q = sorted(rng.sample(range(1, L), 2))
    return a[:p] + b[p:q] + a[q:], b[:p] + a[p:q] + b[q:]


def cx_uniform(a, b, rng):
    m = [rng.random() < 0.5 for _ in range(L)]
    return ([x if k else y for x, y, k in zip(a, b, m)],
            [y if k else x for x, y, k in zip(a, b, m)])


def mutate(ch, pm, rng):
    return [rng.choice(GENES) if rng.random() < pm else g for g in ch]


# ---------- main GA ----------
def run_ga(seed, pop_size=100, max_gen=100, pm=0.03, pc=0.9, select=sel_tournament,
           cx=cx_two, elite=2, patience=None):
    rng = random.Random(seed)
    pop = [[rng.choice(GENES) for _ in range(L)] for _ in range(pop_size)]
    hist_best, hist_avg = [], []
    best, best_f, stale = None, -10**9, 0
    for gen in range(max_gen + 1):
        fits = [fitness(c) for c in pop]
        bi = max(range(pop_size), key=lambda i: fits[i])
        hist_best.append(fits[bi])
        hist_avg.append(sum(fits) / pop_size)
        if fits[bi] > best_f:
            best, best_f, stale = pop[bi][:], fits[bi], 0
        else:
            stale += 1
        if best_f >= FMAX or (patience and stale >= patience) or gen == max_gen:
            break
        order = sorted(range(pop_size), key=lambda i: -fits[i])
        nxt = [pop[i][:] for i in order[:elite]]          # elitism
        while len(nxt) < pop_size:
            pa, pb = select(pop, fits, rng, 2)
            if rng.random() < pc:
                ca, cb = cx(pa, pb, rng)
            else:
                ca, cb = pa[:], pb[:]
            nxt.append(mutate(ca, pm, rng))
            if len(nxt) < pop_size:
                nxt.append(mutate(cb, pm, rng))
        pop = nxt
    return best, best_f, hist_best, hist_avg


def padded(hist, n):
    return hist + [hist[-1]] * (n + 1 - len(hist))


# ---------- experiments ----------
def sweep(configs, seed0, runs, gens):
    series, rows = [], []
    for label, kw in configs:
        curves, gl = [], []
        for s in range(runs):
            _, f, hb, _ = run_ga(seed=seed0 + s, max_gen=gens, **kw)
            curves.append(padded(hb, gens))
            if f >= FMAX:
                gl.append(len(hb) - 1)
        mean = [sum(c[i] for c in curves) / runs for i in range(gens + 1)]
        series.append((label, mean))
        rows.append((label, len(gl), sum(gl) / len(gl) if gl else None, mean[-1]))
    return series, rows


if __name__ == '__main__':
    best, bf, hb, _ = run_ga(seed=7, max_gen=200, patience=60)
    print('best chromosome:', ''.join(best))
    print('fitness', bf, 'of', FMAX, 'after', len(hb) - 1, 'generations')
