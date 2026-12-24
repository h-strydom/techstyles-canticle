# Findings

Form: [finding](templates/finding.md), with its [schema](templates/finding.schema.json).

### FND-1

One file holds one claim: `research/findings/F-NNNN-slug.md`. It gives the evidence, confidence, game, version and status. Numbers are never reused.

- Source: [Zettelkasten](https://zettelkasten.de/introduction/) for one idea in one note
- Mark: our own judgement
- Check: planned (#4065)

### FND-2

A claim is never rewritten. A new finding replaces it, and the old one stays with its new status:

- **superseded**: it was right, and something newer or more exact replaces it. A game update that changed the behaviour belongs here.
- **refuted**: it was wrong.

- Source: [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), who does this for decisions
- Mark: common practice
- Check: planned (#4065)

### FND-3

A finding names the game and the build it was tested on. A game update marks it for a recheck. Each recheck is added to its list, and the claim does not change.

- Source: none
- Mark: our own judgement
- Check: planned (#4065)

### FND-4

Confidence is one of four words:

| Word | When |
|---|---|
| high | A planned experiment passed, and passed again on other maps or seeds |
| moderate | One planned experiment passed |
| low | Unplanned data, too few games, or one kind of map |
| very-low | One observation, a playtest note, or a model's explanation |

- Source: [GRADE](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-14) for the words. The conditions are ours.
- Mark: our own judgement
- Check: planned (#4065) for the word. A reviewer checks that it fits.

### FND-5

What did not work is a finding too.

- Source: none
- Mark: our own judgement
- Check: planned (#4065): a finished experiment names its finding
