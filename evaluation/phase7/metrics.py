"""Dependency-free metrics. Undefined denominators produce None, never fake success."""
import math
import re
from collections import Counter

IMPACT_CLASSES=('DIRECT_IMPACT','POTENTIAL_IMPACT','NO_IMPACT','INSUFFICIENT_EVIDENCE')

def ratio(a,b):
    return a/b if b else None

def mean(values):
    values=[v for v in values if v is not None]
    return sum(values)/len(values) if values else None

def latency(values):
    values=sorted(values)
    n=len(values)
    return {'n':n,'median':(values[(n-1)//2]+values[n//2])/2 if n else None,
            'p95':values[math.ceil(.95*n)-1] if n else None,
            'min':values[0] if n else None,'max':values[-1] if n else None}

def retrieval(ranked,relevant,k):
    ranked=list(dict.fromkeys(ranked))[:k]; relevant=set(relevant)
    hits=len(set(ranked)&relevant)
    return {'precision':hits/k,'recall':ratio(hits,len(relevant)),
            'rr':next((1/(i+1) for i,x in enumerate(ranked) if x in relevant),0.) if relevant else None,
            'hit_rate':float(hits>0) if relevant else None,
            'negative_false_hit':float(bool(ranked)) if not relevant else None,
            'missed':sorted(relevant-set(ranked)),'irrelevant':sorted(set(ranked)-relevant)}

def classification(gold,predicted,classes=IMPACT_CLASSES):
    if len(gold)!=len(predicted): raise ValueError('Unequal label counts')
    matrix={g:{p:0 for p in (*classes,'ERROR')} for g in classes}
    for g,p in zip(gold,predicted):
        if g not in classes or p not in (*classes,'ERROR'): raise ValueError('Unknown class')
        matrix[g][p]+=1
    scores={}
    for c in classes:
        tp=sum(g==c and p==c for g,p in zip(gold,predicted))
        fp=sum(g!=c and p==c for g,p in zip(gold,predicted))
        fn=sum(g==c and p!=c for g,p in zip(gold,predicted))
        # Fixed-label macro-F1 uses zero for an unsupported class; omitting it
        # would make scores incomparable across subsets with different coverage.
        scores[c]={'precision':ratio(tp,tp+fp),'recall':ratio(tp,tp+fn),
                   'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0}
    return {'n':len(gold),'accuracy':mean([float(g==p) for g,p in zip(gold,predicted)]),
            'macro_f1':mean([x['f1'] for x in scores.values()]),'per_class':scores,'confusion':matrix}

def compare_events(gold,predicted,old,new):
    def text(ref): return ref['text'] if ref else None
    used=set(); matches=[]
    for event in gold:
        found=next((i for i,p in enumerate(predicted) if i not in used and
                    text(p['old'])==event['old'] and text(p['new'])==event['new']),None)
        if found is not None: used.add(found)
        matches.append(found)
    provenance=[]
    for p in predicted:
        for side,passages in [('old',old),('new',new)]:
            ref=p[side]
            if ref:
                source=next((x for x in passages if x['identifier']==ref['passage_id']),None)
                provenance.append(bool(source and ref['version_id']==side and ref['page_number']==source['page_number']
                    and ref['section_heading']==source['section_heading'] and 0<=ref['start']<=ref['end']<=len(source['original_text'])
                    and source['original_text'][ref['start']:ref['end']]==ref['text']))
    return {'tp':len(used),'fp':len(predicted)-len(used),'fn':len(gold)-len(used),
        'category_correct':[i is not None and g['category'] in predicted[i]['categories'] for g,i in zip(gold,matches)],
        'meaning_correct':[i is not None and g['meaningful']==predicted[i]['meaningful'] for g,i in zip(gold,matches)],
        'numeric_correct':[i is not None and g['old_values']==predicted[i]['old_values'] and g['new_values']==predicted[i]['new_values']
                           for g,i in zip(gold,matches) if g['old_values']!=g['new_values']],
        'date_correct':[i is not None and 'CHANGED_DATE' in predicted[i]['categories'] for g,i in zip(gold,matches) if g['category']=='CHANGED_DATE'],
        'provenance_valid':provenance,'unmatched_gold':[g for g,i in zip(gold,matches) if i is None],
        'unmatched_predictions':[p for i,p in enumerate(predicted) if i not in used]}

STOP=frozenset('a an the is are was were be been of for to and or in on at by with must shall may should within every this that'.split())
def tokens(text): return [x for x in re.findall(r'\w+',text.lower()) if x not in STOP]

def lexical_rank(query,documents):
    """Cosine TF-IDF, fixed tokenizer, log IDF smoothing; no model/dependency."""
    counts={k:Counter(tokens(v)) for k,v in documents.items()}
    df=Counter(t for c in counts.values() for t in c)
    idf={t:math.log((1+len(counts))/(1+n))+1 for t,n in df.items()}
    q={t:(1+math.log(n))*idf.get(t,1) for t,n in Counter(tokens(query)).items()}
    qnorm=math.sqrt(sum(v*v for v in q.values()))
    scores=[]
    for key,c in counts.items():
        v={t:(1+math.log(n))*idf[t] for t,n in c.items()}; norm=math.sqrt(sum(x*x for x in v.values()))
        score=sum(q.get(t,0)*x for t,x in v.items())/(norm*qnorm) if norm*qnorm else 0.
        if score>0: scores.append((key,score))
    return sorted(scores,key=lambda x:(-x[1],x[0]))


def reciprocal_rank_fusion(rankings,k=60):
    """Fixed equal-weight RRF; rank-only, no tuned weights."""
    scores=Counter()
    for ranked in rankings:
        for rank,key in enumerate(ranked,1): scores[key]+=1/(k+rank)
    return sorted(scores,key=lambda key:(-scores[key],key)),dict(scores)
