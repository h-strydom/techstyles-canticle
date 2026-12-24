# Decision records

Form: [decision record](templates/decision-record.md). Records: [decisions/](decisions/).

### DEC-1

A decision about structure, dependencies or interfaces gets a record. A new package or a new outside dependency always needs one.

- Source: [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions). The second sentence is ours.
- Mark: common practice
- Check: reviewer

### DEC-2

A record is `standards/decisions/NNNN-title.md`, at most two pages, with context, decision, status and consequences.

- Source: [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- Mark: common practice
- Check: in place (`decisions`). Two pages are counted as 1000 words.

### DEC-3

An accepted record is never rewritten. A new record supersedes it, and only the old status line changes.

- Source: [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- Mark: common practice
- Check: in place (`decisions`)
