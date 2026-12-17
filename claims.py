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
    assert sum(r['strong'] for r in rows) == 73
    assert sum(r['route_pass'] for r in rows) == 30
    assert [r['composition']['strict']['count'] for r in rows] == [1,0,0,0,11]
    assert [r['composition']['route']['count'] for r in rows] == [11,12,12,10,12]
    for arm, peak in [('strict',.86),('route',45.82)]:
        assert round(max(r['composition'][arm]['fraction'][0] for r in rows)*100,2) == peak
    large = s[410]['composition']['strict']
    assert large['dev_count'] == 12 and large['count_interval']==[0,12]
    assert round(large['fraction'][0]*100,2)==.05
    assert [round(v*100,2) for v in large['dev_fraction']]==[-.06,-.56,.46]
    assert s[410]['mean_groups']['head_share'][2]<0
    assert s[410]['mean_groups']['M'][0] > s[410]['mean_groups']['D'][0]
    assert [round(s[14]['joint'][k][0]*100,1) for k in
            ('residual_only','position_increment','token_increment','gray')]==[-118.1,3.7,.1,-80.7]
    assert [round(v,3) for v in s[14]['induction']['contrast_hits']]==[.437,.363,.509]
    assert round(s[14]['mlp']['strict'][0]*100,1)==-42.1
    assert round(s[14]['standalone']['nll'][0],3)==7.489
    assert round(s[14]['standalone']['relative'][0]*100,1)==55.4
    assert round(s[14]['joint']['teacher'][0],3)==4.818
    assert errors['Strict consecutive heads']==11
    assert errors['strict vs mean %']==46.39 and errors['routing vs mean %']==34.87
    assert errors['Strict cumulative share %']==errors['Routing cumulative share %']==.05
    assert '410 census done 3809 s' in (ROOT/'results/410/census.log').read_text()
    transfer = [read(root/str(n)/'transfer.json') for n in s]
    assert all(r['spec']==transfer[0]['spec'] for r in transfer)
    scores = [r['scores'] for r in transfer]
    assert all(v['gap'][0]>=.01 and v['route'][1]>.5 and v['gain'][1]>0 for v in scores)
    assert all(v['strict'][2]<0 for v in scores)
    ratios = [100*v['route'][0] for v in scores]
    assert (round(min(ratios),1),round(max(ratios),1)) == (87.4,98.0)
    print('Verified pass counts, baselines, intervention contrasts and forecast comparisons.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=ROOT/'results')
    check(parser.parse_args().root)
