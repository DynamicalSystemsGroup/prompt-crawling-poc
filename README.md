# prompt-crawling-poc

*A graph as the state, a language model as the local update rule: starting from one video game, the graph grows itself*
**[@mzargham](https://github.com/mzargham). 4 May 2024. Restored and re-enacted December 2026.**

> This is a museum exhibit. It is complete, sealed and not maintained. Please look, run it, and leave it as you found it.

## About the work

This prototype was built in one afternoon, on Saturday 4 May 2024. It starts from a small graph with one video game in
it, Elden Ring, linked to its attributes and platforms. Then it applies a few local rules. Each one works the same way:

1. **Look.** Read a game from the graph. For attributes and platforms, also read what is already linked to it.
2. **Ask.** Put that in a prompt, and ask a language model what belongs there.
3. **Write back.** Add the answer to the graph as new nodes and links.

There are three rules: one for attributes, one for platforms, and one for the games that influenced this one. The third
is what makes it a crawl. It adds new games, and the same three rules can then be applied to them.

The model never sees the whole graph, only one game at a time.

## The period: May 2024

- **The model** was `gpt-4-1106-preview`, a preview of GPT-4 Turbo
  [announced in November 2023](https://openai.com/index/new-models-and-developer-products-announced-at-devday/).
- **Replies were prose.** The code asked for a comma-separated list, then cut whatever came back at the commas.
- **Strict formats came later.** OpenAI introduced
  [Structured Outputs](https://openai.com/index/introducing-structured-outputs-in-the-api/), which force a reply into a
  given shape, on 6 August 2024. That was three months after this prototype.

## What happened that afternoon

| Time (US Eastern) | Commit |
| --- | --- |
| 12:28 | [Initial commit](https://github.com/DynamicalSystemsGroup/prompt-crawling-poc/commit/9b81d05) |
| 14:41 | ["hacky first working code"](https://github.com/DynamicalSystemsGroup/prompt-crawling-poc/commit/d8316a5) |
| 16:51 | ["demo!"](https://github.com/DynamicalSystemsGroup/prompt-crawling-poc/commit/ecdaa1f) |
| 16:53 | [The README](https://github.com/DynamicalSystemsGroup/prompt-crawling-poc/commit/0432aa4) |

![The graph in the neo4j browser in May 2024, with Elden Ring in the middle](screenshot.png)

*The graph in May 2024. Elden Ring is in the middle, platforms are blue and attributes are orange. Among the attributes
are pieces of the model's own small talk: "the attributes list" and "As of my up…".*

The attributes and platforms rules ran. The influences rule did not finish. Asked which games influenced Elden Ring, the
model wrote an essay, and the code cut it at the commas. These were stored as games:

- "Elden Ring is a game developed by FromSoftware and published by Bandai Namco Entertainment"
- "also directed by Hidetaka Miyazaki and developed by FromSoftware. Elden Ring carries forward the challenging combat"

Then it reached "2. Bloodborne: Another of Miyazaki's creations". The apostrophe broke the database query, and the
notebook stopped there. The crawl from game to game was written, but never run.

### The 2024 notes

From the original README, unedited:

> its still pretty messy since the LLM responses are non-determinstic and poorly formatted but the core concept is proven out. you can use the neo4j database as the "state" and then write "local" dynamics which update the game type nodes locally including populating their neighborhood with platforms, attributes and other games. the newly added games can iteratively be updated using the same local methods and everything becomes interlinked.
>
> Its very finicky so its probably not worth worrying about making the prompts better until the we sort out tools for coercing results into the right shape -- eg, extracting and formatting lists from responses. Another key step would be to make much more modular code where the querying, prompting, processing prompts into desired structures then writing back to the db are clearly seperated.

## Where it was found

In this repository, as it was left. The four commits of 4 May 2024 are untouched, and everything after them is from
December 2026. See [the code as it was](https://github.com/DynamicalSystemsGroup/prompt-crawling-poc/tree/0432aa4) and
[the notebook with its 2024 output](https://github.com/DynamicalSystemsGroup/prompt-crawling-poc/blob/0432aa4/initial.ipynb).

## Restored and re-enacted

Done in December 2026. The code was restored. Then its use was re-enacted.

### The machine part: restored

Repaired by @mzargham using Claude Code.

| Artifact | What was done |
| --- | --- |
| Concept, seed data, graph structure | original |
| Prompts | original, except the last words, which now ask for a list, or for full video game titles only |
| Attributes and platforms rules | original, but replies are no longer cut at commas |
| Influences rule | repaired: apostrophes no longer break it, and new games get the id the crawl needs |
| "Is this a game?" check on each influence | removed: replies are now lists of titles |
| The crawl | written in 2024 but could not run: it crashed on the first game and could not find the next. Rebuilt to do what it was written to do |
| Duplicate names | added: a different spelling of a name already in the graph is not stored again, and a short table merges platforms with several names, such as PC and Microsoft Windows |
| Limits on the crawl | added: each game is updated once, and at most 3 influences are followed from each |
| One ring further | new, not part of the 2024 work: asks about the games that were named but not followed |
| Model | `gpt-5.6-sol`, which OpenAI [names as the replacement](https://developers.openai.com/api/docs/deprecations) for the retired original |
| Format of replies | Structured Outputs, the later feature described above |
| Database password | was written in the code, now read from the environment |
| Software versions | current ones, pinned; neo4j 5.12.0 is the version in the 2024 screenshot |
| Emulated API and tests | new, not part of the 2024 work |

### The human part: re-enacted

On 28 December 2026 the whole notebook was run from the seed with the live model: the three rules in their 2024 order,
then the crawl. Then one new step was added, which went one ring further and asked about every game that had been named
but not followed. The full output is saved in [`initial.ipynb`](initial.ipynb).

![Neo4j Browser showing 138 games joined by 276 influence links](screenshot-2026.png)

*The games and their influences after the run, in Neo4j Browser. Compare the [2024 screenshot](screenshot.png).*

| | Seed | After the crawl | One ring further |
| --- | --- | --- | --- |
| Games asked about | 0 | 14 | 46 |
| Games in the graph | 1 | 46 | 138 |
| Attributes | 7 | 98 | 235 |
| Platforms | 7 | 23 | 54 |
| Influence links | 0 | 93 | 276 |

The crawl and the rules before it made 45 model calls and the extra ring made 96. Together they cost about $1.25.

From *Elden Ring* the crawl went back through the *Souls* games and *King's Field* to *Ultima Underworld*, *Wizardry* and
*Dungeon Master*. This is the path it took. Each arrow points to an influence that the crawl then visited.

```mermaid
graph LR
  ER["Elden Ring"] --> DS3["Dark Souls III"] & DS["Dark Souls"] & DeS["Demon's Souls"]
  DS3 --> DS2["Dark Souls II"] & BB["Bloodborne"]
  DS --> KF["King's Field"] & KF2["King's Field II"]
  DeS --> KFA["King's Field: The Ancient City"] & ST["Shadow Tower"]
  KF --> UU["Ultima Underworld: The Stygian Abyss"] & W["Wizardry: Proving Grounds of the Mad Overlord"] & DM["Dungeon Master"]
  KFA --> KF3["King's Field III"]
```

What to look for:

- **Shared ancestors.** The model is asked about one game at a time, yet its answers meet. Of the 46 games
  asked about, 12 named the first *Wizardry* and 11 named *King's Field*.
- **One game, two names.** *King's Field IV* and *King's Field: The Ancient City* are the same game. The restoration
  merges spellings, not different titles ([why it stops there](#where-the-automation-stops)). The same goes for attributes such as "Action RPG" and "Action role-playing".
- **One name, two games.** *Moria* was named as an influence on *Wizardry* (1981), which fits the 1970s game of that name.
  Asked what influenced *Moria*, the model answered *Rogue* (1980), which fits a later game also called *Moria*.
- **Unchecked claims.** These are the model's answers. Nobody has checked them against sources, and another run would
  give a different graph.

This was the second live run from the seed that day. The first showed that differently spelled names piled up as duplicates, which led
to the "Duplicate names" repair above.

## Meta parameters and sensitivity

The graph is not simply "what the model knows". It also depends on choices made outside the rules. These are the ones
used here, and what is known about how much each one matters.

| Meta parameter | Value here | How sensitive is the result? |
| --- | --- | --- |
| Hops | 3 | **Measured.** Moderate: each extra hop adds games steadily |
| Influences followed per game | 3 | **Measured.** High, with a jump between 5 and 7 |
| Extra ring | one, up to 40 games | **Measured.** High: it tripled the number of games |
| Rules for duplicate names | exact spelling, plus a short table | **Measured** on the first run's answers. Attributes fell from 113 to 96 and platforms from 29 to 23. The crawl's path did not change |
| Chance | one answer per question | **Observed.** *Elden Ring* was asked about twice in this run. The top three stayed the same, but only 7 of the 12 games named were in both answers |
| Prompt wording | 2024 wording, plus "most influential first" | Not tested. It asks about shared developers, which probably favors a studio's own games |
| Model and reasoning effort | `gpt-5.6-sol`, low | Not tested |
| Seed | *Elden Ring* | Not tested. Probably decisive: every path starts there |

The two crawl limits were measured by replaying the crawl over the saved answers, which costs nothing. Each cell shows
games asked about / games named.

| Influences followed | 1 hop | 2 hops | 3 hops | 4 hops |
| --- | --- | --- | --- | --- |
| 1 | 2 / 13 | 3 / 21 | 4 / 25 | 5 / 27 |
| 2 | 3 / 21 | 6 / 29 | 10 / 40 | 16 / 49 |
| **3** | 4 / 25 | 10 / 32 | **14 / 46** | 21 / 56 |
| 5 | 6 / 30 | 14 / 35+ | 20 / 51+ | 34 / 75+ |
| 7 | 8 / 35 | 28 / 71+ | 63 / 88+ | 80 / 113+ |

A plus sign means the replay reached games that were never asked about, so the real numbers would be higher. This is one
set of answers from one seed. Another run would shift the numbers.

***Zelda* shows what a limit can hide.** The model named *Breath of the Wild* sixth for *Elden Ring* and *Ocarina of Time*
seventh for *Dark Souls*. Following three influences, or even five, the crawl never asks about either. Following seven, it
does, and the rest of the *Zelda* series comes in behind them. The most named game moves too: with three followed, it is
*King's Field* after three hops, and *Wizardry* has drawn level after four. The history the graph
tells depends on where the crawl stops.

## An older problem

A graph that grows itself needs to know when two names mean one thing. @mzargham had worked on that before, in natural
language work that predates GPT models: a method for telling a new movie title from a misspelling of a known one, using
edit distance and frequency. It was posed as an optimization: each new name goes to the known name with the greatest
influence on it. Influence works like gravity, with frequency as the mass.

- J. Castañón,
  ["A Physics-based Approach for a Data Science Collaboration"](https://medium.com/ibm-watson/a-physics-based-approach-for-a-data-science-collaboration-56f6f4fef281),
  IBM Watson blog, 8 May 2017. On joint work with M. Zargham, then Director of Data Science at Cadent.

The article warns about two weak spots, very short names and sequels, and says the method is only as good as its measure
of distance. The names in this graph hit both. By edit distance, "King's Field II" and "King's Field III" are 97% alike
and are different games, while "PC" and "Personal Computer" are 21% alike and are the same thing. So the restoration
does not use that method. It only merges spellings that match exactly once capitals, spaces and punctuation are ignored,
plus the short table of platforms.

### Where the automation stops

The duplicates that remain are left in on purpose. Asking a model for names is easy to automate. Deciding that two names
mean one thing is a different job. Merge too little and one game's influence is split between two entries. Merge too much
and two games become one, which is harder to notice and to undo. No spelling rule settles it: someone, or something, has
to know that *King's Field IV* was sold abroad as *The Ancient City*.

This is the identity resolution problem, also called record linkage or entity resolution. It has an abundant literature,
from [Fellegi and Sunter's 1969 theory](https://doi.org/10.1080/01621459.1969.10501049) to textbooks such as
[Christen's *Data Matching*](https://doi.org/10.1007/978-3-642-31164-2) (2012). We know how to solve it with those
methods, and we do so in production systems. This is a concept demonstration, so the work on duplicates stops here.

## Three form factors

@mzargham's work keeps returning to three form factors: optimization, dynamics and networks. All three are in the
[2014 PhD thesis](https://repository.upenn.edu/items/5eb4284f-77f5-4728-907a-8def213b785d), on numerical problems:

- **Networks.** The problem is moving goods or data packets through a network whose nodes know only their
  neighborhood. In the thesis's main method, Accelerated Dual Descent, a number N sets how many hops away each node's
  information comes from. Looking further makes each step more accurate but costs more communication.
- **Optimization.** Routing is posed as finding the cheapest flow, and the methods are judged by how fast they get there.
- **Dynamics.** Packets waiting at each node are the state. The later chapters prove that the queues stay under control
  while packets arrive at random, and borrow from control theory to shorten them.

Two ideas from the thesis are easy to recognize in the later language work:

- **A physical force picks the match.** Backpressure, the 1992 routing algorithm the thesis builds on, treats queues like
  fluid under pressure: each link serves the flow with the largest pressure difference. The movie title work sends each
  name to the known name with the strongest gravity-like pull.
- **Local steps, counted in hops.** Prompt crawling also updates one node at a time and counts hops. The hops mean
  something different, though: here they set how far the crawl spreads, not how far each update looks. And nothing here
  is proven to converge.

After the PhD, @mzargham became a director of data science. Real-world problems there led deeper into work that is not
numerical, including language. Each of these three pieces leads with one form factor.

| Form factor | Work | What it does |
| --- | --- | --- |
| Optimization | [Movie titles](https://medium.com/ibm-watson/a-physics-based-approach-for-a-data-science-collaboration-56f6f4fef281), with Jorge Castañón (2016 to 2017) | sends each noisy name to the known name that pulls on it most |
| Dynamics | [slim-frosty](https://github.com/mzargham/slim-frosty) (2019, restored 2026) | two small language models take turns adding to a text, which is the state |
| Networks | Prompt crawling (2024, restored 2026) | a language model grows a graph, one game at a time |

## Related work

- M. Zargham, ["Fast, Distributed Optimization Strategies for Resource Allocation in Networks"](https://repository.upenn.edu/items/5eb4284f-77f5-4728-907a-8def213b785d),
  PhD thesis, University of Pennsylvania, 2014.
- [Omnipedia demo](https://github.com/mzargham/wiki-demo) (July 2024), with [@metasj](https://github.com/metasj):
  language models draft wiki articles, then check them against style guides before people review them.

## Quickstart

You need [Docker](https://docs.docker.com/get-docker/) and [uv](https://docs.astral.sh/uv/). You do not need an OpenAI
account: the exhibit comes with an emulated one.

```bash
git clone https://github.com/DynamicalSystemsGroup/prompt-crawling-poc.git
```

```bash
cd prompt-crawling-poc
```

```bash
cp .env.example .env
```

Open `.env` and choose a `NEO4J_PASSWORD` of at least 8 characters. Git ignores this file. Then start the database,
which only your own machine can reach, and plant the seed. **The second command wipes whatever is in that database.**

```bash
docker compose up -d --wait
```

```bash
uv run --env-file .env exhibit/initializedb.py
```

### Visit without an OpenAI key

The emulated API answers with a few canned lists, made up for testing. They are not model output. Leave it running:

```bash
uv run exhibit/emulated_openai.py
```

In a second terminal, open the notebook and choose **Run > Run All Cells**:

```bash
OPENAI_API_KEY=emulated OPENAI_BASE_URL=http://127.0.0.1:8765/v1 uv run --env-file .env jupyter notebook initial.ipynb
```

### Visit with the live model

This costs money: a full run makes up to 243 calls to `gpt-5.6-sol`. Put your key in `.env` as `OPENAI_API_KEY`, plant
the seed again, and open the notebook:

```bash
uv run --env-file .env jupyter notebook initial.ipynb
```

### See the graph

Open <http://localhost:7474/browser/>, sign in as `neo4j` with your password, and run `MATCH (n) RETURN n`.

### Leave

This deletes the database. It is also how to change the password, which is fixed when the database is first created.

```bash
docker compose down -v
```

## Optional: run the tests

They use the emulated API and a second, throwaway database, so they never touch your graph.

```bash
docker compose --profile test up -d --wait neo4j-test
```

```bash
uv run --env-file .env pytest exhibit
```
