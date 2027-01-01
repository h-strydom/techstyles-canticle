// Crucible: tells the app how the battle goes and who won, in the file <name of the scenario>.xsdat.
// Every value has 4 bytes, little-endian. First the integers magic, version, mark, game second, number of players,
// difficulty of the game and winner. Then for each of 8 players the integers team, in the game, defeated, and the game
// second at which he was first seen defeated or out of the game, or -1. Last, as a float, the value of what player 1 still had while he
// was in the game, or -1 when nothing of it was ever counted. Then the integer count of numbers for each player and, for
// each of 8 players, so many floats; the integer count of minutes of the course and, for each of 8 players, for 120
// minutes, the floats population, military population and resources gathered so far. -1 means not counted. The file is
// written anew each time, and has one size.
// "Defeated" comes from triggers of the scenario with the condition "player defeated", in variables 0 to 7.
// The winner alone says nothing: until somebody has won, the game names who leads.
const int cMark = 0;  // the number of this battle. The app fills it in.
const int cPlayers = 2;  // and how many play.
const int cNumbers = 1;  // and how many numbers are kept for each. The app fills it in.
const int cMinutes = 120;
const int cWriteEvery = 10;  // game seconds between two files of a running match. The app reads the same file.

// teams: the app fills in this function.
int crucibleTeam(int p = 1) {
    return (p);
}

int crucibleSecond = -1;
int crucibleWritten = -1;  // the second of the last file
int crucibleIn = 0;
int crucibleEndWrites = 0;
int crucibleDefeats = 0;

// For each player by his number: the second at which he fell or left, or -1.
int crucibleFell = -1;
float crucibleLeft = -1.0;

int crucibleNumbers = -1;  // of all 8 players, cNumbers each
int crucibleCourse = -1;  // of all 8 players, cMinutes times 3 each
int crucibleMinutes = 0;  // how far the course goes

void crucibleNow(int at = 0, float value = 0.0) {
    xsArraySetFloat(crucibleNumbers, at, value);
}

void crucibleMost(int at = 0, float value = 0.0) {
    if (value > xsArrayGetFloat(crucibleNumbers, at)) {
        crucibleNow(at, value);
    }
}

// XS passes a whole number on as it is, even where a float is asked for, and gives a sum the type of what stands
// first. So a whole number becomes a float like this.
void crucibleFirst(int at = 0) {
    if (xsArrayGetFloat(crucibleNumbers, at) < 0.0) {
        float second = 0.0;
        second = second + crucibleSecond;
        crucibleNow(at, second);
    }
}

// count: the app fills in this function.
void crucibleCount(int p = 1, bool here = false) {
}

// The game counts 0 for much of a match in its last tick, so what is of the moment is read only while a player is in
// the game and has something, and what only grows keeps its highest value.
void crucibleTally() {
    if (crucibleNumbers < 0) {
        crucibleNumbers = xsArrayCreateFloat(8 * cNumbers, -1.0, "crucibleNumbers");
        crucibleCourse = xsArrayCreateFloat(8 * cMinutes * 3, -1.0, "crucibleCourse");
    }
    for (p = 1; <= cPlayers) {
        bool here = false;
        if (xsGetPlayerInGame(p) == true) {
            float held = xsPlayerAttribute(p, cAttributeValueCurrentUnits);
            held = held + xsPlayerAttribute(p, cAttributeValueCurrentBuildings);
            if (held > 0.0) {
                here = true;
            }
        }
        crucibleCount(p, here);
    }
}

void crucibleMinute() {
    int minute = crucibleSecond / 60;
    if ((minute >= crucibleMinutes) && (minute < cMinutes)) {
        for (p = 1; <= cPlayers) {
            if (xsGetPlayerInGame(p) == true) {
                int at = ((p - 1) * cMinutes + minute) * 3;
                float gathered = xsPlayerAttribute(p, cAttributeFoodTotal);
                gathered = gathered + xsPlayerAttribute(p, cAttributeWoodTotal);
                gathered = gathered + xsPlayerAttribute(p, cAttributeStoneTotal);
                gathered = gathered + xsPlayerAttribute(p, cAttributeGoldTotal);
                xsArraySetFloat(crucibleCourse, at, xsPlayerAttribute(p, cAttributePopulation));
                xsArraySetFloat(crucibleCourse, at + 1, xsPlayerAttribute(p, cAttributeMilitaryPopulation));
                xsArraySetFloat(crucibleCourse, at + 2, gathered);
            }
        }
        crucibleMinutes = minute + 1;
    }
}

void crucibleWriteTally() {
    xsWriteInt(cNumbers);
    for (i = 0; < 8 * cNumbers) {
        float number = -1.0;
        if (crucibleNumbers >= 0) {
            number = xsArrayGetFloat(crucibleNumbers, i);
        }
        xsWriteFloat(number);
    }
    xsWriteInt(crucibleMinutes);
    for (j = 0; < 8 * cMinutes * 3) {
        float point = -1.0;
        if (crucibleCourse >= 0) {
            point = xsArrayGetFloat(crucibleCourse, j);
        }
        xsWriteFloat(point);
    }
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
        // Your King is gone: what you still own is cleared, and counts as gone. One who leaves is out at once.
        if (crucibleFell >= 0) {
            int fell = xsArrayGetInt(crucibleFell, 1);
            if ((xsTriggerVariable(0) > 0) && (fell >= 0) && (crucibleSecond > fell)) {
                crucibleLeft = 0.0;
            }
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
    xsWriteInt(7);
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
    crucibleWriteTally();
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
            bool news = false;
            if ((in != crucibleIn) || (defeats != crucibleDefeats) || (crucibleWritten < 0)) {
                news = true;
            }
            if (now - crucibleWritten >= cWriteEvery) {
                news = true;
            }
            crucibleSecond = now;
            crucibleIn = in;
            crucibleDefeats = defeats;
            crucibleNote();
            crucibleTally();
            crucibleMinute();
            if (news == true) {
                crucibleWritten = now;
                crucibleWrite();
            }
        }
    } else {
        // When the match ends, all read as out, and the game time may read 0: the last second is kept. It stays -1
        // when the match was over before the game was seen running. A trigger may set its variable a tick later, so
        // the end is written in each tick that still comes.
        if (crucibleEndWrites < 10) {
            crucibleNote();
            if (crucibleSecond >= 0) {
                crucibleTally();
            }
            crucibleWrite();
            crucibleEndWrites = crucibleEndWrites + 1;
        }
    }
}
