"""The trigger variables of the game, 0 to 255: each feature of a battle has a range of its own, from here."""

PLAYERS = 8
DEFEATS = range(PLAYERS)  # 1 for a player who is defeated
KINGS = range(DEFEATS.stop, DEFEATS.stop + PLAYERS)  # who killed each player's King
RELIC = 255  # the Monk with a Relic of an achievement: 1 a Monastery stands, 2 he has come
SITES = range(KINGS.stop, RELIC)  # who holds each site, and what the script remembers of them (`sites/script.py`)
