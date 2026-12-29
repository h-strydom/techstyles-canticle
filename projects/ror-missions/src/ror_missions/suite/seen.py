"""What a trigger can see, as short words for the tests."""

from collections.abc import Callable

from ror_missions.suite.cell import Area, Step
from scenarios.library import Trigger

LESS = 1
VILLAGERS = 4  # The class of all villagers. Their id changes with their work.


def there(player: int, kind: int, area: Area) -> Callable[[int], Step]:
    """At least so many objects of one kind stand in an area."""
    return lambda amount: (
        lambda trigger: trigger.new_condition.objects_in_area(
            quantity=amount, object_list=kind, source_player=player, **area.fields()
        )
    )


def group_there(player: int, group: int, area: Area) -> Callable[[int], Step]:
    return lambda amount: (
        lambda trigger: trigger.new_condition.objects_in_area(
            quantity=amount, object_group=group, source_player=player, **area.fields()
        )
    )


def nobody_there(player: int, group: int, area: Area) -> Step:
    return lambda trigger: trigger.new_condition.objects_in_area(
        quantity=1, object_group=group, source_player=player, inverted=1, **area.fields()
    )


def owns(player: int, kind: int, amount: int = 1) -> Step:
    return lambda trigger: trigger.new_condition.own_objects(quantity=amount, object_list=kind, source_player=player)


def any_of(steps: list[Step]) -> Step:
    """At least one of these is true. Each must be a single condition: a long list of pairs never came true."""

    def look(trigger: Trigger) -> None:
        for number, step in enumerate(steps):
            if number:
                _ = trigger.new_condition.or_()
            _ = step(trigger)

    return look


def both(first: Step, second: Step) -> Step:
    """Both are true at once."""

    def look(trigger: Trigger) -> None:
        _ = first(trigger)
        _ = second(trigger)

    return look


def destroyed(thing: int) -> Step:
    return lambda trigger: trigger.new_condition.destroy_object(unit_object=thing)


def hurt(thing: int, less_than: int) -> Step:
    """A thing has fewer hit points than this."""
    return lambda trigger: trigger.new_condition.object_hp(quantity=less_than, unit_object=thing, comparison=LESS)


def captured(thing: int, player: int) -> Step:
    return lambda trigger: trigger.new_condition.capture_object(unit_object=thing, source_player=player)


def defeated(player: int) -> Step:
    return lambda trigger: trigger.new_condition.player_defeated(source_player=player)


def has(player: int, resource: int, amount: int) -> Step:
    return lambda trigger: trigger.new_condition.accumulate_attribute(
        quantity=amount, attribute=resource, source_player=player
    )


def lacks(player: int, resource: int, amount: int) -> Step:
    """A player has less than this of a resource."""
    return lambda trigger: trigger.new_condition.accumulate_attribute(
        quantity=amount, attribute=resource, source_player=player, inverted=1
    )
