# 0061: Crucible's monument and ruins are marks of its own, held by triggers, their bonuses moved by one script

Status: proposed
Date: 2026-12-31

## Context

The owner asked for a monument and ruins on any map that change hands, each with an exact bonus. The game has a Monument of its own: its texts say that another can take it once all units that defend it are dead, and its data has trickle attributes for monuments. They do not say how near counts, what a monument does in a scenario that is not King of the Hill, or whether it can be given any other bonus.

## Decision

- A site is a mark that nobody can attack, with a flag beside it. Triggers give it to a player who has soldiers at it while no enemy has, and take it from a player who is defeated or gone (F-0053). The flag stays Gaia's and takes the holder's colour, so it keeps nobody alive and dies with nobody.
- What a gone player has standing at a site is removed, so that another can take it.
- All that the script remembers is in variables of the scenario, so that a loaded game gives nothing twice.
- The triggers only write the holder into a variable. One script rule reads it, takes the bonus from the one before and gives it to the new one, so both happen in one place.
- Sites are put onto a finished map. No map changes, and a save gives the map it gave.
- A site is about as far on foot for one side as for another, within 10 tiles.
- The monument stands near the middle. Ruins stand one between each two neighbours of different sides, about as far from both; between two sides there are one or two. Behind a band with one passage there are no ruins. A map with no fair middle (a band, a closed map, a mountain or a wood in the middle) offers no monument to three or more sides.
- The map's own numbers pick the monument's resource and the ruins, no ruin twice.
- The owner decided on 2026-12-31 that range and hit points are each rolled for a group of units. A map has one ruin of each before it has a second for another group. Cavalry Archers are the game's class of them, the other groups are lists of units from `civs/data/groups.json`. The Siege Weapons with range leave out rams and those like them. Ships wait for maps with water.
- A share of hit points is given as a number of points, a whole number of them, a twentieth of what each unit has when the ruin is taken, and that number is taken back.
- Sending computer players to a site is written and switched off (`--lure`). The first match decides.

## Consequences

- A technology that multiplies hit points while a siege or infantry ruin is held also multiplies what the ruin added, so a little of the addition stays. One that adds points keeps all of them.
- A unit that an upgrade brings later has the points too, as they were set on every unit of its group.
- The hit point functions and the reading of hit points were not seen in a match of this kind.
- A roll that offers sites has to take its dials through `maps/fitted.py`.
- To be seen in a match: that a script can set a variable of the scenario; that a saved game keeps those variables; that a player who left counts as no longer in the game; that the flag changes colour.
- Nothing of this was seen in the game, and a roll offers none of it.

## The cap on discounts

`give/caps.py` cuts discounts to 80 percent (90 for the computer) where a discount is a factor on a price. So the Villager ruin counts as a factor too: max(45/50, 0.2 / f), where f is the product of the factors on the player's Villagers' food price, with 0.1 in place of 0.2 for the computer. When a player takes the ruin, the script reads what a Villager costs him, takes off the whole food that the factor allows, never more, keeps that number and gives the same back. A player whom the cap may leave less than 5 off is told "up to" 5.
