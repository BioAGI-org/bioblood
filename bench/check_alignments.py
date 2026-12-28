"""Compare BioBlood alignments of real proteins with biop-ai and parasail for 40 seconds.

    cabi/build.sh python
    uv run --no-project --with-editable $BIOP_AI --with parasail python bench/check_alignments.py . SEED SPROT.fasta
"""
import sys,random,time; sys.path.insert(0,sys.argv[1]+"/cabi"); import bioblood
from Bio import Align; from Bio.Align import substitution_matrices as m
import parasail
seed=int(sys.argv[2]); random.seed(seed); L="ARNDCQEGHILKMFPSTWYV"; end=time.time()+40; n=0; ns=0
db=[]
with open(sys.argv[3]) as f:
    f.seek(random.randrange(250_000_000)); f.readline(); cur=None
    for l in f:
        if l[0]=='>':
            if cur: db.append(cur)
            cur=""
            if len(db)==4000: break
        elif cur is not None: cur+=l.strip()
db=[d for d in db if not set(d)&set("UO")]
def mut(s):
    s=list(s)
    for _ in range(len(s)//8+1):
        i=random.randrange(len(s)); r=random.random()
        s[i]=random.choice(L) if r<.5 else "" if r<.75 else s[i]+random.choice(L)*random.randint(1,9)
    return "".join(s) or "A"
while time.time()<end:
    t=random.choice(db)[:900]; q=mut(random.choice([t,random.choice(db)[:900]]))
    loc=random.random()<.5; o=random.choice([-11.,-5.,-1.,-2.5]); e=random.choice([x for x in(-1.,-.5,-2.) if x>=o])
    al=Align.PairwiseAligner(mode="local" if loc else "global",substitution_matrix=m.load("BLOSUM62"),open_gap_score=o,extend_gap_score=e)
    r=al.align(t,q); want=(str(r[0]) if (not loc or r.score>0) else "")
    assert abs(bioblood.score(t,q,local=loc,blosum62=True,open=o,extend=e)-al.score(t,q))<1e-6,(t,q,o,e)
    assert bioblood.align(t,q,local=loc,blosum62=True,open=o,extend=e)==want,(t,q,o,e)
    n+=1
    if n%20==0:
        got=bioblood.search(q,db); ns+=len(db)
        prof=parasail.sw_striped_sat
        for d,g in zip(db,got): assert prof(q,d,11,1,parasail.blosum62).score==g,(q,d)
print(seed,n,"pairs,",ns,"search scores vs parasail: all match")
