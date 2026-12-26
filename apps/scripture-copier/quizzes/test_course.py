from pathlib import Path
import datetime
import json
from functools import lru_cache
from validate import APP, assignments

@lru_cache(maxsize=None)
def book(path):
    return json.loads(path.read_text(encoding='utf-8'))['chapters']


def test_course():
    weeks = json.loads((APP / 'cfm-schedule-2027.json').read_text(encoding='utf-8'))
    assert len(weeks) == 52
    daily = assignments()
    start = datetime.date(2026, 12, 28)
    covered = set()
    for n, week in enumerate(weeks, 1):
        assert week['start'] == start.isoformat()
        assert week['end'] == (start + datetime.timedelta(days=6)).isoformat()
        lesson = {13:14, 14:13}.get(n, n)
        assert week['manualUrl'] == f'https://www.churchofjesuschrist.org/study/manual/come-follow-me-for-home-and-church-new-testament-2027/{lesson:02}?lang=eng'
        manual = (APP / f'manual/2027/week-{n:02}.txt').read_text(encoding='utf-8')
        assert week['title'] in manual.splitlines()[0] and len(manual) > 6000
        for offset in range(7):
            assert daily[(start + datetime.timedelta(days=offset)).isoformat()]
        for r in week['readings']:
            assert ('day' in r) == (n in (13, 52))
            if r['volume'] != 'newtestament':
                continue
            assert r['linkBase'].startswith('nt/')
            path = Path(r['volume'], r['book'] + '.json')
            kjv = book(APP / 'data' / path)
            nrsvue = book(APP / 'data/nrsvue' / path)
            for c in range(r['chapStart'], r['chapEnd'] + 1):
                assert kjv[c-1]['number'] == nrsvue[c-1]['number'] == c
                assert len(kjv[c-1]['verses']) == len(nrsvue[c-1]['verses'])
                assert all(v['text'].strip() for v in nrsvue[c-1]['verses'])
                if 'day' not in r:
                    covered.add((r['book'], c))
        start += datetime.timedelta(days=7)
    assert len(covered) == 260
    assert daily['2026-12-28'][0] == ('Matthew', 1, 1)
    assert daily['2027-03-22'][0] == ('Matthew', 21, 12)
    assert daily['2027-03-29'][0] == ('Matthew', 14, 1)
    assert daily['2027-12-25'][-1] == ('Hebrews', 2, 18)
    print('2027 course verified across 52 manuals, 364 study days and 260 New Testament chapters.')

if __name__ == '__main__':
    test_course()
