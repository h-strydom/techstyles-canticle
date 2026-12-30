# 0044: The letters of our screens ship with them

Status: accepted
Date: 2026-12-31

## Context

The screens asked for Palatino by name. Windows has it under one name, other computers under another or not at all, and each then draws other widths and heights. The owner approved a screen as it looks, and it has to look so everywhere.

The choices were: keep asking for fonts of the system; ship a free Palatino.

## Decision

We ship TeX Gyre Pagella, four OpenType files in [`borrowed/tex-gyre-pagella/`](../../borrowed/tex-gyre-pagella/ORIGIN.md), and it stands first in `--font`. Its GUST Font License allows use and copies, also in a public repository. The font is data that the screens load, not code, so it does not have to fit the GPL.

The folder is in no package, so the screens load the files by their path, and [LAY-7](../layout.md#lay-7) allows this for the `.otf` files of this one folder, as it does for the pictures of the game.

The files stay as they came, and are not converted to a smaller form. We keep the OpenType files of the work, its licence and its list of files, and leave out the forms that only TeX reads.

## Consequences

The screens look the same on every computer. The packed program grows by the four files. A changed letter would be a derived work, which the licence asks to give another name, so we change none.
