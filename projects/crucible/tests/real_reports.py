"""Report files that the game wrote on 2026-12-29 (F-0053): one short duel, loaded anew for each end.

They hold only numbers. All have the same number of the battle.
"""

MARK = 585120466
_REST = "00" * 16 * 6  # the six players who do not play


# After "resign" and "You have been defeated!"
RESIGNED = bytes.fromhex(
    "ad1c000004000000d23ae0221800000002000000ffffffff02000000"
    + "0100000000000000000000000000000002000000000000000000000000000000"
    + _REST
)
# After quitting while ahead
QUIT_AHEAD = bytes.fromhex(
    "ad1c000004000000d23ae0223200000002000000ffffffff02000000"
    + "01000000000000000000000000000000020000000000000000000000398e633e"
    + _REST
)
# After quitting while behind
QUIT_BEHIND = bytes.fromhex(
    "ad1c000004000000d23ae0226200000002000000ffffffff02000000"
    + "01000000000000000000000000000000020000000000000000000000398e633e"
    + _REST
)
# After a full win
WON = bytes.fromhex(
    "ad1c000004000000d23ae0224f00000002000000ffffffff01000000"
    + "01000000000000000000000000000000020000000000000001000000398e633e"
    + _REST
)
# After being destroyed
DEFEATED = bytes.fromhex(
    "ad1c000004000000d23ae0221300000002000000ffffffff02000000"
    + "0100000000000000010000000000000002000000000000000000000000000000"
    + _REST
)
