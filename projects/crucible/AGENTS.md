# Instructions for agents: Crucible

- The rules of the game stand in the core. A screen shows what `screen/` says and sends what the player does. Every word about a battle is chosen there.
- After a change of `screen/values.py`, run `uv run python -m crucible.screen.typescript`.
- A battle gets a result only from the report of the game (`report.py`). A fault of ours never counts as a loss. The winner that the game names is who leads until somebody has won, so it never decides alone.
- The old Crucible of the owner is a source of ideas. Never open its AI files ([OPP-2](../../standards/opponents.md#opp-2)).
- `page.py` is the small first window behind `--trial`. It goes when the game can be given any rolled battle. Do not let it grow.
- A change of `report.xs`, of the scenario or of the maps needs a look in the game. Tests cannot run XS.
- After a change of what the packed file reads or imports by name, run `crucible-pack` and see its self-test pass.
