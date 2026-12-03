# Extended analyses for the ICSIE revision. Imports experiment.py unchanged.
import csv, random, statistics, json
from pathlib import Path
import experiment as E
P = Path(__file__).parent

def split(rows):
    return [r for r in rows if r['split'] == 'validation'], [r for r in rows if r['split'] == 'test']

def tier_means(t):
    return [sum(r['p' + str(k)] for r in t) / len(t) for k in range(3)]

def baseline(m, cost):
    """Expected success of a query-blind random mixture of adjacent tiers at a given mean cost."""
    if cost >= 3: return m[1] + (m[2] - m[1]) * (cost - 3) / 7.0
    return m[0] + (m[1] - m[0]) * (cost - 1) / 2.0

def mean_ci(xs):
    m = statistics.mean(xs); sd = statistics.stdev(xs); return m, 1.96 * sd / len(xs) ** .5

def policies(rows, budget=4):
    v, t = split(rows); m = tier_means(t)
    a, b = E.fit(v, 'score', budget); chs = [E.choose(r['score'], a, b) for r in t]
    al, bl = E.fit(v, 'length', budget); chl = [E.choose(r['length'], al, bl) for r in t]
    for r in rows: r['d'] = r['difficulty']
    ao, bo = E.fit(v, 'd', budget); cho = [E.choose(r['d'], ao, bo) for r in t]
    out = {}
    for name, ch in [('feature', chs), ('length', chl), ('oracle', cho)]:
        c, p = E.metric(t, ch); out[name] = dict(cost=c, success=p, excess=p - baseline(m, c))
    return out, t, chs, m

def main():
    res = {}
    # ---- primary seed with 1000 shuffles
    rows = E.generate(2026); pol, t, chs, m = policies(rows)
    rng = random.Random(71); ps = []
    for _ in range(1000):
        ch = chs[:]; rng.shuffle(ch); ps.append(E.metric(t, ch)[1])
    n = len(t); k = round((pol['feature']['cost'] - 3) / 7.0 * n); ps2 = []
    for _ in range(1000):
        ch = [2] * k + [1] * (n - k); rng.shuffle(ch); ps2.append(E.metric(t, ch)[1])
    res['primary'] = dict(policies=pol, tier_means=m, rand_matched_mean=statistics.mean(ps), rand_matched_sd=statistics.pstdev(ps),
                          rand_ml_mean=statistics.mean(ps2), rand_ml_sd=statistics.pstdev(ps2), rand_ml_cost=E.metric(t, [2]*k + [1]*(n-k))[0],
                          baseline_at_feature_cost=baseline(m, pol['feature']['cost']), baseline_at_length_cost=baseline(m, pol['length']['cost']))
    # ---- 30 generator seeds
    per = []
    for s in range(1, 31):
        pl, tt, cc, mm = policies(E.generate(s))
        per.append(dict(seed=s, feat_cost=pl['feature']['cost'], feat_succ=pl['feature']['success'], feat_excess=pl['feature']['excess'],
                        len_cost=pl['length']['cost'], len_succ=pl['length']['success'], len_excess=pl['length']['excess'],
                        oracle_cost=pl['oracle']['cost'], oracle_succ=pl['oracle']['success'], oracle_excess=pl['oracle']['excess']))
    with open(P / 'multiseed.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=per[0]); w.writeheader(); w.writerows(per)
    ms = {key: mean_ci([x[key] for x in per]) for key in per[0] if key != 'seed'}
    res['multiseed'] = ms
    res['multiseed_wins'] = dict(feat_pos_excess=sum(x['feat_excess'] > 0 for x in per), len_neg_excess=sum(x['len_excess'] < 0 for x in per),
                                 feat_gt_len_excess=sum(x['feat_excess'] > x['len_excess'] for x in per))
    # ---- leave-families-out: thresholds fit on 12 families, evaluated on 4 unseen families
    rows = E.generate(2026); fams = list(range(16)); random.Random(5).shuffle(fams); folds = [fams[i::4] for i in range(4)]
    agg = {k: 0.0 for k in ['fc', 'fs', 'fe', 'lc', 'ls', 'le']}; N = 0
    for fold in folds:
        tr = [r for r in rows if r['family'] not in fold]; te = [r for r in rows if r['family'] in fold]; mm = tier_means(te)
        a, b = E.fit(tr, 'score', 4); al, bl = E.fit(tr, 'length', 4)
        c1, p1 = E.metric(te, [E.choose(r['score'], a, b) for r in te]); c2, p2 = E.metric(te, [E.choose(r['length'], al, bl) for r in te])
        w_ = len(te); N += w_
        for key, val in [('fc', c1), ('fs', p1), ('fe', p1 - baseline(mm, c1)), ('lc', c2), ('ls', p2), ('le', p2 - baseline(mm, c2))]: agg[key] += val * w_
    res['lfo'] = {k: v / N for k, v in agg.items()}
    (P / 'extended_summary.json').write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=1))
if __name__ == '__main__': main()
