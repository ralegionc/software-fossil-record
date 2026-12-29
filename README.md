# The Archaeology of Forgotten Software

Do you know Backbone, Grunt or Bower? A few years ago, half the web was built with them. Today hardly anyone starts a new project with them.

Software has a history, just like living things. New kinds appear, spread, are pushed out and die. **I drew that history as layers of rock, using real download numbers for 59 pieces of software.**

## Take a look

Download the project and open [index.html](index.html) in your browser. It's a single file and works without the internet.

- Time runs downwards, like layers in the ground.
- Each coloured vein is one piece of software. The wider it is, the more downloads it had that year.
- A dagger † marks the year it died.
- Hover over a vein to see its relatives, and click it to read its story.

## Where the numbers come from

If a programmer needs a ready-made building block, they usually get it from a central collection: **npm** for JavaScript, **PyPI** for Python. Both publish how often something is downloaded and when each new version came out. My program collects that for every year and puts it all into one file.

**When is software dead?** You could argue about that forever. So I use a rule: it died with its last version. That's in the records, and nobody has to have an opinion.

## Living fossils

The most interesting ones aren't dead at all. **jQuery** came out in 2006. For years people have been saying it's out of date. But it's being downloaded *more* than ever before. Its best year is the latest one in my data.

How can that be? Because downloads aren't the same as fans. A huge number of old websites and tools still depend on it, and automatic systems download it again and again. That's exactly what makes it a living fossil: like a shark, old and still everywhere.

## Try it yourself

To collect the numbers again:

```bash
git clone https://github.com/ralegionc/software-fossil-record
cd software-fossil-record
pip install -r requirements.txt
python pipeline/mine_registry.py
python pipeline/assemble.py
python pipeline/enrich.py
python pipeline/enrich2.py
```

You don't need an account.

## What it can't tell you

- **Downloads aren't people.** Much of it comes from machines that build software automatically.
- **I chose the 59 myself.** So it's a collection of well-known names. What's *truly* forgotten is missing, of course.
- **Finished isn't dead.** A small tool that works perfectly doesn't need a new version, and my rule can't see the difference.
- **2026 is a projection,** based on the numbers from January to mid-July.

## Finding your way around the code

| File | What it does |
|---|---|
| `pipeline/mine_registry.py` | Gets the numbers from npm and PyPI |
| `pipeline/assemble.py` | Puts them together |
| `pipeline/enrich.py` | Adds relatives and eras |
| `pipeline/enrich2.py` | Adds what killed each one |
| `index.html` | The picture |

Start with `mine_registry.py`. Asking a website for data like this is a very useful thing to learn.

## Want the details?

The [technical write-up](docs/TECHNICAL.md) lists every field that's stored for each piece of software.
