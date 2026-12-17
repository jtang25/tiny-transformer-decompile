"""Executable checks for quantitative statements in the short report."""
import argparse
from pathlib import Path
from statistics import median

from forecast import forecasts
from report import ROOT, TEST_ROWS, read


def check(root):
    s = {n:read(root/str(n)/'summary.json') for n in TEST_ROWS}
    rows = list(s.values())
    assert sum(r['heads'] for r in rows) == 648
    assert sum(r['mlps'] for r in rows) == 54
    assert sum(r['sample'] for r in rows) == 144
    assert [r['strict_pass'] for r in rows] == [0]*5
    assert [r['route_pass'] for r in rows] == [9,14,6,0,1]
    assert [r['strong'] for r in rows] == [19,30,20,3,1]
    assert all(r['whole']['uniform_vs_mean'][2]<0<r['whole']['uniform_vs_zero'][1] for r in rows)
    assert all(r['joint']['strict'][0]<0 for r in rows)
    assert all(r['joint']['uniform_gain_nats'][1]>0 for r in rows)
    assert [round(100*r['whole']['uniform_vs_mean'][0],1) for r in rows]==[-58.5,-14.4,-46.4,-32.8,-43.8]
    assert all('previous' in r['dominant'] and not r['exact_rules'] for r in rows)
    assert [r['size'] for r in rows if 'first' in r['dominant']] == [160,410]
    assert all(r['groups']['mlp_share'][0]>1/3 for r in rows)
    assert s[14]['mean_groups']['head_share'][2]<0
    assert s[14]['mlp']['site']=='0.mlp' and s[14]['mlp']['strict'][2]<0
    assert s[14]['standalone']['relative'][1]>.1
    assert s[14]['induction']['site']=='3.3'
    assert [r['induction']['contrast_hits'][1]>0 for r in rows]==[True,True,True,False,False]
    assert s[14]['induction']['hits']==966
    assert round(s[14]['induction']['next_hits'][0],3)==.520
    assert round(s[14]['induction']['match_hits'][0],3)==.083
    assert round(100*s[14]['single']['route']['vs_mean'][0],1)==13.9
    assert round(100*s[14]['joint']['route'][0],1)==-51.1
    # The original priors referred to the designated joint zero lesion.
    gaps = [r['joint']['gap_vs_zero'][0] for r in rows]
    assert sum(x>=.25 for x in gaps)==4 and median(gaps)>0
    assert max(r['joint']['strict_vs_zero'][0] for r in rows)<.25
    assert 0 < s[410]['joint']['strict_vs_zero'][0]-s[14]['joint']['strict_vs_zero'][0] < .15
    assert s[14]['mlp']['strict_vs_zero'][0] < .2
    errors = {row[0]:float(row[3]) for row in forecasts(root)}
    for k in ['strict','routing']:
        assert abs(errors[k+' vs mean %'])>30
        assert abs(errors[k+' vs zero %'])<1
    print('Verified pass counts, baselines, intervention contrasts and forecast comparisons.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=ROOT/'results')
    check(parser.parse_args().root)
