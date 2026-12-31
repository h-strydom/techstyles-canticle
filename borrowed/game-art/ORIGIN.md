# Art of AoE2 DE

Source: Age of Empires II: Definitive Edition, Steam, an installed copy of the owner
Version: build 26272505
Date: 2026-12-31

The command `uv run interface-art INSTALLATION borrowed/game-art` of [tools/interface](../../tools/interface/README.md) made everything here but this file and the notice. Why it is here: [decision 0007](../../standards/decisions/0007-game-art-is-in-the-repository.md). Each picture is shrunk and saved as WebP.

Since 2026-12-29 the command uses Pillow 13.0.0, which makes `modes/regicide` and `tech/u46` a little differently from the same build. The two files here are still the older ones ([BOR-3](../../standards/borrowed.md#bor-3)).

| Folder | What |
|---|---|
| `civs/` | Shields of civilisations |
| `maps/` | Pictures of maps |
| `modes/`, `icons/` | The sign of a goal, and the crown |
| `signs/` | What a roll has in the corners of its map |
| `rolls/` | The icons of the map card; `tunnels` is drawn by the command from the game's tree |
| `items/`, `tech/` | Icons of technologies and units, for items and pieces |
| `store/` | Icons of the upgrades in the Glory Store of Crucible |
| `boons/` | The unit, building or technology that a boon or a theme of a Crucible run is about |
| `feats/` | Pictures of the feats of Crucible |
| `menu/` | The picture behind the side menu |

On 2026-12-31 the signs `hills`, `passes` and `treasure` came from the same build, for three features of the Crucible's maps.

On 2026-12-31 the shields of the other civilisations came from the same build, for the New game screen of Crucible.

On 2026-12-31 the icons of the owner's new list for the Glory Store came from the same build, and three icons that no upgrade has any more were removed.
On 2026-12-31 the icons of the items of Crucible came from the same build into `items/`, added beside what was there.

On 2026-12-31 the pictures of `boons/` were added from the installation on the game server.
On 2026-12-31 the pictures of the feats of Crucible came from the same build.
On 2026-12-31 the icons of the map card came from the same build into `rolls/`.
On 2026-12-31 the icons of the Castle units and of the unique technologies, which the command listed, came from the same build into `tech/`, for Your Civs.
On 2026-12-31 the icons of the game's maps came from the same build into `maps/`, one for each thing that stands in the middle of a map with levels (`FEATURE_MAPS` in the command names the game's file for each). Passes has the game's mountain pass, in `maps/divide-passes.webp`.

It holds only what the catalogue and the screens of Crucible show. A screen that needs more adds it to the command, and a new run brings it. Files that were here before stay as they are.
