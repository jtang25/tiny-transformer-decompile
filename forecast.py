"""Score both fixed forecasts against the final measurement, with their original baselines."""
from statistics import median
from report import ROOT, TEST_ROWS, read


def forecasts(folder):
    small = [read(folder/str(size)/'summary.json') for size in list(TEST_ROWS)[:-1]]
    latest = small[-1]
    # Signed percentage-point errors are computed on unrounded measurements.
    def median_of_samples(key):
        return round(100*median(s['matched'][key][0] for s in small),1)
    joint = {k:median_of_samples(k) for k in ('strict','route','gray','uniform_recovery',
                                            'strict_vs_zero','route_vs_zero')}
    assert joint == dict(strict=-49.3,route=3.5,gray=-43.3,uniform_recovery=-60.7,
                         strict_vs_zero=2.0,route_vs_zero=40.0)
    prior = read(folder/'410/summary.json')
    matched = prior['matched']
    rows = []

    def point(label, prediction, observed, count=False):
        if observed is None:
            rows.append([label, prediction, '—', '—'])
            return
        if not count:
            observed *= 100
        form = '+d' if count else '+.2f'
        rows.append([label, prediction, observed if count else f'{observed:.2f}',
                     format(observed-prediction, form)])

    for mode, title in [('strict','Strict'),('route','Routing')]:
        small_c, large_c = [s['composition'][mode] for s in (latest,prior)]
        point(title+' consecutive heads', small_c['count'],large_c['count'],True)
        point(title+' cumulative share %', round(100*small_c['fraction'][0],2), large_c['fraction'][0])
        point(title+' individual passes', latest[mode+'_pass'],prior[mode+'_pass'],True)
    for k, prediction in joint.items():
        label = k.replace('_',' ').replace('route', 'routing')
        if 'zero' not in label:
            label += ' vs mean'
        point(label+' %', prediction, matched[k][0])
    for mode, prediction, count in [('strict',5,0),('route',60,4)]:
        point('Pre-fit '+mode+' vs zero %',prediction,matched[mode+'_vs_zero'][0])
        point('Pre-fit '+mode+' passes vs zero',count,prior[mode+'_zero_pass'],True)
    return rows


if __name__ == '__main__':
    for row in forecasts(ROOT/'results'):
        print(*row)
