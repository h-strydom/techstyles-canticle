// Crucible: tells the app how the battle goes and who won, in the file <name of the scenario>.xsdat.
// Every value has 4 bytes, little-endian. First the integers magic, version, mark, game second, number of players,
// difficulty of the game and winner. Then for each of 8 players the integers team, in the game, defeated, and the game
// second at which he was first seen defeated or out of the game, or -1. Last, as a float, the value of what player 1 still had while he
// was in the game, or -1 when nothing of it was ever counted. The file is written anew each time, so it stays small.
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

// For each player by his number: the second at which he fell or left, or -1.
int crucibleFell = -1;
float crucibleLeft = -1.0;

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

// A player falls once. One who resigns or quits beside others is out without being defeated, and is gone from then on.
// When the match has ended the game time may read 0, so the last second that was seen counts.
void crucibleNote() {
    if (crucibleFell < 0) {
        crucibleFell = xsArrayCreateInt(9, -1, "crucibleFell");
    }
    for (p = 1; <= cPlayers) {
        bool gone = false;
        if (xsTriggerVariable(p - 1) > 0) {
            gone = true;
        }
        if (xsGetPlayerInGame(p) == false) {
            gone = true;
        }
        if (gone == true) {
            if (xsArrayGetInt(crucibleFell, p) < 0) {
                xsArraySetInt(crucibleFell, p, crucibleSecond);
            }
        }
    }
}

void crucibleWrite() {
    xsCreateFile(false);
    xsWriteInt(7341);
    xsWriteInt(6);
    xsWriteInt(cMark);
    xsWriteInt(crucibleSecond);
    xsWriteInt(cPlayers);
    xsWriteInt(xsGetDifficulty());
    xsWriteInt(xsGetVictoryPlayer());
    for (p = 1; <= 8) {
        int team = 0;
        int in = 0;
        int fell = -1;
        if (p <= cPlayers) {
            team = crucibleTeam(p);
            if (xsGetPlayerInGame(p) == true) {
                in = 1;
            }
            if (crucibleFell >= 0) {
                fell = xsArrayGetInt(crucibleFell, p);
            }
        }
        xsWriteInt(team);
        xsWriteInt(in);
        xsWriteInt(xsTriggerVariable(p - 1));
        xsWriteInt(fell);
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
        if ((now != crucibleSecond) || (in != crucibleIn) || (defeats != crucibleDefeats)) {
            crucibleSecond = now;
            crucibleIn = in;
            crucibleDefeats = defeats;
            crucibleNote();
            crucibleWrite();
        }
    } else {
        // When the match ends, all read as out, and the game time may read 0: the last second is kept. It stays -1
        // when the match was over before the game was seen running. A trigger may set its variable a tick later, so
        // the end is written in each tick that still comes.
        if (crucibleEndWrites < 10) {
            crucibleNote();
            crucibleWrite();
            crucibleEndWrites = crucibleEndWrites + 1;
        }
    }
}
