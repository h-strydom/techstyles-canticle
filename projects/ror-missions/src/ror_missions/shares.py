"""How the villagers of an opponent's town are shared out among the four resources."""

FIRST_VILLAGERS = 7  # So many come before everything else.
RESOURCES = ("food", "wood", "gold", "stone")


def gather(shares: list[int]) -> list[str]:
    """Return the actions that give his villagers these shares of the four resources."""
    return [
        f"set-strategic-number sn-{name}-gatherer-percentage {part}"
        for name, part in zip(RESOURCES, shares, strict=True)
    ]
