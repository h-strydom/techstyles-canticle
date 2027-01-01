"""The second way to know who killed a King, for the test match alone: who aimed at it last.

The script of a battle reads the kill counts (`report.xs`). Should a count not rise in the tick in which the King is
gone, a script can still read whom each unit targets, which a match showed for an Archer. This says in the chat, when a
King is gone, which players' fighters aimed at it in the last tick in which any did.
"""

from collections.abc import Sequence


def script(players: int, kinds: Sequence[int]) -> str:
    """Return the XS that watches each enemy King. `kinds` are the units and buildings whose targets are read."""
    looks = "\n".join(f"        mask = crucibleAimBy(by, {kind}, king, mask);" for kind in kinds)
    return f"""int crucibleAimList = -1;
int crucibleAimKing = -1; // the unit that is each player's King
int crucibleAimLast = -1; // the players who aimed at it, one digit each
int crucibleAimSaid = -1;

int crucibleAimBy(int by = 1, int kind = 0, int king = -1, int mask = 0) {{
    crucibleAimList = xsGetPlayerUnitIds(by, kind, crucibleAimList);
    int n = xsArrayGetSize(crucibleAimList);
    for (i = 0; < n) {{
        if (xsGetUnitTargetUnitId(xsArrayGetInt(crucibleAimList, i)) == king) {{
            return (mask * 10 + by);
        }}
    }}
    return (mask);
}}

void crucibleAimAt(int p = 2) {{
    int king = xsArrayGetInt(crucibleAimKing, p);
    if (king < 0) {{
        crucibleAimList = xsGetPlayerUnitIds(p, 434, crucibleAimList);
        if (xsArrayGetSize(crucibleAimList) > 0) {{
            xsArraySetInt(crucibleAimKing, p, xsArrayGetInt(crucibleAimList, 0));
        }}
        return;
    }}
    bool stands = false;
    if (xsDoesUnitExist(king)) {{
        stands = xsGetUnitHitpoints(king) > 0.0;
    }}
    if (stands == false) {{
        if (xsArrayGetInt(crucibleAimSaid, p) == 0) {{
            xsArraySetInt(crucibleAimSaid, p, 1);
            int last = xsArrayGetInt(crucibleAimLast, p);
            xsChatData("Aim: the King of player " + p + " is gone. Last aimed at by player " + last);
        }}
        return;
    }}
    int mask = 0;
    for (by = 1; <= {players}) {{
        if (by != p) {{
{looks}
        }}
    }}
    if (mask > 0) {{
        xsArraySetInt(crucibleAimLast, p, mask);
    }}
}}

rule crucibleAim
    active
    highFrequency
{{
    if (crucibleAimKing < 0) {{
        crucibleAimKing = xsArrayCreateInt(9, -1, "crucibleAimKing");
        crucibleAimLast = xsArrayCreateInt(9, 0, "crucibleAimLast");
        crucibleAimSaid = xsArrayCreateInt(9, 0, "crucibleAimSaid");
    }}
    for (p = 2; <= {players}) {{
        crucibleAimAt(p);
    }}
}}
"""
