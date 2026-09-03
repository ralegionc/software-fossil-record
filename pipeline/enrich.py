import json
d=json.load(open('fossil_data.json'))
npm_reg=json.load(open('npm_registry.json'))
pypi_reg=json.load(open('pypi_registry.json'))
REL_YEARS=list(range(2008,2027))
d['rel_years']=REL_YEARS
# curated golden ages for pre-instrumentation fossils (no registry telemetry)
CUR_PEAK={"flash":2009,"silverlight":2010,"applet":2004,"prototype":2008,
          "mootools":2008,"yui":2009,"dojo":2009}
def rel_array(reg):
    rby=(reg or {}).get('releases_by_year') or {}
    return [int(rby.get(str(y),0)) for y in REL_YEARS]
for s in d['specimens']:
    sid=s['id']
    reg=npm_reg.get(sid) or pypi_reg.get(sid)
    if reg and reg.get('releases_by_year'):
        rel=rel_array(reg)
        s['rel']=rel
        tot=sum(rel)
        # golden age = year of peak development activity (weighted, ignore tiny tails)
        if tot>0:
            gi=max(range(len(rel)),key=lambda i:rel[i])
            s['golden_age']=REL_YEARS[gi]
        else:
            s['golden_age']=s.get('born')
    else:
        s['rel']=None
        s['golden_age']=CUR_PEAK.get(sid, s.get('born'))
json.dump(d,open('fossil_data.json','w'),separators=(',',':'))

# validation: golden age vs status (extinct things should have PAST golden ages)
print("Golden ages (development-activity peak):")
order={'extinct':0,'endangered':1,'living-fossil':2,'rising':3,'thriving':4}
for s in sorted(d['specimens'],key=lambda x:(order.get(x['status'],9), x.get('golden_age') or 0)):
    tag='CHART' if s['dl'] else ('rel' if s['rel'] else 'curated')
    print(f"  {s['status']:13s} {s['name']:18s} born {s['born']} golden {s['golden_age']} death {s.get('death') or s.get('last_release') or '-'}  [{tag}]")
print("\nbytes:",len(open('fossil_data.json').read()))
