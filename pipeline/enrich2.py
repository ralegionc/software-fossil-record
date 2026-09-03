import json
d=json.load(open('fossil_data.json'))
YEARS=d['years']; REL=d['rel_years']
sp=d['specimens']
# JS ecosystem download totals per year (charted only)
js=[s for s in sp if s.get('dl')]
tot_js=[sum((s['dl'][i] or 0) for s in js) for i in range(len(YEARS))]
# Python release-activity totals per year (rel), for python-eco specimens with rel
py=[s for s in sp if s['eco']=='Python' and s.get('rel')]
tot_py=[sum(s['rel'][i] for s in py) for i in range(len(REL))]
def argmax(a): return max(range(len(a)),key=lambda i:a[i])
for s in sp:
    if s.get('dl'):
        sh=[(s['dl'][i] or 0)/tot_js[i] if tot_js[i] else 0 for i in range(len(YEARS))]
        s['golden_age']=YEARS[argmax(sh)]
    elif s['eco']=='Python' and s.get('rel'):
        sh=[s['rel'][i]/tot_py[i] if tot_py[i] else 0 for i in range(len(REL))]
        # ignore zero-tail before birth
        s['golden_age']=REL[argmax(sh)]
    # curated keep as-is
# manual corrections for known-moribund oddities
fix={'web.py':('endangered',2009)}
for s in sp:
    if s['name'] in fix:
        s['status'],s['golden_age']=fix[s['name']]
json.dump(d,open('fossil_data.json','w'),separators=(',',':'))
order={'extinct':0,'endangered':1,'living-fossil':2,'rising':3,'thriving':4}
print("Relative-prominence golden ages:")
for s in sorted(sp,key=lambda x:(order.get(x['status'],9),x.get('golden_age') or 0)):
    print(f"  {s['status']:13s} {s['name']:18s} born {s['born']} GOLDEN {s['golden_age']} death {s.get('death') or s.get('last_release') or '-'}")
