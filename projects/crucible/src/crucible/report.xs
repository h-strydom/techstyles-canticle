// Crucible: tells the app how the battle goes and who won, in the file <name of the scenario>.xsdat.
// Every value has 4 bytes, little-endian. First the integers magic, version, mark, game second, number of players,
// difficulty of the game and winner. Then for each of 8 players the integers team, in the game and defeated, and as a
// float the part of him that player 1 destroyed. Last, as a float, the value of what player 1 still had while he was in
// the game, or -1 when nothing of it was ever counted. The file is written anew each time, so it stays small.
// "Defeated" comes from triggers of the scenario with the condition "player defeated", in variables 0 to 7.
// The winner alone says nothing: until somebody has won, the game names who leads.
const int cMark = 0;  // the number of this battle. The app fills it in.
const int cPlayers = 2;  // and how many play.

// teams: the app fills in this function.
int crucibleTeam(int p = 1) {
    return (p);
}

int crucibleSecond = -1;
int crucibleIn = 0;
int crucibleEndWrites = 0;
int crucibleDefeats = 0;

// For each player by his number: what he had lost, what of it player 1 destroyed, the most he ever had, which is what
// he had then and had lost by then, what of that player 1 destroyed, and whether he was out a second ago.
int crucibleLost = -1;
int crucibleMine = -1;
int crucibleBroken = -1;
int crucibleMost = -1;
int crucibleOut = -1;
float crucibleLeft = -1.0;
float crucibleDestroyed = 0.0;

float crucibleValueLost(int p = 1) {
    float found = xsPlayerAttribute(p, cAttributeValueKilledByOthers);
    found = found + xsPlayerAttribute(p, cAttributeValueRazedByOthers);
    return (found);
}

// Whether you were destroyed or left shows only in what you still had. What the game counts for one who is gone was not
// seen, so it is read only while you are in the game.
void crucibleHold() {
    if (xsGetPlayerInGame(1) == true) {
        float held = xsPlayerAttribute(1, cAttributeValueCurrentUnits);
        held = held + xsPlayerAttribute(1, cAttributeValueCurrentBuildings);
        if ((held > 0.0) || (crucibleLeft > 0.0)) {
            crucibleLeft = held;
        }
    }
}

// The game counts what a player lost, not to whom. So what the enemies lost in a second is player 1's in the part in
// which his own count of destroyed value grew in that second. What enemies destroy of each other then stays out.
// What is cleared away after a player is out also raises that count, whoever brought him out. So he is measured a last
// time when he is first seen out, and a second in which such a player loses something counts for nobody.
void crucibleMeasure() {
    if (crucibleLost < 0) {
        crucibleLost = xsArrayCreateFloat(9, 0.0, "crucibleLost");
        crucibleMine = xsArrayCreateFloat(9, 0.0, "crucibleMine");
        crucibleBroken = xsArrayCreateFloat(9, 0.0, "crucibleBroken");
        crucibleMost = xsArrayCreateFloat(9, 0.0, "crucibleMost");
        crucibleOut = xsArrayCreateFloat(9, 0.0, "crucibleOut");
    }
    float destroyed = xsPlayerAttribute(1, cAttributeTotalValueOfKills);
    destroyed = destroyed + xsPlayerAttribute(1, cAttributeTotalValueOfRazings);
    float grown = destroyed - crucibleDestroyed;
    crucibleDestroyed = destroyed;
    float all = 0.0;
    float cleared = 0.0;
    for (p = 2; <= cPlayers) {
        if (crucibleTeam(p) != crucibleTeam(1)) {
            float more = crucibleValueLost(p) - xsArrayGetFloat(crucibleLost, p);
            all = all + more;
            if (xsArrayGetFloat(crucibleOut, p) > 0.0) {
                cleared = cleared + more;
            }
        }
    }
    float share = 0.0;
    if (all > 0.0) {
        share = grown / all;
        if (share > 1.0) {
            share = 1.0;
        }
    }
    if (cleared > 0.0) {
        share = 0.0;
    }
    for (p = 2; <= cPlayers) {
        if (crucibleTeam(p) != crucibleTeam(1)) {
            float lost = crucibleValueLost(p);
            float mine = xsArrayGetFloat(crucibleMine, p);
            if (xsArrayGetFloat(crucibleOut, p) < 1.0) {
                mine = mine + (lost - xsArrayGetFloat(crucibleLost, p)) * share;
                xsArraySetFloat(crucibleMine, p, mine);
            }
            if (xsTriggerVariable(p - 1) > 0) {
                xsArraySetFloat(crucibleOut, p, 1.0);
            }
            xsArraySetFloat(crucibleLost, p, lost);
            float had = lost + xsPlayerAttribute(p, cAttributeValueCurrentUnits);
            had = had + xsPlayerAttribute(p, cAttributeValueCurrentBuildings);
            // Things also vanish without being lost, when he resigns or is cleared, so only the most counts.
            if (had > xsArrayGetFloat(crucibleMost, p)) {
                xsArraySetFloat(crucibleMost, p, had);
            }
            had = xsArrayGetFloat(crucibleMost, p);
            if (had > 0.0) {
                xsArraySetFloat(crucibleBroken, p, mine / had);
            }
        }
    }
}

void crucibleWrite() {
    xsCreateFile(false);
    xsWriteInt(7341);
    xsWriteInt(5);
    xsWriteInt(cMark);
    xsWriteInt(crucibleSecond);
    xsWriteInt(cPlayers);
    xsWriteInt(xsGetDifficulty());
    xsWriteInt(xsGetVictoryPlayer());
    for (p = 1; <= 8) {
        int team = 0;
        int in = 0;
        float broken = 0.0;
        if (p <= cPlayers) {
            team = crucibleTeam(p);
            if (xsGetPlayerInGame(p) == true) {
                in = 1;
            }
            if (crucibleBroken >= 0) {
                broken = xsArrayGetFloat(crucibleBroken, p);
            }
        }
        xsWriteInt(team);
        xsWriteInt(in);
        xsWriteInt(xsTriggerVariable(p - 1));
        xsWriteFloat(broken);
    }
    xsWriteFloat(crucibleLeft);
    xsCloseFile();
}

rule crucibleReport
    active
    highFrequency
{
    int in = 0;
    int defeats = 0;
    int bit = 1;
    for (p = 1; <= cPlayers) {
        if (xsGetPlayerInGame(p) == true) {
            in = in + bit;
        }
        if (xsTriggerVariable(p - 1) > 0) {
            defeats = defeats + bit;
        }
        bit = bit * 2;
    }
    if (in > 0) {
        int now = xsGetGameTime();
        crucibleEndWrites = 0;
        crucibleHold();
        if (now != crucibleSecond) {
            crucibleMeasure();
        }
        if ((now != crucibleSecond) || (in != crucibleIn) || (defeats != crucibleDefeats)) {
            crucibleSecond = now;
            crucibleIn = in;
            crucibleDefeats = defeats;
            crucibleWrite();
        }
    } else {
        // When the match ends, all read as out, and the game time may read 0: the last second is kept. It stays -1
        // when the match was over before the game was seen running. A trigger may set its variable a tick later, so
        // the end is written in each tick that still comes.
        if (crucibleEndWrites < 10) {
            crucibleWrite();
            crucibleEndWrites = crucibleEndWrites + 1;
        }
    }
}
