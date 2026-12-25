# Findings

Form: [finding](templates/finding.md). How to search, and the current build: [research/findings/](../research/findings/README.md).

### FND-1

One file holds one claim: `research/findings/F-NNNN-slug.md`. It gives the evidence, confidence, game, build, status and limits. Numbers are never reused. When two branches took the same one, the newer finding moves to the next free number, with nothing else changed.

- Source: [Zettelkasten](https://zettelkasten.de/introduction/) for one idea in one note
- Mark: our own judgement
- Check: in place (`findings`) for the form and a number that stands twice. It does not see the number of a removed `proposed` finding that is used again. A reviewer judges the claim and the evidence.

### FND-2

A claim is never rewritten. A finding may be corrected while it is `proposed`. After the review it is `current`, and only its status, its rechecks, its confidence and the targets of links inside the repository change. A new finding replaces a wrong or old one, and the old one stays with its new status:

- **superseded by F-NNNN**: it was right, and something newer or more exact replaces it. A game update that changed the behaviour belongs here.
- **refuted by F-NNNN**: it was wrong.

- Source: [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), who does this for decisions
- Mark: common practice
- Check: in place (`findings`), over all commits. A reviewer looks at a finding that stays `proposed`.

### FND-3

A finding names the game and the build it was tested on. One about something else says `Game: none`, and names the versions under Evidence. The current build stands in one place, and `uv run check --recheck` lists the findings that were not tested on it.

A recheck that holds adds a line to the list, such as `- 101.102: [results](...)`. One that fails gives a new finding. The confidence changes only together with a new line.

- Source: none
- Mark: our own judgement
- Check: in place (`findings`) for the build, the current build and the list. A game update never makes the check fail.

### FND-4

Confidence is one of four words:

| Word | When |
|---|---|
| high | A planned experiment passed, and passed again on another map |
| moderate | One planned experiment passed |
| low | Unplanned data, too few games, or one kind of map |
| very-low | One observation, a playtest note, or a model's explanation |

When two rows fit, the lower one wins, with one exception. A planned experiment that passed on one kind of map may be `moderate`, if the claim is about how units or the game program behave, its limits name that map, and no other reason for `low` applies. A claim about whole matches, such as strength or economy, stays `low` until it was tested on more kinds of maps.

- Source: [GRADE](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-14) for the words. The conditions are ours.
- Mark: our own judgement
- Check: in place (`findings`) for the word. A reviewer checks that it fits.

### FND-5

What did not work is a finding too. The results of an experiment link to their finding, and are `accepted` before or together with it. Only an abandoned experiment may say `none`.

- Source: none
- Mark: our own judgement
- Check: in place (`experiments`) for the link and the status

### FND-6

A finding counts only for the game that it names. What Age of Empires II can and cannot do is measured in AoE2 DE itself. Return of Rome is tested only for what a Return of Rome project needs, and "not possible" there says nothing about AoE2 DE.

- Source: none. The two differ, and the makers hardly work on Return of Rome any more. Most of [our old findings](../research/old-findings.md) came from it.
- Mark: our own judgement
- Check: reviewer
