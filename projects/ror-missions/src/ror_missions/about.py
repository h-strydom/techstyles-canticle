"""What a player reads about a mod of ours, in the game and on a mod page."""

AUTHOR = "techstyles"
REPOSITORY = "https://github.com/h-strydom/techstyles-canticle"


def description(title: str) -> str:
    """Name the campaign, where to report a problem, and Microsoft's notice (BOR-6)."""
    return (
        f"{title} of Age of Empires: Definitive Edition, for Return of Rome, with new computer opponents.\n\n"
        f"Feedback and bug reports: {REPOSITORY}\n\n"
        "Age of Empires: Definitive Edition and Age of Empires II: Definitive Edition © Microsoft Corporation. "
        f'{title} was created under Microsoft\'s "Game Content Usage Rules" '
        "(https://www.xbox.com/en-US/developers/rules) using assets from these games, "
        "and it is not endorsed by or affiliated with Microsoft."
    )
