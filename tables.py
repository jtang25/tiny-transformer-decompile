"""Build the tables and plots exclusively from the versioned, auditable results."""
import argparse
import csv
from pathlib import Path

from figures import complexity, curve
from report import ROOT, TEST_ROWS, fmt, read

MODES = ('strict', 'route', 'gray')


def long_table(folder, sizes):
    totals = {}
    with (folder/'rules.csv').open('w') as f:
        out = csv.writer(f)
        out.writerow(['size_M', 'site', 'arm', 'recovery', 'numeric_constants', 'loc', 'recovery_vs_dev_mean',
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
                    out.writerow([m, r['site'], mode, r[mode+'_recovery'], r[keys[0]], r[keys[1]], r[mode+'_vs_mean'], r[keys[2]],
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
    curve(folder, summaries)
    lines = ['# Pythia results', '',
             '**Fraction of joint ablation loss recovered** in percent. Brackets give paired 95% window bootstrap intervals. '
             'The denominator is the damage from zeroing the designated heads together. '
             'Values outside 0–100 are retained. A dash indicates an unstable or nonpositive denominator.',
             '', '![Joint recovery](curve.svg)', '']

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

    table('Full replacement and routing', ['Size', 'Strict %','Constants / LOC','Routing %',
            'Constants / LOC','Routing less strict (pp)','Targets'],
          [[size(s), fmt(s['joint']['strict']), count(s,'strict'), fmt(s['joint']['route']),
            count(s,'route'), fmt(s['joint']['route_minus_strict']),s['tokens']] for s in summaries],
          'All heads through 70M. The 160M and 410M interventions replace 12 preselected heads, keeping the others intact. '
          'Complexity sums specialized functions across these heads without deduplication. '
          'See [per-rule results](rules.csv) for recovery, counts, discrete choices and intervals. '
          'Size links give every individual lesion, including MLPs, per-arm CE, KL, agreement and outcome.')
    table('Routing above uniform', ['Size','Uniform vs zero %','Routing vs uniform %','U−R nats','R < U','Lower bound > 0'],
          [[size(s),fmt(s['joint']['uniform_recovery']),fmt(s['joint']['vs_uniform']),
            fmt(s['joint']['uniform_gain_nats'],1,4), s['beats_uniform'],s['beats_uniform_ci']] for s in summaries],
          'The last two columns count individual sites. A lower loss than uniform is required for a routing pass.')
    table('Recovery against development means',
          ['Size','Dev mean CE','Mean gap','Uniform %','Strict %','Routing %','Gray %','Fit mean %'],
          [[size(s),val(s['joint']['dev_mean_nll']),fmt(s['joint']['dev_mean_gap'],1,4),
            *[fmt(s['joint'][k+'_vs_mean']) for k in ('uniform','strict','route','gray','mean')]]
           for s in summaries],
          'Same designated joint interventions, using the intact model’s per-head development means as the lesion. '
          'The fit mean is a separate dense vector control. Small or negative gaps make this ratio unstable.')
    table('Uniform routing across every head',
          ['Size','Zero CE','Dev mean CE','Uniform CE','vs zero %','vs mean %'],
          [[size(s),val(s['groups']['H']),val(s['whole']['dev_mean']),val(s['whole']['uniform']),
            fmt(s['whole']['uniform_vs_zero']),fmt(s['whole']['uniform_vs_mean'])] for s in summaries],
          'This diagnostic covers every head together, including those outside the 12-head samples.')
    table('Raw joint losses and total benefit', ['Size','Teacher','Zero','Strict','Uniform','Routing',
            'Strict excess over teacher %','Restored share of total benefit %'],
          [[size(s),*[val(s['joint'][k]) for k in ['teacher','zero','strict_nll','uniform','route_nll']],
            fmt(s['joint']['strict_relative']),fmt(s['joint']['strict_total'])] for s in summaries],
          'Nats per target. Total benefit is log(50304) minus teacher loss. The numerator is joint zero minus strict loss.')
    table('Input ablations', ['Size','Current residual only %','Add position/history (pp)','Add true IDs (pp)','Full %'],
          [[size(s),*[fmt(s['joint'][k]) for k in ('residual_only','position_increment','token_increment','strict')]]
           for s in summaries],
          'Signed increments at fixed gains. The current residual already carries upstream context. '
          'With the residual set to zero these rules write zero for every ID and position.')
    table('Gray and dense controls', ['Size','Gray %','Constants / LOC','Dense mean %','Gray CE','Mean CE'],
          [[size(s),fmt(s['joint']['gray']),count(s,'gray'),fmt(s['joint']['mean']),
            val(s['joint']['gray_nll']),val(s['joint']['mean_nll'])] for s in summaries],
          'Gray adds four fitted coordinate offsets per head. Mean stores a dense vector per head. Neither enters the strict count.')
    table('Secondary head counts', ['Size','Tested / total','Strong','Strict passes','Routing passes',
                                  'Strict lower >50%','Routing lower >50%'],
          [[size(s),f"{s['sample']}/{s['heads']}",s['strong'],
            *[f"{s[k]}/{s['sample']} ({100*s[k]/s['sample']:.1f}%)" for k in ('strict_pass','route_pass')],
            s['strict_robust'], s['route_robust']] for s in summaries],
          'Pass = individual gap ≥0.01 nat and ≥50% recovered, plus R < U for routing. '
          'The final columns require a pass and a recovery interval lying above 50%. No multiplicity correction.')
    table('First 2,048 targets at every size', ['Size','Strict %','Routing %','Above uniform %'],
          [[size(s),*[fmt(s['common'][k]) for k in ('strict','route','vs_uniform')]] for s in summaries])
    table('Complete group lesions', ['Size','All heads zero','All MLPs zero','Both zero','Interaction',
                                    'Head share %','MLP share %'],
          [[size(s),*[val(s['groups'][k]) for k in ('H','M','D','interaction')],
            fmt(s['groups']['head_share']),fmt(s['groups']['mlp_share'])] for s in summaries],
          'All sizes use the full census here. Nats, then two-group Shapley shares of both-zero minus teacher, splitting the interaction evenly. '
          'Negative shares are possible. The shared output biases remain.')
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
    lines.extend(['## Readability', '', '![Recovery by fitted constants](complexity.svg)', '',
                  'Dots include the selected MLP when its gap is strong. See [the evaluation definitions](../PYTHIA.md) for counts, intervals and interventions.'])
    (folder/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('sizes', nargs='*', type=int)
    ap.add_argument('--root', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    build(args.root, args.sizes or list(TEST_ROWS))
