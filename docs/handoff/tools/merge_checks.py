"""The six merge checks (docs/methodologies/merging-reading-prs.md), against a base ref."""
import csv,collections,subprocess,io,sys
base=sys.argv[1] if len(sys.argv)>1 else 'dev/harvest-member-letters'
files=['vocabulary/letter-titles.csv','vocabulary/letter-recipients.csv','vocabulary/letter-topics.csv','vocabulary/letter-dates.csv','vocabulary/letters-reviewed.csv','vocabulary/letter-authors.csv','vocabulary/letter-direction.csv','vocabulary/letter-related.csv','vocabulary/reviews.csv','vocabulary/hierarchy.csv','letters-discarded/letters.csv','letters-held/letters.csv']
def lines(ref,f):
    if ref is None: return open(f,encoding='utf-8').read().splitlines()
    return subprocess.run(['git','show',f'{ref}:{f}'],capture_output=True,text=True).stdout.splitlines()
ok=True
print('1. rows doubled by this merge:')
for f in files:
    now=collections.Counter(lines(None,f)); was=collections.Counter(lines(base,f))
    extra=[l for l,c in now.items() if c>1 and c>was.get(l,0)]
    if extra: ok=False; print(f'   {f}: {len(extra)} lines appear more than before, e.g. {extra[0][:90]}')
def digs(f,ref=None): return [r['digest'] for r in csv.DictReader(io.StringIO('\n'.join(lines(ref,f))))]
T=set(digs('vocabulary/letter-titles.csv')); D=set(digs('letters-discarded/letters.csv')); H=set(digs('letters-held/letters.csv'))
T0=set(digs('vocabulary/letter-titles.csv',base)); D0=set(digs('letters-discarded/letters.csv',base)); H0=set(digs('letters-held/letters.csv',base))
touched=(T-T0)|(D-D0)|(H^H0)
print(f'2. digests this wave touched: {len(touched)}; new filed {len(T-T0)}, new discarded {len(D-D0)}, held now {len(H)} (was {len(H0)})')
both=[d for d in touched if (d in T)+(d in D)+(d in H)!=1 and not (d in T and d in D and d in T0)]
multi=[d for d in touched if (d in T and d in H) or (d in D and d in H) or (d in T and d in D)]
print(f'   decided more than one way: {len(multi)}', multi[:5])
if multi: ok=False
print('3. every newly filed letter complete:')
for f in ['vocabulary/letter-titles.csv','vocabulary/letter-recipients.csv','vocabulary/letter-topics.csv','vocabulary/letter-dates.csv','vocabulary/letters-reviewed.csv']:
    c=collections.Counter(digs(f)); bad=[d for d in T-T0 if c[d]!=1]
    print(f'   {f}: {len(bad)} filed digests without exactly one row', bad[:3]); ok&=not bad
print('4. holds left behind for filed/discarded:', len((T|D)&H), list((T|D)&H)[:5]); ok&=not((T|D)&H)
rv=[r for r in csv.DictReader(io.StringIO('\n'.join(lines(None,'vocabulary/reviews.csv')))) if r['decision']=='merge']
tc=collections.Counter(r['target'] for r in rv); tc0=collections.Counter(r['target'] for r in csv.DictReader(io.StringIO('\n'.join(lines(base,'vocabulary/reviews.csv')))) if r['decision']=='merge')
dup=[t for t,c in tc.items() if c>1 and c>tc0.get(t,0)]
hp=collections.defaultdict(set)
for r in csv.DictReader(io.StringIO('\n'.join(lines(None,'vocabulary/hierarchy.csv')))): hp[r['term']].add(r['broader'])
hp0=collections.defaultdict(set)
for r in csv.DictReader(io.StringIO('\n'.join(lines(base,'vocabulary/hierarchy.csv')))): hp0[r['term']].add(r['broader'])
two=[t for t,b in hp.items() if len(b)>1 and len(b)>len(hp0.get(t,()))]
print('5. vocabulary targets added twice:', dup[:8], '| terms given a second parent:', two[:8]); ok&=not dup and not two
print('ALL CHECKS PASS' if ok else 'CHECKS FAILED')
