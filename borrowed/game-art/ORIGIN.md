# Art of AoE2 DE

Source: Age of Empires II: Definitive Edition, Steam, an installed copy of the owner
Version: build 26272505
Date: 2026-12-29

The command `uv run interface-art INSTALLATION borrowed/game-art` of [tools/interface](../../tools/interface/README.md) made everything here but this file and the notice. Why it is here: [decision 0007](../../standards/decisions/0007-game-art-is-in-the-repository.md). Each picture is shrunk and saved as WebP.

Since 2026-12-29 the command uses Pillow 13.0.0, which makes `modes/regicide` and `tech/u46` a little differently from the same build. The two files here are still the older ones ([BOR-3](../../standards/borrowed.md#bor-3)).

| Folder | What |
|---|---|
| `civs/` | Shields of civilisations |
| `maps/` | Pictures of maps |
| `modes/`, `icons/` | The sign of a goal, and the crown |
| `items/`, `tech/` | Icons of technologies and units, for items and pieces |
| `menu/` | The picture behind the side menu |

It holds only what the catalogue of the shared parts shows. The command also names what the screens of Crucible show, which its next run brings. A screen that needs more adds it to the command.
