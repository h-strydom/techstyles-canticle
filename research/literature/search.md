# How we searched

A light form of [PRISMA](https://www.prisma-statement.org/), the usual way to report a review. Every query is in [search-log.json](search-log.json), with the place, the date, the number of hits and how many of them we looked at.

## Steps

1. Search by subject: RTS games, generalising, exploiting, planning, programs by language models, fun with difficulty and roles.
2. Read the titles of the first 25 to 100 hits. Read the summary when a title fits.
3. Follow references from key papers. Newer works that cite them: the microRTS environment, its 2023 winner and its first competition, the StarCraft survey, AlphaStar, the survey on generalising, the attack on Go, the measure of exploitability, the first language model that played StarCraft II, and a few more. Older works: the reference list of the microRTS environment, and the related work in the texts that we opened.
4. Search the proceedings of AIIDE and IEEE CoG, with its older name CIG, and the journal IEEE Transactions on Games.
5. Search again with other words for exactly the combination that seemed missing. The topic in the log is `gap`.

## Numbers

| Step | Number |
|---|---|
| Queries | 290: 266 by program, of which 16 were refused, and 24 web searches |
| Hits looked at, with doubles | 2,925, without web searches |
| Different titles | 2,245 |
| Summaries read | about 130 |
| Full texts opened | about 60, searched by words and read in part |
| Kept | 66 |

## Kept or left out

**Kept:** it tests a player on something held back, attacks a player, plans without training for each situation, lets a language model write a player, or studies what people think of an opponent. It is a paper, a thesis, a technical report or a book chapter. We opened at least its summary.

**Left out:**

- Fights of a few units without an economy, unless they test unseen teams.
- Papers that only predict who wins, or only find paths.
- Learning methods that use StarCraft fights only as one more test.
- Difficulty in learning games, therapy and puzzles. There are many reviews, and none is about strategy games.
- Anything that explains how the game's own AI, or another AI for the game, decides ([OPP-2](../../standards/opponents.md#opp-2)). One web search showed a blog post about language models that write scripts for that AI. We did not open it.

What we read is in the field `annote` of [works.bib](works.bib):

| Word | Meaning |
|---|---|
| parts | We opened the whole text, searched it by words and read the passages that matter |
| abstract | We read the authors' own summary |
| summary | A reading tool summarised the page for us |

## Not opened

These may touch our gap. The first four must be read before the thesis claims to be first.

| Work | Why it matters | What stopped us |
|---|---|---|
| Traish, 2017, thesis at Charles Sturt University, [record](https://researchoutput.csu.edu.au/en/publications/adaptive-artificial-intelligence-in-real-time-strategy-games/) | A search result says it adapts an RTS player to unknown scenarios | The site refuses programs |
| Bakkes, Spronck and Van den Herik, 2009, [paper](https://doi.org/10.1109/tciaig.2009.2029084), and the thesis of Bakkes | Quick adapting in an RTS game from stored games | The site refuses programs |
| Fernández-Ares and others, 2012, [paper](https://doi.org/10.1109/cig.2012.6374185) | A player that chooses its settings from the map | Only the title was open |
| Report on Full Spectrum Command, [ADA459203](https://apps.dtic.mil/sti/pdfs/ADA459203.pdf) | A search result says that an opponent gets the details of a mission as input | The site refuses programs |
| Li, 2024, the full thesis (li2024pcg) | The numbers behind its claim | We read only the public summary |
| Vinyals and others, 2019, [paper in Nature](https://doi.org/10.1038/s41586-019-1724-z) | The exact limits of AlphaStar | The site was down. We used the page of its makers |
| Spronck and others, 2006, [paper](https://doi.org/10.1007/s10994-006-6205-6) | Adapting rules during play | The site was down |
| Aha and others, 2005, [paper](https://doi.org/10.1007/11536406_4) | Choosing plans from stored cases | The site was down |
| Gomme and Bartle, 2020, [paper](https://doi.org/10.1145/3402942.3403018) | What players expect | The site refuses programs. The thesis (gomme2023) contains it |

## Weak points

- **OpenAlex** allows a limited number of free queries in a day. We used them up after about 90, so the last searches ran only on arXiv, Crossref and the web.
- **Semantic Scholar** refused every query without a key. **dblp** refused programs. We did not try to get around either.
- Crossref searches titles and little else. A paper with an unusual title is easy to miss.
- Theses are badly covered. Most came from web searches.
- We searched in English only.
- arXiv has most of the new work on language models, so that part is the most complete. Older work on games is the least complete.
- Links: every link in the list was fetched. Five publisher pages answered, but not with the paper: yang2018map, ontanon2013, tavares2019, kim2018 and kim2016. For the first we used the page of its university. For the others we read the summary in OpenAlex.
