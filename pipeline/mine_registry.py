import json, urllib.request, ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
def get(url):
    try:
        req=urllib.request.Request(url, headers={'User-Agent':'foss-archaeology/1.0'})
        return json.load(urllib.request.urlopen(req, timeout=30, context=ctx))
    except Exception as e:
        return {'__error__':str(e)}

npm_pkgs=["jquery","underscore","lodash","backbone","knockout","ember-source","angular",
"react","vue","svelte","preact","solid-js","grunt","gulp","bower","browserify","webpack",
"requirejs","vite","esbuild","coffee-script","coffeescript","typescript","moment","date-fns",
"dayjs","express","koa","fastify","mocha","jasmine","jest","karma","gatsby","next","parcel"]

npm={}
for p in npm_pkgs:
    d=get(f"https://registry.npmjs.org/{p}")
    if '__error__' in d or 'time' not in d:
        npm[p]={'error':d.get('__error__','no time')}; continue
    t=d['time']
    created=t.get('created'); modified=t.get('modified')
    vers={k:v for k,v in t.items() if k not in ('created','modified')}
    by_year={}
    for k,v in vers.items():
        y=v[:4]
        if y.isdigit(): by_year[y]=by_year.get(y,0)+1
    last=max(vers.values()) if vers else None
    npm[p]={'created':created[:10] if created else None,
            'last_release':(last or '')[:10],
            'n_versions':len(vers),
            'releases_by_year':dict(sorted(by_year.items()))}
json.dump(npm, open('npm_registry.json','w'), indent=0)

pypi_pkgs=["django","flask","bottle","tornado","fastapi","pyramid","web.py","zope.interface",
"twisted","gevent","numpy","pandas","scipy","scikit-learn","matplotlib","theano","tensorflow",
"torch","keras","chainer","nose","pytest","six","requests","beautifulsoup4","setuptools",
"sqlalchemy","celery","pillow","virtualenv","pip"]
pypi={}
for p in pypi_pkgs:
    d=get(f"https://pypi.org/pypi/{p}/json")
    if '__error__' in d or 'releases' not in d:
        pypi[p]={'error':d.get('__error__','no releases')}; continue
    rel=d['releases']; dated=[]
    for v,files in rel.items():
        ts=[f['upload_time'][:10] for f in files if f.get('upload_time','')[:4].isdigit()]
        if ts: dated.append((v,min(ts)))
    dated=[x for x in dated if x[1]>'1995']
    dated.sort(key=lambda x:x[1])
    by_year={}
    for v,dt in dated:
        y=dt[:4]; by_year[y]=by_year.get(y,0)+1
    pypi[p]={'created':dated[0][1] if dated else None,
             'last_release':dated[-1][1] if dated else None,
             'n_versions':len(dated),
             'releases_by_year':dict(sorted(by_year.items()))}
json.dump(pypi, open('pypi_registry.json','w'), indent=0)

# compact summaries
print("NPM registry mined:", sum(1 for v in npm.values() if 'error' not in v), "ok /", len(npm))
for p,v in npm.items():
    if 'error' in v: print(f"  ERR {p}: {v['error'][:40]}")
    else: print(f"  {p:14s} born {v['created']}  last {v['last_release']}  vers {v['n_versions']}")
print("\nPyPI registry mined:", sum(1 for v in pypi.values() if 'error' not in v), "ok /", len(pypi))
for p,v in pypi.items():
    if 'error' in v: print(f"  ERR {p}: {v['error'][:40]}")
    else: print(f"  {p:16s} born {v['created']}  last {v['last_release']}  vers {v['n_versions']}")
