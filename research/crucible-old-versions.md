# What the old Crucible's Improved and Perfect versions need

A sorting, not a plan. Nothing here was built or tried in the game.

**Source:** the data and scripts of the owner's older Crucible, as kept on 2026-12-29. Only its pieces that
[the Crucible](../projects/crucible/README.md) also has are counted: 746 versions of 373
pieces (all but the unique units).

**How:** a program read the operations of each version and compared them with what `crucible.give` writes. A version
belongs to the hardest group that one of its effects needs. The mechanisms of group (c) were assigned by hand from what
each old script does. Group (a) was not sent through `give`, so treat its count as an upper bound.

## Counts

| Group | Versions | Pieces |
|---|---|---|
| (a) plain changes of numbers that `give` writes today | 47 | 46 |
| (b) needs a new kind of plain command | 259 | 205 |
| (c) needs a script that watches the match | 440 | 308 |
| (d) probably not possible | 0 | 0 |

A piece with both versions in different groups counts in each.

## (b) New plain commands

| Missing | Versions | Pieces |
|---|---|---|
| an effect that starts when some technology is done, not at an Age | 52 | 42 |
| several commands that are fixed, but written by hand for one piece | 57 | 56 |
| a team effect (`give` refuses these today) | 48 | 37 |
| make a technology or unit available earlier or elsewhere, or place something once | 47 | 47 |
| set an attribute to a value instead of adding or multiplying | 47 | 41 |
| attack or armour against a class other than melee and pierce | 43 | 41 |
| an attribute of a unit that the data has no name for yet | 18 | 18 |
| a number of the player that the data has no name for yet | 15 | 12 |
| give a unit a task, such as a second resource | 12 | 10 |
| another field of a technology than cost and time | 7 | 7 |
| give units what another kind of unit gets from other pieces | 7 | 7 |
| a technology researched at once, offered or withdrawn | 5 | 5 |
| hand-written commands that first read something once | 2 | 2 |
| upgrade one unit into another | 1 | 1 |

A version that misses two things is in two rows. The same commands are also needed by many versions of group (c).

## (c) Mechanisms of a watching script

| Mechanism | Versions | Pieces |
|---|---|---|
| Who is near whom | 104 | 89 |
| Count and set | 93 | 87 |
| One unit's fight | 71 | 62 |
| Clock and income | 54 | 44 |
| Something new appears | 42 | 37 |
| A unit dies | 34 | 30 |
| A new or repeatable offer | 15 | 15 |
| An enemy building falls | 12 | 11 |
| A research or Age is done | 13 | 9 |
| A conversion | 4 | 2 |

The first five open the most. Each old script has one mechanism here, the main one. A piece whose two versions use
different ones counts in both. Most mechanisms rest on reading single units and their places, so build that reading
once and test it first.

## (d) Probably not possible

No version is shown to be impossible: the older Crucible built every one with a script in the match. That is
not proof that they work today. The doubts, in order:

- The commands to read units, places, targets and hit points are not yet tried by us in this game.
- Some offers borrow a unit number that no player has as a stand-in on a button. A game update can take it away.
- Some readings are guesses: the game does not say who killed whom, how much a Farm still has, or what the Market
  price is. Such a version can only come close to its text.
- A computer player presses no button, so each offer needs a second path for it, and that path can differ.
- Many scripts at once may be too slow or too long for one match. How long a script the game loads is not known.

## Left out pieces

The Crucible leaves 20 pieces out whole. No reason is recorded for any. Nothing found here speaks against one: each
needs a command or a mechanism that is missing.

| Piece | What it needs |
|---|---|
| Jurchens: meat does not rot | set a player number that the data does not name |
| Jurchens: Thunderclap Bombs | set what a unit leaves behind when it dies; the most doubtful plain one |
| Khitans: Pastures | enable and withdraw technologies, player numbers that wait for a technology |
| Khitans: Lamellar Armor | an attribute that the data does not name (damage sent back) |
| Khitans: Ordo Cavalry | run one of the game's own effects |
| Khmer: no buildings needed | research the hidden requirements |
| Khmer: farmers need no drop-off | run one of the game's own effects, and a work rate |
| Lithuanians: relics raise attack | enable the game's own relic technologies, which wait for each other |
| Mapuche: gold for mounted kills | run one of the game's own effects |
| Mongols: Nomads | turn a unit into another, waiting for a technology |
| Muisca: faster faith | a reload time of Monks; whether that is faith must be tried |
| Portuguese: team research faster | team effects, and a player number that the data does not name |
| Romans: team Scorpions shoot closer | team effects, and set an attribute |
| Saracens: Bimaristan | run one of the game's own effects |
| Saxons: cheaper foot soldiers per building | count and set |
| Saxons: Shield Wall | run one of the game's own effects |
| Spanish: gold for each research | set a player number that the data does not name |
| Tatars: higher ground | a player number that the data does not name |
| Tupi: fallen units give back cost | a player number, and one of the game's own effects |
| Varangians: Gothikon | set the attributes of a charged attack |

## Pieces by mechanism

### Who is near whom

Every few seconds read where units and buildings stand, and give or take something for those inside a distance: auras,
crowds, guards, healing and hurting around a building, raids.

armenians/galley_projectile, aztecs/atlatl, bengalis/monk_armour, bengalis/ship_regen, bohemians/hussite_reforms,
bohemians/spear_bonus, bohemians/wagenburg_tactics, britons/cheap_town_centers, bulgarians/bagains,
bulgarians/cheap_town_centers, bulgarians/smith_work, burgundians/early_cavalier, burmese/howdah,
byzantines/cheap_trash, byzantines/fire_ship_rate, byzantines/monk_heal, celts/furor_celtica, celts/siege_rate,
celts/stronghold, chinese/great_wall, cumans/early_rams, cumans/mounted_speed, cumans/palisade_hp, danes/raider_speed,
dravidians/medical_corps, ethiopians/torsion_engines, franks/knight_sight, franks/ordonnance_companies,
georgians/aznauri_cavalry, georgians/cheap_repairs, georgians/church_aura, georgians/high_ground,
georgians/mounted_regen, georgians/svan_towers, goths/anarchy, gurjaras/kshatriyas, hindustanis/caravanserai,
huns/marauders, inca/free_llama, inca/military_food, japanese/yasama, jurchens/raider_rate, khmer/house_shelter,
koreans/eupseong, koreans/shinkichon, koreans/villager_sight, lithuanians/fast_spears, lithuanians/hill_forts,
malay/cheap_elephants, malay/free_infantry_armour, mapuche/forager_food, maya/holcans, mongols/scout_sight,
mongols/tough_scouts, muisca/healing_settlements, poles/folwark, poles/lechitic_legacy, poles/scouts_vs_archers,
portuguese/arquebus, portuguese/feitoria, romans/busy_villagers, romans/comitatenses, romans/strong_armour_upgrades,
saracens/strong_transports, saracens/tough_camels, saxons/more_arrows, saxons/strong_ships, shu/archer_sight,
shu/fast_siege, sicilians/quick_fortifications, sicilians/rich_farm_upgrades, sicilians/transports,
slavs/busy_farmers, slavs/cheap_siege, slavs/fast_monks, spanish/fast_builders, tatars/mounted_archer_sight,
tatars/silk_armor, teutons/crenellations, teutons/far_healing, tupi/caciques, tupi/sheltering_settlements,
varangians/vendel_legacy, vietnamese/centres_seen, vietnamese/chatras, vikings/cheap_docks, vikings/cheap_warships,
wei/cheap_trebuchets, wei/tuntian

### Count and set

Count what a player has or did (buildings, units, technologies, gold, movement speed) and set a number to match. No
positions and no single units.

armenians/church_relic, armenians/cilician_fleet, aztecs/villager_carry, bengalis/mahayana, bengalis/paiks,
bengalis/trade_food, berbers/kasbah, berbers/maghrebi_camels, berbers/villager_speed, britons/cheap_town_centers,
britons/range_work, bulgarians/krepost, burgundians/flemish_revolution, burgundians/relic_food,
burmese/elephant_armour, burmese/infantry_attack, burmese/relics_visible, byzantines/building_hp, celts/lumberjacks,
chinese/town_center_sight, cumans/cheap_ranges, cumans/feudal_town_center, cumans/mounted_speed, danes/cheap_upgrades,
dravidians/cheap_barracks_techs, dravidians/cheap_siege, franks/free_mill_techs, franks/mounted_hp,
georgians/mounted_regen, georgians/start_mule_cart, goths/barracks_work, goths/cheap_infantry,
gurjaras/camel_elephant_train, gurjaras/kshatriyas, gurjaras/mounted_bonus_damage, hindustanis/camel_rate,
hindustanis/cheap_villagers, hindustanis/shatagni, inca/military_food, inca/villager_smithing,
italians/cheap_gunpowder, japanese/fishing_ships, khmer/fast_elephants, koreans/cheap_warships,
koreans/cheap_wood_soldiers, koreans/shinkichon, koreans/stone_miners, lithuanians/monastery_work,
lithuanians/tower_shields, lithuanians/town_center_food, magyars/cheap_scouts, magyars/corvinian_army,
malay/dock_sight, malians/barracks_armour, malians/cheap_buildings, malians/more_gold, malians/tigui,
malians/university_work, muisca/armoured_shooters, muisca/cheap_age_gold, persians/citadels, persians/kamandaran,
poles/szlachta_privileges, poles/villagers_regenerate, portuguese/cheaper_gold, saxons/strong_ships,
shu/wood_brings_food, sicilians/starting_stone, slavs/barracks_room, slavs/busy_farmers, spanish/goldless_blacksmith,
tatars/town_center_sheep, teutons/armoured_soldiers, teutons/cheap_farms, teutons/free_murder_holes,
teutons/hard_to_convert, tupi/fortress_room, turks/quick_gunpowder_training, turks/sipahi, varangians/quick_guards,
vietnamese/cheap_economy_upgrades, vietnamese/free_conscription, vietnamese/paper_money, vikings/bogsveigar,
vikings/tough_infantry, wei/ming_guang_armor, wu/quick_houses

### One unit's fight

Follow single units: hit points, target, shots. Damage against some targets, wounds that change strength, hits that
slow or weaken, first blows and shields.

armenians/fereters, bengalis/cavalry_vs_skirmishers, bengalis/elephant_resist, berbers/cheap_stable,
berbers/genitour_at_range, britons/archer_range, britons/yeomen, burgundians/gunpowder_attack,
burmese/manipur_cavalry, burmese/relics_visible, byzantines/fire_ship_rate, byzantines/free_town_watch,
byzantines/greek_fire, danes/building_loot, danes/hamask, danes/raider_speed, dravidians/cheap_siege,
franks/mounted_hp, gurjaras/start_bushes, hindustanis/gunpowder_armour, hindustanis/raider_vs_buildings,
hindustanis/shatagni, inca/andean_sling, japanese/fishing_ships, japanese/galley_sight, japanese/infantry_rate,
japanese/kataparuto, jurchens/fortified_bastions, khitans/infantry_vs_archers, koreans/stone_miners,
lithuanians/tower_shields, magyars/recurve_bow, mapuche/castles_seen, mapuche/malon, mapuche/skirmisher_sight,
maya/hulche_javelineers, muisca/herbalism, muisca/huaracas, romans/comitatenses, saracens/counterweights,
saracens/quick_galleys, sicilians/hardy_soldiers, sicilians/hauberk, sicilians/transports, slavs/free_barracks_extras,
spanish/quick_gunpowder, tatars/free_thumb_ring, tatars/silk_armor, teutons/crenellations, teutons/ironclad,
teutons/roomy_defences, tupi/curare, turks/artillery, turks/tough_gunpowder, varangians/quick_guards,
vietnamese/chatras, vietnamese/tough_archers, vikings/tough_infantry, wei/cavalry_vs_siege, wei/tough_riders,
wu/infantry_regenerates, wu/late_blades

### Clock and income

Give something every so often, or a share of what happens in the economy: income per building, gifts, animals,
treasures, trade and market returns.

aztecs/relic_gold, aztecs/starting_gold, bengalis/age_up_villagers, bengalis/ship_regen, bohemians/market_work,
britons/shepherds, bulgarians/cheap_town_centers, burgundians/burgundian_vineyards, burgundians/relic_food,
burmese/free_lumber, burmese/relics_visible, chinese/rocketry, chinese/town_center_sight, dravidians/fish_carry,
goths/hunters, goths/perfusion, gurjaras/camel_elephant_train, gurjaras/mill_livestock, hindustanis/caravanserai,
hindustanis/grand_trunk_road, huns/atheism, huns/scouting_horse, inca/free_llama, inca/house_population,
italians/cheap_dock_university, italians/silk_road, khmer/house_shelter, malay/fish_traps, maya/long_lasting,
mongols/hunters, muisca/free_trade_techs, persians/caravanserai, persians/starting_stock, poles/stone_brings_gold,
portuguese/circumnavigation, portuguese/feitoria, saracens/cheap_market, saxons/building_gifts, saxons/quick_repairs,
spanish/rich_trade, tatars/long_livestock, tatars/town_center_sheep, varangians/catch_brings_gold, wei/tuntian

### Something new appears

Notice a newly trained unit or a finished building, and give with it: a second unit, a Villager, a refund, a free one
after so many.

armenians/cheap_mule_carts, aztecs/military_train, bengalis/age_up_villagers, bohemians/free_mining,
bulgarians/free_militia, byzantines/cheap_imperial, byzantines/cheap_trash, celts/workshop_work,
chinese/extra_villagers, dravidians/age_up_wood, ethiopians/age_up_resources, ethiopians/outposts,
georgians/aznauri_cavalry, goths/barracks_work, goths/instant_loom, gurjaras/start_bushes, inca/cheap_stone,
italians/condottiero_barracks, japanese/cheap_drop_sites, lithuanians/town_center_food, malay/forced_levy,
malians/cheap_buildings, mapuche/settlement_training, maya/extra_villager, maya/long_lasting, persians/strong_centres,
poles/folwark, poles/szlachta_privileges, saxons/quick_repairs, sicilians/starting_stone, slavs/barracks_room,
teutons/cheap_farms, tupi/starting_stock, turks/gold_miners, varangians/catch_brings_gold, wei/villagers_for_upgrades,
wu/building_food

### A unit dies

Notice deaths and who caused them: pay, growth, return of the fallen, promotion.

armenians/church_relic, aztecs/garland_wars, aztecs/monk_hp, aztecs/villager_carry, bengalis/monk_armour,
berbers/ship_speed, celts/infantry_speed, celts/safe_livestock, celts/stronghold, cumans/steppe_husbandry,
danes/food_dropoff, dravidians/medical_corps, ethiopians/archer_rate, ethiopians/royal_heirs, franks/cheap_castles,
franks/chivalry, mapuche/tough_foot, persians/citadels, portuguese/tough_ships, romans/armoured_galleys,
romans/ballistas, saxons/more_arrows, shu/coiled_serpent_array, slavs/druzhina, turks/artillery,
vikings/cheap_warships, vikings/chieftains, wei/cavalry_vs_siege, wei/tough_riders, wu/infantry_regenerates

### A new or repeatable offer

Put a research or a unit on a free button, again and again or under another name, and act when it is bought. A
computer player needs the script to choose for it.

armenians/early_infantry, burgundians/flemish_revolution, dravidians/wootz_steel, georgians/church_aura,
italians/silk_road, malay/quick_ages, malians/university_work, mapuche/butalmapu, persians/caravanserai,
poles/cheap_scout_upgrades, saracens/cheap_market, sicilians/first_crusade, turks/cheap_gunpowder_research,
vietnamese/cheap_economy_upgrades, vikings/free_wheelbarrow

### An enemy building falls

Notice a destroyed enemy building, and take it over, or give something.

danes/building_loot, danes/siege_sight, georgians/cheap_repairs, goths/infantry_vs_buildings,
magyars/quick_mounted_archers, mongols/drill, saracens/counterweights, sicilians/first_crusade,
tatars/timurid_siegecraft, vietnamese/centres_seen, wu/red_cliffs_tactics

### A research or Age is done

React to a finished technology: free next upgrade, faster queue, refunds, random gifts.

bohemians/cheap_blacksmith, burmese/cheap_monastery, chinese/cheap_techs, ethiopians/age_up_resources,
italians/cheap_age_up, malay/quick_ages, muisca/long_gold, spanish/goldless_blacksmith, tupi/cheap_shooting_upgrades

### A conversion

Notice a converted unit and change or pay for it.

saxons/clerical_recruitment, spanish/inquisition

### (b) only

No version of these watches the match, and at least one needs a new plain command.

armenians/infantry_sight, armenians/mule_cart_techs, bohemians/early_gunpowder, bohemians/villager_faith,
britons/warwolf, bulgarians/smith_food, bulgarians/stirrups, burgundians/cheap_stable_techs,
burgundians/early_economy, byzantines/logistica, chinese/farm_food, chinese/fire_speed, cumans/cuman_mercenaries,
danes/northmens_fury, dravidians/dock_housing, dravidians/skirmisher_rate, ethiopians/free_pikeman, franks/foragers,
goths/extra_population, gurjaras/frontier_guards, huns/accurate_trebuchets, huns/cheap_cavalry_archers,
huns/no_houses, huns/stable_work, inca/fabric_shields, italians/archer_armour, italians/cheap_fishing_ships,
italians/pirotechnia, japanese/cavalry_archer_vs_archers, jurchens/careful_fire, jurchens/cheap_fortifications,
jurchens/early_engineers, jurchens/gunpowder_sight, khitans/early_heavy_cavalry_archer, khitans/quick_counters,
khitans/strong_forging, khmer/double_crossbow, khmer/scorpion_range, khmer/tusk_swords,
koreans/free_armour_and_towers, magyars/free_forging, magyars/wolf_killers, malay/thalassocracy, malians/farimba,
maya/cheap_archers, maya/cheap_walls, mongols/quick_cavalry_archers, persians/early_parthian_tactics,
persians/knights_vs_archers, portuguese/foragers_bring_wood, romans/cheap_scorpions, saracens/archers_vs_buildings,
shu/bolt_magazine, shu/cheap_archery_upgrades, sicilians/early_donjon, slavs/detinets,
spanish/accurate_cannon_galleons, spanish/supremacy, turks/armoured_scouts, varangians/knights_vs_infantry,
varangians/strong_bloodlines, vietnamese/imperial_skirmisher, wu/free_ship_upgrades, wu/sitting_tiger
