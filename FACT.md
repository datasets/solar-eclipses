# Fact sheet (excluded from DataHub sync)

NASA files retrieved 23 December 2026 (the run began just before midnight on the 22nd).

- 11,898 eclipses: 4,200 partial (35.3%), 3,956 annular (33.2%), 3,173 total (26.7%), 569 hybrid (4.8%). Same as NASA's statistics table, also century by century.
- 2 August 2027: 382.6 s = 6m23s at 25.5 N, 33.2 E (Egypt). Last longer one 22 July 2009, 398.9 s; next longer one 3 June 2114, 391.7 s.
- Over 7 minutes (420 s): 44. 20th century: 8 June 1937, 20 June 1955, 30 June 1973. The one before was 1 July 1098 (839 years). Next 25 June 2150.
- Longest total: 16 July 2186, 449.2 s = 7m29s, 7.4 N, 46.5 W. Second: 15 June 744 BC (year -743), 447.5 s = 7m28s.
- Average gap: 5,000 years / 3,173 = 1.58 years = 18.9 months. After August 2027: 22 July 2028, Australia and New Zealand.
- Total eclipses are fewer than annular in all 50 centuries (closest: 71 against 73 in 1901 to 2000).
- Eclipses per year: 2 in 3,625 years, 3 in 877, 4 in 473, 5 in 25 (same as NASA's table). Five: 1935, then 2206.
- 2027 to 2050: 16 total; 9 April 2043 is non-central (no duration).
- No centre line: 94 (68 annular, 26 total). One edge only: 87, with a duration but no width.
- date and date_ut differ in 1,676 rows; none from 1600 to 2100 (first after 1600: 23 March 2164). Delta T in 2000 BC: 46,438 s = 12.9 hours.
- Standard error in longitude: NASA uncertainty page, table 3: 15.6 degrees at year -2000, 7.9 degrees at 3000.

```
python3 - <<'P'
import csv, collections as C
R=list(csv.DictReader(open('data/eclipses.csv'))); T=[r for r in R if r['type']=='Total']; s=lambda r: float(r['duration_seconds'] or 0)
c=C.Counter(r['type'] for r in R); print(len(R), {k:(v,round(100*v/len(R),1)) for k,v in c.items()}, 'gap in months', round(60000/len(T),1))
show=lambda L: [(r['date'],r['year_name'],s(r),r['latitude'],r['longitude']) for r in L]
x=[r for r in T if r['date']=='2027-08-02'][0]; L=[r for r in T if s(r)>s(x)]
print('2027', show([x]), 'longer before', show([r for r in L if int(r['year'])<2027][-1:]), 'after', show([r for r in L if int(r['year'])>2027][:1]))
B=[r for r in T if s(r)>420]; print('over 7 minutes', len(B), [r['date'] for r in B if int(r['year'])>1000]); print('longest', show(sorted(T,key=s)[:-4:-1]))
Q=list(csv.DictReader(open('data/eclipses-by-century.csv'))); print('centuries with fewer total than annular', sum(int(q['total'])<int(q['annular']) for q in Q), 'of', len(Q))
Y=C.Counter(int(r['year']) for r in R); print(C.Counter(Y.values()), 'five:', [y for y in sorted(Y) if Y[y]==5 and y>1800])
print('2027-2050', sum(2027<=int(r['year'])<=2050 for r in T), 'paths', C.Counter((r['type'],r['path']) for r in R))
d=[r['date'] for r in R if r['date']!=r['date_ut']]; print('dates differ', len(d), [x for x in d if x>='1600'][:1], 'delta T', R[0]['delta_t_seconds'])
P
```
