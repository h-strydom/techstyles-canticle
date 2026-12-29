"""Which rule fits the map that a battle is played on."""

from crucible.melee import field_map
from crucible.melee.model import Rolled
from crucible.melee.pool import Modifier


def suits(rule: Modifier, found: Rolled) -> bool:
    """Say whether the rule means something on this battle's map."""
    on = {target for effect in rule.effects for target in effect.on}
    # A town that starts with its walls has them already, so forbidding walls would hardly be a rule.
    return "@walls" not in on or field_map.spec(found).dials["start"] == "open"
