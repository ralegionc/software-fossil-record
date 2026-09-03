import json

YEARS = list(range(2015, 2027))  # 2015..2026 (2026 partial -> annualized)
ANN2026 = 365.0/197.0  # Jan1..Jul16 2026

# ---- REAL mined npm annual downloads (2015..2026, 2026 = Jan1-Jul16 partial) ----
NPM_DL = {
"jquery":[5863509,23704388,46245374,82856268,143231267,181503384,212433651,258661969,361285537,555180247,764652166,516652847],
"backbone":[3749934,7501890,8541489,12058033,20026981,26447137,26887533,30137285,29266442,28825968,33974535,27355832],
"knockout":[119820,415419,480674,776629,1376654,2076175,3118163,3376919,3713719,4416263,5093506,3583286],
"angular":[2014636,5871683,11324074,17731840,22368181,26441461,28267841,27242157,25171274,21105260,23515954,14692202],
"react":[4755210,21890302,59087915,139289057,281132189,404626778,564012471,820923785,1040723647,1250332352,2128780366,3102100605],
"vue":[210685,1577920,7929986,23123162,52420687,86718350,126598981,326294093,201966500,257051544,349448419,304489237],
"svelte":[0,4166,94755,404123,1257702,3755341,8889715,64779063,42399628,62739449,102749507,109508100],
"ember-source":[0,1458,1207710,3273264,4914573,6422741,8065786,8100331,8145848,8724171,11176942,7014500],
"preact":[1309,118580,843534,3368103,8315744,16533343,36791556,76896067,125344965,193678471,366427984,464913857],
"grunt":[13902839,21649089,23822772,25959299,29754046,33637032,35543528,38422684,37976739,40320913,40035330,28944766],
"gulp":[13207683,28285825,37579840,44638127,62007658,68023738,72397503,72867158,69301507,70980656,85558257,52968660],
"bower":[17547439,27775228,28133666,23213865,19048815,17365602,17165726,16810735,15586298,15244687,15843591,9599786],
"browserify":[20382126,25920499,30820378,32820207,33438107,46006075,74162467,108854018,101697545,75144748,84729934,46990005],
"webpack":[5091632,24153653,89248955,197042433,391996238,598743684,846359882,1200229367,1352511636,1336637216,1609879010,1199449490],
"requirejs":[6875723,10995374,12084621,13828877,18332353,28950862,27974667,34075277,43745363,57051554,97459872,89765573],
"vite":[0,0,0,0,0,244442,9090090,67878568,286189860,683530804,1900821048,2686684664],
"esbuild":[0,0,37,143,126,1767074,49547752,326789100,806928360,1625760413,3175442142,4871423999],
"coffee-script":[31078687,51690341,57613553,53242447,51806735,52940090,51635775,42679537,40213137,38377255,44654858,27695112],
"typescript":[3222407,20541992,68137687,155137205,322833314,617736864,1056713957,1653105599,2102720029,2859919375,4470024378,4671788841],
"underscore":[77590522,132134061,153828789,269014858,331371169,374913474,441538301,481038561,605996372,631322489,749792825,584502199],
"lodash":[151747433,358114907,529773039,811672475,1179043606,1594716063,2141561232,2327423566,2491212302,2672507857,3639311768,3575015712],
"moment":[21789664,61813158,124324497,252480446,452831986,661168496,857471601,986904676,1061682705,1066810921,1231668354,854726115],
"date-fns":[5175,332487,11183308,57561363,167956912,348697899,536278887,711981743,844176204,1049328452,1601416311,1885087575],
"dayjs":[0,0,0,1074043,13958722,103329692,291719192,544529794,849664174,1022501899,1334268677,1248087667],
"koa":[487038,1611011,3710419,8900344,17112438,26677876,50177107,65650066,78444737,101804274,216962886,190620902],
"fastify":[0,337,38313,349484,2371294,6530448,12873853,31834592,59665666,90881273,137592969,180239135],
"mocha":[20955895,41056144,67081315,100951109,147477884,225436304,266785573,343505547,375612288,418982382,576992782,363881352],
"jasmine":[3714990,11277974,23641858,39742667,63321872,84120164,96997622,94973516,83138402,72520139,74863284,37275735],
"jest":[88755,1303049,22643122,86332579,224382318,400627949,626239722,879200409,1076770431,1212511477,1587358548,1145810677],
"karma":[11088860,22501183,37677921,53337523,72451265,91878292,106998970,123722438,126294676,130185371,152981801,89423345],
"gatsby":[3246,61186,1448231,6569507,13007249,19928813,21237496,23769671,18108906,15717228,15334350,8697123],
"next":[38007,101294,975048,4329409,11817102,33350085,80858342,147144562,228530968,340138881,620605398,960117186],
"parcel":[173,249,577,134968,1004724,2503007,3540131,6856530,9159810,10256138,12399306,9511234],
"solid-js":[0,0,0,4323,30568,96401,712830,1625020,5644937,15205815,34452365,56295371],
"angular-core":[None,None,19886122,39965244,59344721,88221266,134305106,154426026,165835802,175656820,205166116,140786747],
}

# annualize partial 2026 (last value) for charting
def annualize(series):
    if series is None: return None
    s=list(series)
    if s[-1] is not None:
        s[-1]=int(round(s[-1]*ANN2026))
    return s
NPM_DL_ANN={k:annualize(v) for k,v in NPM_DL.items()}

# ---- load registry mining ----
npm_reg=json.load(open('npm_registry.json'))
pypi_reg=json.load(open('pypi_registry.json'))

# ---- current pulse snapshots (pypistats recent, live) ----
PULSE={ # last_month downloads
 "chainer":14716,"nose":9450005,"tensorflow":18883543,"numpy":985751986,
}

# ---- CURATED metadata. clade codes below ----
# status: extinct / endangered / living-fossil / thriving / rising / dormant
M = {
# ---- DOM / Ajax radiation ----
"jquery":dict(name="jQuery",eco="JS",clade="dom",parent="dhtml",born=2006,status="living-fossil",peak=2025,
  epitaph="Still installed on ~70% of the web. Development slowed to a crawl, but it simply refuses to die.",
  replaced="native DOM / React",note="The apex predator of 2008 became the cockroach of the web: everywhere, unkillable, quietly ubiquitous."),
"underscore":dict(name="Underscore.js",eco="JS",clade="util",parent="dhtml",born=2009,status="endangered",peak=2025,
  epitaph="Outcompeted by its own fork. Lodash ate its niche whole.",replaced="Lodash / native ES6",
  note="Every array it helped map, some later library did faster."),
"lodash":dict(name="Lodash",eco="JS",clade="util",parent="underscore",born=2012,status="living-fossil",peak=2024,
  epitaph="A fork that devoured its parent, now slowly hollowed out by native JavaScript.",replaced="native ES2023",
  note="3.5B downloads a year for functions the language finally learned on its own."),

# ---- MV* / first SPA radiation (the Cambrian) ----
"backbone":dict(name="Backbone.js",eco="JS",clade="mvc",parent="jquery",born=2010,status="endangered",peak=2022,
  epitaph="The skeleton that taught the web structure. Its descendants ate its lunch.",replaced="React / Vue",
  note="It gave the SPA its first spine. Then heavier, cleverer creatures evolved."),
"knockout":dict(name="Knockout.js",eco="JS",clade="mvc",parent="dhtml",born=2010,status="endangered",peak=2025,
  epitaph="Pioneered two-way binding, then watched Angular and Vue take the credit.",replaced="Vue / Angular",
  note="Observables before they were cool. A quiet, competent relic."),
"angular":dict(name="AngularJS (1.x)",eco="JS",clade="mvc",parent="dhtml",born=2010,status="extinct",peak=2021,
  epitaph="Killed by its own successor. Google ended support Jan 2022; the community kept the corpse warm.",
  replaced="Angular (2+)",note="A whole generation's first framework. Then Angular 2 rewrote everything and orphaned it."),
"ember-source":dict(name="Ember.js",eco="JS",clade="mvc",parent="dhtml",born=2011,status="endangered",peak=2025,
  epitaph="Convention over configuration, in a world that chose React's chaos.",replaced="React ecosystem",
  note="Beloved by a shrinking, devoted tribe. The last of the opinionated monoliths."),

# ---- Component / VDOM radiation ----
"react":dict(name="React",eco="JS",clade="component",parent="web",born=2013,status="thriving",peak=2026,
  epitaph="The asteroid. Everything before it is measured as 'pre-React'.",replaced="—",
  note="Turned the UI into a function of state and reset the entire food chain."),
"preact":dict(name="Preact",eco="JS",clade="component",parent="react",born=2015,status="rising",peak=2026,
  epitaph="React's 3KB shadow — quietly powering an enormous, invisible long tail.",replaced="—",
  note="Same API, a fraction of the mass. A successful mimic species."),
"vue":dict(name="Vue.js",eco="JS",clade="component",parent="react",born=2014,status="thriving",peak=2025,
  epitaph="The people's framework. Survived the wars by being pleasant.",replaced="—",
  note="Built by one person as a nicer Angular; became a superpower of the ecosystem."),
"svelte":dict(name="Svelte",eco="JS",clade="component",parent="react",born=2016,status="rising",peak=2026,
  epitaph="Deleted the framework and shipped the compiler instead.",replaced="—",
  note="No virtual DOM. Heresy that turned out to be evolution."),
"solid-js":dict(name="SolidJS",eco="JS",clade="component",parent="react",born=2018,status="rising",peak=2026,
  epitaph="React's ergonomics, fine-grained reactivity's speed. A young, fast predator.",replaced="—",
  note="Small but climbing — the kind of thing that becomes the next asteroid or the next fossil."),
"angular-core":dict(name="Angular (2+)",eco="JS",clade="component",parent="angular",born=2016,status="thriving",peak=2026,
  epitaph="Rose from the ashes of the framework it euthanized.",replaced="—",
  note="A total rewrite that abandoned its own name's history to survive the enterprise."),

# ---- Build tools / module systems ----
"requirejs":dict(name="RequireJS",eco="JS",clade="build",parent="web",born=2011,status="endangered",peak=2025,
  epitaph="AMD modules: a heroic workaround for a problem the language eventually solved.",replaced="ES modules / bundlers",
  note="Its download count still ticks up from ancient enterprise intranets that time forgot."),
"browserify":dict(name="Browserify",eco="JS",clade="build",parent="web",born=2011,status="endangered",peak=2022,
  epitaph="Made Node modules run in browsers, then handed the crown to webpack.",replaced="webpack / esbuild",
  note="The first to say 'require() in the browser' out loud."),
"bower":dict(name="Bower",eco="JS",clade="build",parent="web",born=2012,status="extinct",peak=2017,
  epitaph="Front-end package manager. Officially told everyone to leave in 2017 and locked the door in 2022.",
  replaced="npm / yarn",note="A rare fossil that wrote its own extinction notice into its README."),
"grunt":dict(name="Grunt",eco="JS",clade="build",parent="web",born=2012,status="endangered",peak=2024,
  epitaph="The original task runner. Configuration so verbose it summoned its own replacement.",replaced="npm scripts / Vite",
  note="Thousands of Gruntfiles still run nightly in CI, mummified and undisturbed."),
"gulp":dict(name="Gulp",eco="JS",clade="build",parent="grunt",born=2013,status="endangered",peak=2025,
  epitaph="Streams over config. Beat Grunt, then bundlers made the whole niche obsolete.",replaced="Vite / esbuild",
  note="'Code over configuration' — a good idea, arriving just as the ground shifted."),
"webpack":dict(name="webpack",eco="JS",clade="build",parent="browserify",born=2012,status="living-fossil",peak=2025,
  epitaph="Won the bundler wars so completely it became the incumbent everyone now flees.",replaced="Vite (in progress)",
  note="Still colossal, but the young esbuild/Vite carnivores are circling."),
"parcel":dict(name="Parcel",eco="JS",clade="build",parent="webpack",born=2017,status="endangered",peak=2025,
  epitaph="Zero-config bundling, out-evolved by an even-zero-er-config rival.",replaced="Vite",
  note="Briefly the darling. The window between hype and Vite was very short."),
"esbuild":dict(name="esbuild",eco="JS",clade="build",parent="webpack",born=2020,status="thriving",peak=2026,
  epitaph="Rewrote bundling in Go and made everything before it feel geological.",replaced="—",
  note="100x faster. It didn't compete on features; it competed on physics."),
"vite":dict(name="Vite",eco="JS",clade="build",parent="esbuild",born=2020,status="thriving",peak=2026,
  epitaph="The apex tool of the era. Ate webpack's lunch, dinner, and reservation.",replaced="—",
  note="From zero to the default in five years. Fastest radiation in the record."),

# ---- Compile-to-JS ----
"coffee-script":dict(name="CoffeeScript",eco="JS",clade="lang",parent="web",born=2010,status="extinct",peak=2017,
  epitaph="Made JavaScript beautiful, then ES6 stole every good idea and shipped it natively.",replaced="ES6 / TypeScript",
  note="The purest fossil in the record: development died in 2017, yet CI robots still download it 40M times a year."),
"typescript":dict(name="TypeScript",eco="JS",clade="lang",parent="coffee-script",born=2012,status="thriving",peak=2026,
  epitaph="The compile-to-JS language that actually won — by adding types, not syntax sugar.",replaced="—",
  note="CoffeeScript's spiritual heir, now nearly unavoidable. 4.6B downloads and climbing."),

# ---- Date libraries ----
"moment":dict(name="Moment.js",eco="JS",clade="date",parent="web",born=2011,status="endangered",peak=2024,
  epitaph="Declared itself a 'legacy project' in 2020 and asked you, politely, to stop using it.",replaced="date-fns / Day.js",
  note="Mutable, heavy, and beloved. A living fossil that told everyone it was already extinct."),
"date-fns":dict(name="date-fns",eco="JS",clade="date",parent="moment",born=2015,status="rising",peak=2026,
  epitaph="Immutable, tree-shakeable, modular. Everything Moment couldn't become.",replaced="—",
  note="Won by being a toolbox instead of a monolith."),
"dayjs":dict(name="Day.js",eco="JS",clade="date",parent="moment",born=2018,status="rising",peak=2025,
  epitaph="Moment's API in 2KB. The clean-room reincarnation.",replaced="—",
  note="Same feel, 1/40th the mass. Convergent evolution, on purpose."),

# ---- Testing ----
"jasmine":dict(name="Jasmine",eco="JS",clade="test",parent="web",born=2010,status="endangered",peak=2021,
  epitaph="Behavior-driven testing's elder. Jest borrowed its DNA and its users.",replaced="Jest / Vitest",
  note="describe() and it() are its living descendants everywhere."),
"mocha":dict(name="Mocha",eco="JS",clade="test",parent="web",born=2011,status="endangered",peak=2025,
  epitaph="The flexible classic, slowly boxed out by all-in-one rivals.",replaced="Jest / Vitest",
  note="Still huge, but the young test frameworks come with batteries included."),
"karma":dict(name="Karma",eco="JS",clade="test",parent="jasmine",born=2013,status="extinct",peak=2024,
  epitaph="The Angular team's test runner. Deprecated by its own maintainers in 2023.",replaced="Web Test Runner / Vitest",
  note="A browser test runner made obsolete by faster headless newcomers."),
"jest":dict(name="Jest",eco="JS",clade="test",parent="jasmine",born=2014,status="thriving",peak=2025,
  epitaph="Facebook's batteries-included testing behemoth. Zero-config, total dominance.",replaced="—",
  note="Made testing painless enough that people actually did it."),

# ---- Node servers ----
"express":dict(name="Express",eco="JS",clade="server",parent="web",born=2010,status="living-fossil",peak=2026,
  epitaph="The Node server that never left. Minimal, ancient, still #1.",replaced="—",
  note="(npm's counters lost its early years — a gap in the fossil record, not in its reign.)",nochart=True),
"koa":dict(name="Koa",eco="JS",clade="server",parent="express",born=2013,status="endangered",peak=2025,
  epitaph="Express's async-first successor that never quite inherited the throne.",replaced="Fastify / Express 5",
  note="The Express team's 'next Express' that Express itself outlived."),
"fastify":dict(name="Fastify",eco="JS",clade="server",parent="express",born=2016,status="rising",peak=2026,
  epitaph="Express, but fast and typed. Quietly winning the new builds.",replaced="—",
  note="Performance as a personality. It's working."),

# ---- Meta-frameworks ----
"next":dict(name="Next.js",eco="JS",clade="meta",parent="react",born=2016,status="thriving",peak=2026,
  epitaph="Turned React into a full framework and, arguably, into a business.",replaced="—",
  note="The apex of the meta-framework age."),
"gatsby":dict(name="Gatsby",eco="JS",clade="meta",parent="react",born=2015,status="endangered",peak=2021,
  epitaph="The React static-site darling. Peaked in 2021, acquired by Netlify, then wound down.",replaced="Next.js / Astro",
  note="A textbook rise-and-fall inside the record's most recent strata — extinction, live."),

# ---- Python web ----
"django":dict(name="Django",eco="Python",clade="pyweb",parent="web",born=2005,status="living-fossil",peak=2026,
  epitaph="The web framework for perfectionists with deadlines. Twenty years and still shipping.",replaced="—",
  note="Batteries included, and the batteries never ran out."),
"flask":dict(name="Flask",eco="Python",clade="pyweb",parent="web",born=2010,status="thriving",peak=2026,
  epitaph="The micro-framework that started as an April Fools' joke and outlived most of its rivals.",replaced="—",
  note="Small core, infinite extensions. A stable, thriving elder."),
"bottle":dict(name="Bottle",eco="Python",clade="pyweb",parent="web",born=2009,status="endangered",peak=2018,
  epitaph="A whole web framework in a single file. Elegant, and increasingly alone.",replaced="Flask / FastAPI",
  note="Still maintained, barely visited."),
"tornado":dict(name="Tornado",eco="Python",clade="pyweb",parent="web",born=2009,status="endangered",peak=2016,
  epitaph="Async Python before async was in the language. FriendFeed's gift, now a relic.",replaced="asyncio / FastAPI",
  note="Solved async so early the language later made it redundant."),
"pyramid":dict(name="Pyramid",eco="Python",clade="pyweb",parent="zope",born=2010,status="endangered",peak=2015,
  epitaph="The Pylons/Zope bloodline's last serious contender.",replaced="Django / FastAPI",
  note="Enterprise-grade and quietly fading."),
"web.py":dict(name="web.py",eco="Python",clade="pyweb",parent="web",born=2006,status="extinct",peak=2009,
  epitaph="Aaron Swartz's minimalist framework. Its author gone, its release cadence a flatline.",replaced="Flask",
  note="Sixteen releases in nineteen years. A near-fossil kept alive by memory."),
"fastapi":dict(name="FastAPI",eco="Python",clade="pyweb",parent="flask",born=2018,status="thriving",peak=2026,
  epitaph="Type hints + async + speed. The fastest-rising vertebrate in Python's web clade.",replaced="—",
  note="Made Python APIs feel modern. The clear apex of the 2020s."),

# ---- Python ML ----
"theano":dict(name="Theano",eco="Python",clade="pyml",parent="numpy",born=2010,status="extinct",peak=2016,
  epitaph="The grandfather of deep-learning frameworks. Development officially ended in 2017.",replaced="TensorFlow / PyTorch",
  note="Montreal's pioneer. Every modern framework stands on its computational-graph bones. ~15K downloads/mo remain."),
"tensorflow":dict(name="TensorFlow",eco="Python",clade="pyml",parent="theano",born=2015,status="endangered",peak=2021,
  epitaph="Google's giant. Won the 2010s, then researchers quietly defected to PyTorch.",replaced="PyTorch",
  note="Still ~19M downloads/mo — enormous, but the research frontier moved on."),
"keras":dict(name="Keras",eco="Python",clade="pyml",parent="theano",born=2015,status="endangered",peak=2020,
  epitaph="The friendly face on Theano, then TensorFlow. Its host shifted beneath it.",replaced="PyTorch / Keras 3",
  note="Made deep learning approachable; then approachable moved to torch."),
"chainer":dict(name="Chainer",eco="Python",clade="pyml",parent="numpy",born=2015,status="extinct",peak=2018,
  epitaph="Invented define-by-run — then handed the idea to PyTorch and retired in 2019.",replaced="PyTorch",
  note="Preferred Networks ended it and joined the PyTorch camp. Down to ~15K downloads/mo — a true relict."),
"torch":dict(name="PyTorch",eco="Python",clade="pyml",parent="chainer",born=2016,status="thriving",peak=2026,
  epitaph="Took Chainer's define-by-run, added Facebook, and conquered research.",replaced="—",
  note="The apex predator of the AI age's ML clade."),
"scikit-learn":dict(name="scikit-learn",eco="Python",clade="pyml",parent="numpy",born=2010,status="living-fossil",peak=2026,
  epitaph="Classical ML's bedrock. Deep learning came and went in fashion; sklearn just kept working.",replaced="—",
  note="Not everything is a neural net. This is where the rest lives."),

# ---- Python compat / test ----
"nose":dict(name="nose",eco="Python",clade="pytest",parent="web",born=2010,status="extinct",peak=2015,
  epitaph="Python's test runner of the 2010s. Unmaintained since 2015, officially in 'maintenance mode = dead'.",replaced="pytest",
  note="The definitive zombie: no development for a decade, yet ~9M downloads a month from legacy CI."),
"pytest":dict(name="pytest",eco="Python",clade="pytest",parent="web",born=2009,status="thriving",peak=2026,
  epitaph="Assert-based testing that made unittest feel like paperwork.",replaced="—",
  note="Outlived nose, absorbed its users, became the default."),
"six":dict(name="six",eco="Python",clade="compat",parent="web",born=2010,status="endangered",peak=2020,
  epitaph="The Python 2/3 bridge. When Python 2 died on Jan 1 2020, six's whole reason for existing died with it.",
  replaced="Python 3 (native)",note="Named for 2×3. A monument to a migration that's finally over."),

# ---- Pre-instrumentation ancient fossils (no download telemetry) ----
"flash":dict(name="Flash / ActionScript",eco="Web",clade="plugin",parent="web",born=1996,death=2020,status="extinct",peak=2009,
  epitaph="Ruled rich web media for a decade. Steve Jobs wrote the obituary in 2010; Adobe pulled the plug Dec 31, 2020.",
  replaced="HTML5 / <canvas> / WebGL",note="The largest mass extinction in web history. An entire creative ecosystem gone.",nochart=True),
"silverlight":dict(name="Silverlight",eco="Web",clade="plugin",parent="web",born=2007,death=2021,status="extinct",peak=2010,
  epitaph="Microsoft's Flash rival. Outlived by the thing it copied, ended Oct 2021.",replaced="HTML5",
  note="A plugin-era predator that never found enough prey.",nochart=True),
"applet":dict(name="Java Applets",eco="Web",clade="plugin",parent="web",born=1995,death=2019,status="extinct",peak=2004,
  epitaph="'Write once, run anywhere' in the browser. Deprecated 2017, removed from the JDK 2019.",replaced="JavaScript",
  note="The original heavy client. Killed by security holes and the open web.",nochart=True),
"prototype":dict(name="Prototype.js",eco="JS",clade="dom",parent="dhtml",born=2005,death=2015,status="extinct",peak=2008,
  epitaph="Rails' default JS library and the reason a generation learned Ajax. jQuery ate it alive.",replaced="jQuery",
  note="It extended native prototypes — the very sin that doomed it.",nochart=True),
"mootools":dict(name="MooTools",eco="JS",clade="dom",parent="dhtml",born=2006,death=2015,status="extinct",peak=2008,
  epitaph="jQuery's great rival of 2008. Lost the war so completely that browsers added a quirk to avoid breaking it.",
  replaced="jQuery",note="'smooth, sleek, sexy' — and extinct by 2015.",nochart=True),
"yui":dict(name="YUI",eco="JS",clade="dom",parent="dhtml",born=2006,death=2014,status="extinct",peak=2009,
  epitaph="Yahoo's industrial-strength library. Yahoo stopped developing it in 2014 as Yahoo itself faded.",replaced="jQuery / React",
  note="Fell with the empire that built it.",nochart=True),
"dojo":dict(name="Dojo Toolkit",eco="JS",clade="dom",parent="dhtml",born=2005,death=2018,status="extinct",peak=2009,
  epitaph="The 'enterprise' toolkit with everything. Comprehensive, heavy, and out-evolved.",replaced="jQuery / React",
  note="Tried to be the standard library the web never asked for.",nochart=True),
}

# ---- phylogeny helper nodes (roots with no data) ----
ROOTS = {
 "web":dict(name="The Open Web",born=1991,note="HTML, HTTP, the browser — the primordial substrate."),
 "dhtml":dict(name="DHTML / Ajax",born=2004,note="The 2005 'Web 2.0' event: XMLHttpRequest makes the page come alive."),
 "zope":dict(name="Zope",born=1998,note="Python's ancient application-server ancestor."),
 "numpy":dict(name="NumPy",born=2006,note="The numerical bedrock all of Python's ML clade grows from."),
}

# ---- eras (stratigraphic layers) ----
ERAS = [
 dict(id="precambrian",name="The Primordial Web",years="1995–2004",color="#3a2e24",
   summary="Server-rendered pages, CGI/Perl, PHP, and the first plugins. Flash and Java applets bring motion to a static world.",
   defining=["Perl/CGI","PHP","Flash","Java Applets"],extinct=["cgi-bin scripts"]),
 dict(id="ajax",name="The Ajax Explosion",years="2005–2009",color="#4a3826",
   summary="XMLHttpRequest ignites 'Web 2.0'. A radiation of DOM libraries — Prototype, MooTools, Dojo, YUI — and one survivor: jQuery.",
   defining=["jQuery","Prototype","MooTools","Rails"],extinct=["Prototype","MooTools","YUI"]),
 dict(id="cambrian",name="The SPA Cambrian",years="2010–2014",color="#5a4a2e",
   summary="The single-page-app explosion. Backbone, AngularJS, Ember, Knockout, CoffeeScript, RequireJS, Grunt and Bower fill every niche at once.",
   defining=["Backbone","AngularJS","CoffeeScript","Grunt","Bower"],extinct=["CoffeeScript","Bower","AngularJS"]),
 dict(id="wars",name="The Framework Wars",years="2015–2019",color="#6b5a30",
   summary="React vs Angular vs Vue. webpack and Babel industrialize the front end. jQuery begins its long decline; the first task runners fade.",
   defining=["React","Angular 2","Vue","webpack","TypeScript"],extinct=["Grunt","Gulp","Browserify (decline)"]),
 dict(id="consolidation",name="The Great Consolidation",years="2020–2023",color="#7a6836",
   summary="React hegemony and TypeScript everywhere. Vite and esbuild displace the webpack era. Flash dies; Python 2 dies; Moment retires; Bower and Karma are laid to rest.",
   defining=["TypeScript","Vite","esbuild","Next.js"],extinct=["Flash","Python 2","Moment","Karma","IE11"]),
 dict(id="ai",name="The Meta-Framework & AI Age",years="2024–2026",color="#8a7a45",
   summary="Meta-frameworks (Next, Nuxt, SvelteKit) and the AI boom. PyTorch overtakes TensorFlow; esbuild/Vite dominate; the tooling churn accelerates.",
   defining=["Next.js","PyTorch","Vite","FastAPI","Astro"],extinct=["Gatsby (winding down)","TensorFlow (research decline)"]),
]

# ---- mass extinction events ----
EVENTS = [
 dict(year=2010.4,name="Jobs vs Flash",detail="Apple's 'Thoughts on Flash' bars it from iOS. The countdown to Flash's extinction begins.",kills=["flash"]),
 dict(year=2013.7,name="The React Impact",detail="Facebook open-sources React. The component/VDOM model resets the entire front-end food chain.",kills=[]),
 dict(year=2016.9,name="The Angular Schism",detail="Angular 2 ships as a total rewrite, orphaning AngularJS 1.x and splitting the lineage.",kills=["angular"]),
 dict(year=2017.7,name="Bower's Last Words",detail="Bower deprecates itself and tells users to migrate to npm/yarn.",kills=["bower"]),
 dict(year=2017.9,name="CoffeeScript Flatlines",detail="Final real CoffeeScript release. ES6 has absorbed its every feature.",kills=["coffee-script"]),
 dict(year=2020.0,name="Python 2 EOL",detail="Jan 1, 2020: Python 2 reaches end of life after a decade-long migration. 'six' loses its purpose.",kills=["six"]),
 dict(year=2020.7,name="Moment Retires",detail="Moment.js declares itself a legacy project and recommends alternatives.",kills=["moment"]),
 dict(year=2020.99,name="Flash Extinction",detail="Dec 31, 2020: Adobe ends Flash Player. The largest single extinction in web history.",kills=["flash"]),
 dict(year=2022.0,name="AngularJS EOL",detail="Google ends AngularJS long-term support. The framework of the early 2010s is officially dead.",kills=["angular"]),
 dict(year=2023.5,name="Karma Deprecated",detail="The Angular team deprecates Karma; faster headless runners have won.",kills=["karma"]),
 dict(year=2024.5,name="Gatsby Winds Down",detail="Netlify halts active Gatsby development; the React-SSG darling declines.",kills=["gatsby"]),
]

CLADES = {
 "dom":dict(name="DOM & Ajax libraries",color="#e0a458"),
 "util":dict(name="Utility belts",color="#c9b458"),
 "mvc":dict(name="MV* / first SPAs",color="#d98859"),
 "component":dict(name="Component / VDOM",color="#5fb4a2"),
 "build":dict(name="Build tools & bundlers",color="#8d9db6"),
 "lang":dict(name="Compile-to-JS",color="#b18fcf"),
 "date":dict(name="Date & time",color="#7ba6c9"),
 "test":dict(name="Testing",color="#c98fa6"),
 "server":dict(name="Node servers",color="#6fae7a"),
 "meta":dict(name="Meta-frameworks",color="#4f9d8a"),
 "pyweb":dict(name="Python web",color="#4b8bbe"),
 "pyml":dict(name="Python ML/AI",color="#ee7b4d"),
 "pytest":dict(name="Python testing",color="#c98fa6"),
 "compat":dict(name="Python compat",color="#9a8f7a"),
 "plugin":dict(name="Browser plugins",color="#8a5a4a"),
}

# ---- build specimen records ----
def peak_from(series):
    if not series: return None,None
    best=-1;bi=0
    for i,v in enumerate(series):
        if v is not None and v>best: best=v;bi=i
    return YEARS[bi],best

specimens=[]
for sid,m in M.items():
    dl = None if m.get("nochart") else NPM_DL_ANN.get(sid)
    reg = npm_reg.get(sid) or pypi_reg.get(sid) or {}
    rby = reg.get("releases_by_year")
    born = m.get("born")
    # death: prefer curated; else registry last_release year if project looks dead
    death = m.get("death")
    last_rel = reg.get("last_release")
    pk_year, pk_val = peak_from(dl)
    rec = dict(
        id=sid, name=m["name"], eco=m["eco"], clade=m["clade"], parent=m.get("parent"),
        status=m["status"], born=born, death=death,
        last_release=last_rel, first_release=reg.get("created"),
        n_versions=reg.get("n_versions"),
        peak_year=pk_year, peak_val=pk_val,
        epitaph=m["epitaph"], replaced=m.get("replaced","—"), note=m.get("note",""),
        dl=dl, releases_by_year=rby,
        current_pulse=PULSE.get(sid),
        latest_dl=(dl[-1] if dl else None),
    )
    specimens.append(rec)

out=dict(
 generated="2026-07-17", years=YEARS, ann_note="2026 value annualized from Jan 1–Jul 16 actuals.",
 clades=CLADES, eras=ERAS, events=EVENTS, roots=ROOTS,
 specimens=specimens,
 provenance=dict(
   npm_downloads="api.npmjs.org/downloads (annual point queries, 2015-01-10 to 2026-07-16)",
   npm_registry="registry.npmjs.org (version publish timelines)",
   pypi_registry="pypi.org/pypi/<pkg>/json (release upload timelines)",
   pypi_pulse="pypistats.org (recent downloads)",
   n_npm=len([s for s in specimens if s['dl']]),
   n_registry=len(npm_reg)+len(pypi_reg),
 ),
)
json.dump(out, open('fossil_data.json','w'), separators=(',',':'))

# ---- validation summary ----
print("SPECIMENS:",len(specimens))
from collections import Counter
print("by status:",dict(Counter(s['status'] for s in specimens)))
print("by eco:",dict(Counter(s['eco'] for s in specimens)))
print("with real npm dl series:",len([s for s in specimens if s['dl']]))
print()
print("Sanity — peak year & latest annualized dl (M):")
for s in specimens:
    if s['dl']:
        print(f"  {s['name']:16s} {s['status']:13s} peak {s['peak_year']}  latest~{s['latest_dl']/1e6:.0f}M  born {s['born']} lastrel {s['last_release']}")
print()
print("Curated fossils (no chart):",[s['name'] for s in specimens if not s['dl']])
print("bytes:",len(open('fossil_data.json').read()))
