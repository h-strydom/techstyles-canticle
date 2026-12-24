# How we searched

A light form of [PRISMA](https://www.prisma-statement.org/), the usual way to report a review. Every query is in [search-log.json](search-log.json), with the place, the date, the number of hits and how many of them we looked at.

## Steps

1. Search by subject: RTS games, generalising, exploiting, planning, programs by language models, fun with difficulty and roles.
2. Read the titles of the first 25 to 100 hits. Read the summary when a title fits.
3. Follow references from key papers. Newer works that cite them: the microRTS environment, its 2023 winner and its first competition, the StarCraft survey, AlphaStar, the survey on generalising, the attack on Go, the measure of exploitability, the first language model that played StarCraft II, and a few more. Older works: the reference list of the microRTS environment, and the related work in the texts that we opened.
4. Search the proceedings of AIIDE and IEEE CoG, with its older name CIG, and the journal IEEE Transactions on Games.
5. Search again with other words for exactly the combination that seemed missing. The topic in the log is `gap`.
6. A second reader, also a language model, checked the references and the gap. It named seven more works, and we opened all of them.

## Numbers

| Step | Number |
|---|---|
| Queries | 294: 266 by program, of which 16 were refused, and 28 web searches |
| Hits looked at, with doubles | 2,925, without web searches |
| Different titles | 2,245 |
| Summaries read | about 130 |
| Full texts opened | about 66, searched by words and read in part |
| Kept | 73 |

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

These may touch our gap. The first one must be read before the thesis claims to be first. **It is the open risk.**

| Work | Why it matters | What stopped us |
|---|---|---|
| Traish, 2017, thesis at Charles Sturt University, [record](https://researchoutput.csu.edu.au/en/publications/adaptive-artificial-intelligence-in-real-time-strategy-games/) | A search result says it adapts an RTS player to unknown scenarios | The site refuses programs |
| Fernández-Ares and others, 2012, the full paper (fernandez2012) | How much the choice by map gains | We read only a summary |
| Weber and others, 2010, the full paper (weber2010) | How it notices a surprise and chooses a new goal | The site refuses programs |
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
- Links: every link was fetched, but the first time only to see that it answered. So one link led to another paper (ontanon2015, now repaired). After that we compared the page with the title and the author by hand, for li2024pcg, ontanon2015 and the works without a DOI or an arXiv number. The second reader confirmed most of the others.
- Six publisher pages answered, but not with the paper: yang2018map, ontanon2013, tavares2019, kim2018, kim2016 and fernandez2012. For the first we used the page of its university. For the others we used the summary in OpenAlex.
- huang2021generalization: the certificate of the workshop's site does not fit its name. We read the copy in the Internet Archive.
