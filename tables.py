"""Build the tables and plots exclusively from the versioned, auditable results."""
import argparse
import csv
from pathlib import Path

from figures import complexity, curve, composition_curve
from report import ROOT, TEST_ROWS, fmt, read

MODES = ('strict', 'route', 'gray')


def long_table(folder, sizes):
    totals = {}
    with (folder/'rules.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['size_M', 'site', 'arm', 'recovery', 'numeric_constants', 'loc', 'recovery_vs_zero',
                      'discrete_choices', 'lo', 'hi', 'gap', 'vs_uniform', 'weak', 'outcome',
                      'local_rule', 'routing_rule'])
        for m in sizes:
            with (folder/str(m)/'components.csv').open() as source:
                rows = list(csv.DictReader(source))
            for mode in MODES:
                fit = [r for r in rows if r['site'] != 'joint' and r[mode]]
                keys = [mode + '_' + k for k in ('constants','loc','choices')]
                totals[m,mode] = tuple(sum(int(r[k]) for r in fit if '.mlp' not in r['site'])
                                       for k in keys)
                for r in fit:
                    out.writerow([m, r['site'], mode, r[mode+'_recovery'], r[keys[0]], r[keys[1]], r[mode+'_vs_zero'], r[keys[2]],
                                  r[mode+'_recovery_lo'], r[mode+'_recovery_hi'], r['gap'],
                                  r['vs_uniform'] if mode=='route' else '', r['weak'], r['outcome'],
                                  r['fit_write'] if mode!='route' else '', r['fit_route']])
    return totals


def val(v, digits=3):
    return '—' if v[0] is None else f'{v[0]:.{digits}f}'


def pct(v):
    return '—' if v[0] is None else f'{100*v[0]:.1f}'


def build(folder, sizes):
    summaries = [read(folder/str(m)/'summary.json') for m in sizes]
    totals = long_table(folder, sizes)
    complexity(folder, sizes)
    complete = all('matched' in s for s in summaries)
    if complete:
        curve(folder, summaries, 'matched')
        curve(folder, [s for s in summaries if s['size'] < 160], 'common')
    lines = ['# Pythia results', '',
             '**Fraction of all-head development-mean ablation loss recovered** in percent for cumulative composition. Brackets give paired 95% window bootstrap intervals. '
             'Other joint and local results use the corresponding designated or individual mean lesion. '
             'Values outside 0–100 are retained. A dash indicates an unstable or nonpositive denominator.',
             '']

    def table(title, header, rows, note=''):
        lines.extend(['## '+title, '', '| '+' | '.join(header)+' |',
                      '|'+'|'.join(['---']+['---:']*(len(header)-1))+'|'])
        for row in rows:
            assert len(row)==len(header), title
            lines.append('| '+' | '.join(map(str,row))+' |')
        lines.append('')
        if note:
            lines.extend([note, ''])

    def size(s):
        return f"[{s['size']}M]({s['size']}/components.csv)"

    def count(s, mode):
        n,l,_ = totals[s['size'],mode]
        return f'{n} / {l}'

    table('Uniform routing across every head',
          ['Size','Dev mean CE','Zero CE','Uniform CE','vs mean %','vs zero %'],
          [[size(s),val(s['whole']['dev_mean']),val(s['groups']['H']),val(s['whole']['uniform']),
            fmt(s['whole']['uniform_vs_mean']),fmt(s['whole']['uniform_vs_zero'])] for s in summaries],
          'Every head together, including those outside the 12-head samples.')
    if all('composition' in s for s in summaries):
        composition_curve(folder, summaries)
        lines.extend(['## Main composition curve', '', '![Cumulative recovery](composition.svg)', ''])
        for mode, label in [('strict','Full writes'), ('route','Routing only')]:
            rows = []
            for s in summaries:
                c = s['composition'][mode]
                bounds = c['count_interval']
                run = f"{c['count']}/12 [{bounds[0]:.0f}, {bounds[1]:.0f}]"
                rows.append([f"[{s['size']}M]({s['size']}/prefixes.csv)", fmt(c['all_head_gap'],1,3),
                             run, fmt(c['fraction'],100,2), pct(c['same_site']) if c['count'] else '—',
                             pct(c['vs_zero']) if c['count'] else '—', c['dev_count'],fmt(c['dev_fraction'],100,2)])
            table(label, ['Size','All-head gap','Test run','All-head share %','Local %','vs zero %','Dev k','Dev k share %'],
                  rows, 'All-head share = net gain over the same-prefix mean lesion divided by all-head mean damage. '
                  'Local uses only same-prefix damage. Test run stops at the first miss. Count intervals repeat that rule in bootstrap samples. '
                  'Dev k is locked before test-prefix scoring. Size links give every prefix with intervals. '
                  'Ordering is by single development gain. Routing also has to beat uniform.')
    if complete:
        for section, title, filename in [('matched','Matched 12-head samples','curve'),
                                         ('common','All heads through 70M','all_heads')]:
            subset = [s for s in summaries if section=='matched' or s['size'] < 160]
            if not subset:
                continue
            table(title, ['Size','Mean gap','Strict %','vs zero %','Routing %','vs zero %','Routing less strict (pp)','Above uniform %'],
                  [[size(s),fmt(s[section]['gap'],1,4),*[fmt(s[section][k]) for k in
                    ('strict','strict_vs_zero','route','route_vs_zero','route_minus_strict','vs_uniform')]]
                   for s in subset], 'Common 2,048 targets. The two series have different joint lesions.')
            lines.extend([f'![{title}]({filename}.svg)', ''])
    table('Designated heads at each full text budget', ['Size', 'Strict %','Constants / LOC','vs zero %','Routing %',
            'Constants / LOC','vs zero %','Routing less strict (pp)','Targets'],
          [[size(s), fmt(s['joint']['strict']), count(s,'strict'), fmt(s['joint']['strict_vs_zero']),
            fmt(s['joint']['route']), count(s,'route'), fmt(s['joint']['route_vs_zero']),
            fmt(s['joint']['route_minus_strict']),s['tokens']] for s in summaries],
          'All heads through 70M. The 160M and 410M interventions replace 12 preselected heads, keeping the others intact. '
          'Complexity sums specialized functions across these heads without deduplication. '
          'See [per-rule results](rules.csv) for recovery, counts, discrete choices and intervals. '
          'Size links give individual lesions, including MLPs, per-arm CE, KL, agreement and outcome.')
    table('Routing above uniform', ['Size','Uniform vs mean %','Uniform vs zero %','Routing vs uniform %','U−R nats','R < U','Lower bound > 0'],
          [[size(s),fmt(s['joint']['uniform_recovery']),fmt(s['joint']['uniform_vs_zero']),fmt(s['joint']['vs_uniform']),
            fmt(s['joint']['uniform_gain_nats'],1,4), s['beats_uniform'],s['beats_uniform_ci']] for s in summaries],
          'The last two columns count individual sites. A lower loss than uniform is required for a routing pass.')
    table('Raw joint losses and total benefit', ['Size','Teacher','Dev mean','Zero','Strict','Uniform','Routing',
            'Strict excess over teacher %','Restored share of total benefit %'],
          [[size(s),*[val(s['joint'][k]) for k in ['teacher','dev_mean_nll','zero','strict_nll','uniform','route_nll']],
            fmt(s['joint']['strict_relative']),fmt(s['joint']['strict_total'])] for s in summaries],
          'Nats per target. Total benefit is log(50304) minus teacher loss. The numerator is joint development mean minus strict loss.')
    table('Input ablations', ['Size','Current residual only %','Add position/history (pp)','Add true IDs (pp)','Full %'],
          [[size(s),*[fmt(s['joint'][k]) for k in ('residual_only','position_increment','token_increment','strict')]]
           for s in summaries],
          'Signed increments at fixed gains. The current residual already carries upstream context. '
          'With the residual set to zero these rules write zero for every ID and position.')
    table('Gray and dense controls', ['Size','Gray %','Constants / LOC','vs zero %','Fit mean %','vs zero %','Gray CE','Fit mean CE'],
          [[size(s),fmt(s['joint']['gray']),count(s,'gray'),fmt(s['joint']['gray_vs_zero']),fmt(s['joint']['mean']),fmt(s['joint']['mean_vs_zero']),
            val(s['joint']['gray_nll']),val(s['joint']['mean_nll'])] for s in summaries],
          'Gray adds four fitted coordinate offsets per head. Mean stores a dense vector per head. Neither enters the strict count.')
    table('One head at a time', ['Size','Arm','Mean recovery %','Zero recovery %','Joint mean %','Joint zero %'],
          [[size(s),k,fmt(s['single'][k]['vs_mean']),fmt(s['single'][k]['vs_zero']),
            fmt(s['joint'][k]),fmt(s['joint'][k+'_vs_zero'])] for s in summaries for k in MODES],
          'For the single-site diagnostic, first average the CE of separate interventions over the designated heads, then form the ratio. '
          'This describes one uniformly drawn head. Joint replaces the whole set in a single forward pass.')
    table('Which types beat the development mean?',
          ['Size','Dominant term','Tested','Strict','Routing','Gray'],
          [[size(s),name,info['n'],*[str(s['single'][k]['types'][name]['wins'])+' ('+
            str(s['single'][k]['types'][name]['positive_ci'])+')' for k in MODES]]
           for s in summaries for name,info in sorted(s['single']['strict']['types'].items())],
          'Individual wins in CE. Parentheses give counts where the paired gain interval excludes zero. '
          'These are descriptive, without multiplicity correction. The ≥50% pass criterion below is stricter.')
    table('Secondary head counts', ['Size','Tested / total','Strong','Strict passes','Routing passes',
                                  'Strict lower >50%','Routing lower >50%'],
          [[size(s),f"{s['sample']}/{s['heads']}",s['strong'],
            *[f"{s[k]}/{s['sample']} ({100*s[k]/s['sample']:.1f}%)" for k in ('strict_pass','route_pass')],
            s['strict_robust'], s['route_robust']] for s in summaries],
          'Pass = individual development-mean gap ≥0.01 nat and ≥50% recovered, plus R < U for routing. '
          'The final columns require a pass and a recovery interval lying above 50%. No multiplicity correction.')
    for k, label in [('mean_groups','development means'), ('groups','zero')]:
        if not all(k in s for s in summaries):
            continue
        table('Complete group lesions with '+label, ['Size','All heads','All MLPs','Both','Interaction',
                                        'Head share %','MLP share %'],
              [[size(s),*[val(s[k][arm]) for arm in ('H','M','D','interaction')],
                fmt(s[k]['head_share']),fmt(s[k]['mlp_share'])] for s in summaries],
              'Full census. Nats, then two-group Shapley shares of the combined loss increase, splitting the interaction evenly. '
              'Negative shares are possible. The shared output biases remain.')
    if 14 in sizes:
        s = summaries[sizes.index(14)]
        m = s['mlp']
        alone = s['standalone']
        table('14M exploratory controls', ['Selected site','Mean CE','Zero CE','Strict %','vs zero %','Gray %'],
              [[m['site'],val(m['dev_mean']),val(m['zero']),fmt(m['strict']),fmt(m['strict_vs_zero']),fmt(m['gray'])]],
              'Highest zero-lesion CE on development text. Strict uses a pointwise rule. '
              f"The weight-free prefix predictor scored {fmt(alone['nll'],1,3)} nats, "
              f"{fmt(alone['relative'])}% above the teacher and recovered {fmt(alone['recovery'])}% "
              'of the uniform-logits gap. This is a behavioral control.')
    table('Induction intervention', ['Size','Site','Repeated pairs','Block continuation','Block match',
                                     'Continuation on repeats','Difference on repeats'],
          [[size(s),s['induction']['site'],s['induction']['hits'],
            *[fmt(s['induction'][k],1,4) for k in ('next','match','next_hits','contrast_hits')]] for s in summaries],
          'CE increases in nats. Select by excess induction attention on fit. Compare blocking the earlier continuation with '
          'blocking the matching token itself. Difference = continuation minus match. Repeats are defined using labels only at evaluation.')
    from rules import ROUTES
    table('Dominant routing term on fit traces', ['Kernel']+[size(s) for s in summaries],
          [[name,*[f"{s['dominant'].get(name,0)} ({s['exact_rules'].get(name,0)})" for s in summaries]] for name in ROUTES],
          'All heads, including those outside the replacement samples. Parentheses count unmixed rules. '
          'Trace matches alone do not establish a causal role.')
    if all((folder/str(m)/'transfer.json').exists() for m in sizes):
        from export import validate
        from inputs import config
        rows = []
        for m in sizes:
            rec = read(folder/str(m)/'transfer.json')
            s = rec['scores']
            counts = [validate(rec['spec'],mode,config(m)['hidden_size']) for mode in ('strict','route')]
            rows.append([f"{m}M",rec['site'],fmt(s['gap'],1,3),fmt(s['strict']),
                         f'{counts[0][0]} / {counts[0][2]}',fmt(s['strict_zero']),
                         fmt(s['route']),f'{counts[1][0]} / {counts[1][2]}',
                         fmt(s['route_zero']),fmt(s['gain'],1,4)])
        table('Exploratory transfer on 2,048 fresh targets',
              ['Size','Site','Mean gap','Strict %','Constants / LOC','vs zero %','Routing %',
               'Constants / LOC','vs zero %','U−R nats'], rows,
              'Same 75% previous, 25% geometric recency mixture at every size. The full write uses 0.01 times the '
              'local normalized residual minus 0.005 times its routed average. Chosen after the main results, '
              'evaluated on new windows and excluded from the main samples. See transfer.json for raw losses.')
    if sizes == list(TEST_ROWS):
        from forecast import forecasts
        table('410M prediction errors', ['Measure','Forecast','Measured','Signed error'],
              forecasts(folder), 'Errors are measured minus forecast in points or heads. '
              'The last four rows use the [pre-fit predictions](../PREDICTIONS.md) and zero baseline. '
              'Other rows use the [conditional forecast](../PREDICTION.md). '
              'Individual routing passes also require beating uniform.')
    lines.extend(['## Readability', '', '![Recovery by fitted constants](complexity.svg)', '',
                  'Dots include the selected MLP when its gap is strong. See [the evaluation definitions](../PYTHIA.md) for counts, intervals and interventions.'])
    (folder/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('sizes', nargs='*', type=int)
    ap.add_argument('--root', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    build(args.root, args.sizes or list(TEST_ROWS))
