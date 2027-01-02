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
const bool cKings = false;  // whether this is a battle for the King. The app fills it in.
const int cKing = 434;
// Where the numbers that the script itself writes stand among a player's: first the killer of his King, and behind it
// these. The app fills it in.
const int cKillerAt = 0;
const int cAtStockBefore = 1;  // of a killer: all four resources together, before and after he took a stock
const int cAtStockAfter = 2;
const int cAtGatheredBefore = 3;  // and what the game counts as gathered, before and after
const int cAtGatheredAfter = 4;
const int cAtTrickle = 5;  // of each resource, all that the trickle gave him
const int cAtLimit = 6;  // his limit of population
const int cAtKillsCleared = 7;  // of what he is counted, what fell away when the goal cleared a fallen player
const int cAtRazingsCleared = 8;
const int cAtRelicsOnMap = 9;
const int cAtKingAimMost = 10;  // of the one whose King fell: how many of his who killed the most of them did, and the next
const int cAtKingAimSecond = 11;
const int cRelic = 285;
const int cMonkWithRelic = 286;  // one who carries a Relic
const int cRelicsHeld = 7;  // the player attribute: Relics in his Monasteries
const int cRelicGiven = 255;  // the trigger variable that is 2 once a Monk with a Relic was given (`relic_monk.py`)
const bool cKingStock = false;  // the bonus for the killer of a King, all off. The app fills it in.
const int cKingTrickle = 0;
const int cKingRoom = 0;
const int cKingVariable = 8;  // the trigger variable for player 1's King. The app fills it in.
const int cCrucibleLimit = 200;  // the limit of the scenario for a computer player. The app fills it in, and the next two.
const int cCrucibleYours = 200;  // and yours: you are player 1
const int cCrucibleMost = 500;
const int cCrucibleRoom = 32;  // the player attribute that adds to the limit
// The killer of a King is the one who killed the most of his player's units and buildings of late: the game counts no
// kill in the tick in which he is gone, as a match showed. Game seconds without a kill after which a fight is over.
const int cKingAimFor = 60;
const int cKingNobody = 9;  // in the trigger variable of a King for whom nobody is named
const int cWriteEvery = 10;  // game seconds between two files of a running match. The app reads the same file.

// teams: the app fills in this function.
int crucibleTeam(int p = 1) {
    return (p);
}

int crucibleSecond = -1;
int crucibleRelicsNoted = 0;
float crucibleRelicsFound = 0.0;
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

// For each player by his number. Only a King who stood at the first look counts, for the one who had him then.
int crucibleKingState = -1;  // 1 while he has one, 2 once it is gone
int crucibleKingHeld = -1;  // how many Kings he had in the tick before
int crucibleKingFalls = -1;  // 1 when his is gone in this tick
int crucibleKingOut = -1;  // 1 when he was out while it still stood
int crucibleKingAim = -1;  // the game second at which each other one last killed or razed something of his
int crucibleKingOn = -1;  // and how many in that fight
int crucibleKingSeen = -1;  // and how many in the whole match
int crucibleKingLook = 0;  // whose counts were read last: one player's in each tick
int crucibleKingStock = -1;  // what he had then: the game's resources 0 to 3, food, wood, stone and gold
int crucibleKingOwner = -1;  // who took it and gets the trickle for it
int crucibleKingDue = -1;  // and when the next time
int crucibleKingTook = -1;  // 1 when he took a stock and what came of it is still to be written
int crucibleKingsStanding = 0;

// For each pair of players, what one had killed and razed of the other when that one fell.
int crucibleShare = -1;
int crucibleShared = -1;  // by player: 1 once it was noted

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

void crucibleMake() {
    if (crucibleNumbers < 0) {
        crucibleNumbers = xsArrayCreateFloat(8 * cNumbers, -1.0, "crucibleNumbers");
        crucibleCourse = xsArrayCreateFloat(8 * cMinutes * 3, -1.0, "crucibleCourse");
    }
}

// kills: the app fills in these two functions.
float crucibleKillsOf(int by = 1, int of = 1) {
    return (0.0);
}

float crucibleRazedOf(int by = 1, int of = 1) {
    return (0.0);
}

float crucibleBase(int p = 1) {
    float base = 0.0;
    base = base + cCrucibleLimit;
    if (p == 1) {
        base = base - cCrucibleLimit;
        base = base + cCrucibleYours;
    }
    return (base);
}

// Whatever gives a player room, the game never gets a limit above the most.
void crucibleLimit(int p = 1) {
    float most = 0.0;
    most = most + cCrucibleMost;
    most = most - crucibleBase(p);
    if (xsPlayerAttribute(p, cCrucibleRoom) > most) {
        xsEffectAmount(cModResource, cCrucibleRoom, cAttributeSet, most, p);
    }
}

void crucibleKeep(int p = 1, int offset = 0, float value = 0.0) {
    crucibleMake();
    crucibleNow((p - 1) * cNumbers + cKillerAt + offset, value);
}

float crucibleStock(int p = 1) {
    float all = 0.0;
    for (r = 0; <= 3) {
        all = all + xsPlayerAttribute(p, r);
    }
    return (all);
}

float crucibleGathered(int p = 1) {
    float all = 0.0;
    all = all + xsPlayerAttribute(p, cAttributeFoodTotal);
    all = all + xsPlayerAttribute(p, cAttributeWoodTotal);
    all = all + xsPlayerAttribute(p, cAttributeStoneTotal);
    all = all + xsPlayerAttribute(p, cAttributeGoldTotal);
    return (all);
}

// A goal clears a fallen player away some seconds later, and the game counts that for others. So what each had of him
// is noted as he falls, in every tick, so that it is still before the clearing.
void crucibleShares() {
    if (crucibleShare < 0) {
        crucibleShare = xsArrayCreateFloat(162, 0.0, "crucibleShare");
        crucibleShared = xsArrayCreateInt(9, 0, "crucibleShared");
    }
    for (p = 1; <= cPlayers) {
        if ((xsTriggerVariable(p - 1) > 0) && (xsArrayGetInt(crucibleShared, p) == 0)) {
            xsArraySetInt(crucibleShared, p, 1);
            for (k = 1; <= cPlayers) {
                xsArraySetFloat(crucibleShare, p * 9 + k, crucibleKillsOf(k, p));
                xsArraySetFloat(crucibleShare, 81 + p * 9 + k, crucibleRazedOf(k, p));
            }
        }
    }
}

void crucibleCleared(int k = 1) {
    float kills = 0.0;
    float razings = 0.0;
    if (crucibleShare >= 0) {
        for (p = 1; <= cPlayers) {
            if (xsArrayGetInt(crucibleShared, p) == 1) {
                float more = crucibleKillsOf(k, p) - xsArrayGetFloat(crucibleShare, p * 9 + k);
                if (more > 0.0) {
                    kills = kills + more;
                }
                more = crucibleRazedOf(k, p) - xsArrayGetFloat(crucibleShare, 81 + p * 9 + k);
                if (more > 0.0) {
                    razings = razings + more;
                }
            }
        }
    }
    crucibleMake();
    crucibleMost((k - 1) * cNumbers + cKillerAt + cAtKillsCleared, kills);
    crucibleMost((k - 1) * cNumbers + cKillerAt + cAtRazingsCleared, razings);
}

void crucibleKingReward(int by = 1, int of = 1) {
    if (cKingStock == true) {
        crucibleKeep(by, cAtStockBefore, crucibleStock(by));
        crucibleKeep(by, cAtGatheredBefore, crucibleGathered(by));
        xsArraySetInt(crucibleKingTook, by, 1);
        for (r = 0; <= 3) {
            xsEffectAmount(cModResource, r, cAttributeAdd, xsArrayGetFloat(crucibleKingStock, of * 4 + r), by);
            xsEffectAmount(cModResource, r, cAttributeSet, 0.0, of);
        }
    }
    if (cKingRoom > 0) {
        float room = 0.0;
        room = room + cKingRoom;
        xsEffectAmount(cModResource, cCrucibleRoom, cAttributeAdd, room, by);
        crucibleLimit(by);
    }
    xsArraySetInt(crucibleKingOwner, of, by);
    xsArraySetInt(crucibleKingDue, of, xsGetGameTime() + 60);
}

void crucibleKingWatch(int p = 1) {
    int out = 0;
    if (xsTriggerVariable(p - 1) > 0) {
        out = 1;
    }
    if (xsGetPlayerInGame(p) == false) {
        out = 1;
    }
    xsArraySetInt(crucibleKingOut, p, out);
    for (r = 0; <= 3) {
        xsArraySetFloat(crucibleKingStock, p * 4 + r, xsPlayerAttribute(p, r));
    }
}

// How many units and buildings of each other one a player has killed and razed, one player in each tick. It reads
// counts alone: to ask all units whom they go for, in every tick, is suspected of freezing the game. A King who is gone
// in this tick is not looked at, as what is cleared away may count as killed.
void crucibleKingAims() {
    crucibleKingLook = crucibleKingLook + 1;
    if (crucibleKingLook > cPlayers) {
        crucibleKingLook = 1;
    }
    int k = crucibleKingLook;
    for (q = 1; <= cPlayers) {
        if ((q != k) && (xsArrayGetInt(crucibleKingState, q) == 1) && (xsArrayGetInt(crucibleKingFalls, q) == 0)) {
            int at = q * 9 + k;
            int count = crucibleKillsOf(k, q);
            int razed = crucibleRazedOf(k, q);
            count = count + razed;
            int more = count - xsArrayGetInt(crucibleKingSeen, at);
            if (more > 0) {
                int fight = xsArrayGetInt(crucibleKingOn, at);
                if (xsGetGameTime() - xsArrayGetInt(crucibleKingAim, at) > cKingAimFor) {
                    fight = 0;
                }
                xsArraySetInt(crucibleKingOn, at, fight + more);
                xsArraySetInt(crucibleKingAim, at, xsGetGameTime());
                xsArraySetInt(crucibleKingSeen, at, count);
            }
        }
    }
}

// Who is out takes nothing, though his men stand for some seconds yet: what he took would be lost to all.
int crucibleKingPlays(int k = 1) {
    if ((xsTriggerVariable(k - 1) == 0) && (xsGetPlayerInGame(k) == true)) {
        return (1);
    }
    return (0);
}

int crucibleKingLate(int p = 1, int k = 1) {
    if ((k != p) && (crucibleKingPlays(k) == 1)) {
        if (xsGetGameTime() - xsArrayGetInt(crucibleKingAim, p * 9 + k) <= cKingAimFor) {
            return (1);
        }
    }
    return (0);
}

// A player who was already out loses his King to nobody: what is cleared away may count as killed. The goal marks him
// out in the very tick in which the King dies, so only the tick before says whether he was. A King that somebody else
// has now was not killed. One who falls in the same tick takes nothing: what he had goes to who took him.
void crucibleKingFell(int p = 1, bool changed = false) {
    int killer = 0;
    int most = 0;
    int second = 0;
    bool fought = false;  // whether anybody who plays killed something of his of late; if not, the whole match counts
    for (w = 1; <= cPlayers) {
        if (crucibleKingLate(p, w) == 1) {
            fought = true;
        }
    }
    for (k = 1; <= cPlayers) {
        if ((k != p) && (crucibleKingPlays(k) == 1) && ((fought == false) || (crucibleKingLate(p, k) == 1))) {
            int on = xsArrayGetInt(crucibleKingSeen, p * 9 + k);
            if (fought == true) {
                on = xsArrayGetInt(crucibleKingOn, p * 9 + k);
            }
            if (on > most) {
                second = most;
                most = on;
                killer = k;
            }
            if ((k != killer) && (on > second)) {
                second = on;
            }
        }
    }
    float first = 0.0;
    first = first + most;
    crucibleKeep(p, cAtKingAimMost, first);
    float next = 0.0;
    next = next + second;
    crucibleKeep(p, cAtKingAimSecond, next);
    if ((most == second) || (changed == true)) {
        killer = 0;
    }
    if (xsArrayGetInt(crucibleKingOut, p) == 1) {
        killer = 0;
    }
    xsArraySetInt(crucibleKingState, p, 2);
    float number = 0.0;
    number = number + killer;
    crucibleKeep(p, 0, number);
    if (killer == 0) {
        xsSetTriggerVariable(cKingVariable + p - 1, cKingNobody);
    }
    if (killer > 0) {
        xsSetTriggerVariable(cKingVariable + p - 1, killer);
        if (xsArrayGetInt(crucibleKingFalls, killer) == 0) {
            crucibleKingReward(killer, p);
        }
    }
}

void crucibleKingStart() {
    crucibleKingState = xsArrayCreateInt(9, 0, "crucibleKingState");
    crucibleKingHeld = xsArrayCreateInt(9, 0, "crucibleKingHeld");
    crucibleKingFalls = xsArrayCreateInt(9, 0, "crucibleKingFalls");
    crucibleKingOut = xsArrayCreateInt(9, 0, "crucibleKingOut");
    crucibleKingAim = xsArrayCreateInt(81, -100, "crucibleKingAim");
    crucibleKingOn = xsArrayCreateInt(81, 0, "crucibleKingOn");
    crucibleKingSeen = xsArrayCreateInt(81, 0, "crucibleKingSeen");
    crucibleKingStock = xsArrayCreateFloat(36, 0.0, "crucibleKingStock");
    crucibleKingOwner = xsArrayCreateInt(9, 0, "crucibleKingOwner");
    crucibleKingDue = xsArrayCreateInt(9, 0, "crucibleKingDue");
    crucibleKingTook = xsArrayCreateInt(9, 0, "crucibleKingTook");
    for (p = 1; <= cPlayers) {
        int kings = xsGetObjectCount(p, cKing);
        xsArraySetInt(crucibleKingHeld, p, kings);
        if (kings > 0) {
            xsArraySetInt(crucibleKingState, p, 1);
        }
    }
}

// All that fell in a tick are settled from how things stood before it. Once the match has ended everything reads 0,
// which kills no King.
void crucibleKings() {
    if (crucibleKingState < 0) {
        crucibleKingStart();
    }
    int playing = 0;
    for (a = 1; <= cPlayers) {
        if (xsGetPlayerInGame(a) == true) {
            playing = playing + 1;
        }
    }
    if (playing > 0) {
        bool changed = false;
        crucibleKingsStanding = 0;
        for (p = 1; <= cPlayers) {
            if (xsArrayGetInt(crucibleKingTook, p) == 1) {
                crucibleKeep(p, cAtStockAfter, crucibleStock(p));
                crucibleKeep(p, cAtGatheredAfter, crucibleGathered(p));
                xsArraySetInt(crucibleKingTook, p, 0);
            }
            int kings = xsGetObjectCount(p, cKing);
            if (kings > xsArrayGetInt(crucibleKingHeld, p)) {
                changed = true;
            }
            xsArraySetInt(crucibleKingHeld, p, kings);
            xsArraySetInt(crucibleKingFalls, p, 0);
            if (xsArrayGetInt(crucibleKingState, p) == 1) {
                if (kings > 0) {
                    crucibleKingsStanding = crucibleKingsStanding + 1;
                    crucibleKingWatch(p);
                }
                if (kings == 0) {
                    xsArraySetInt(crucibleKingFalls, p, 1);
                }
            }
        }
        if (crucibleKingsStanding > 0) {
            crucibleKingAims();
        }
        for (f = 1; <= cPlayers) {
            if (xsArrayGetInt(crucibleKingFalls, f) == 1) {
                crucibleKingFell(f, changed);
            }
        }
    }
}

void crucibleKingTrickle() {
    if ((cKingTrickle > 0) && (crucibleKingOwner >= 0)) {
        float amount = 0.0;
        amount = amount + cKingTrickle;
        for (p = 1; <= cPlayers) {
            int owner = xsArrayGetInt(crucibleKingOwner, p);
            if ((owner > 0) && (xsGetGameTime() >= xsArrayGetInt(crucibleKingDue, p))) {
                for (r = 0; <= 3) {
                    xsEffectAmount(cModResource, r, cAttributeAdd, amount, owner);
                }
                xsArraySetInt(crucibleKingDue, p, xsArrayGetInt(crucibleKingDue, p) + 60);
                crucibleMake();
                float given = xsArrayGetFloat(crucibleNumbers, (owner - 1) * cNumbers + cKillerAt + cAtTrickle);
                if (given < 0.0) {
                    given = 0.0;
                }
                given = given + amount;
                crucibleKeep(owner, cAtTrickle, given);
            }
        }
    }
}

// The game counts a Relic in a Monastery as nobody's still, so those are taken off to give the ones that lie free.
float crucibleRelicsFree() {
    float found = 0.0;
    found = found + xsGetObjectCount(0, cRelic);
    for (p = 1; <= cPlayers) {
        found = found - xsPlayerAttribute(p, cRelicsHeld);
    }
    return (found);
}

// A Monk who carries one is no Relic to the game.
float crucibleRelicsCarried() {
    float found = 0.0;
    for (p = 1; <= cPlayers) {
        found = found + xsGetObjectCount(p, cMonkWithRelic);
    }
    return (found);
}

// All of the map, free, in a Monastery or carried: those of the first second, and one that an achievement brings later.
void crucibleRelics() {
    if (crucibleRelicsNoted == 0) {
        crucibleRelicsNoted = 1;
        crucibleRelicsFound = crucibleRelicsFound + xsGetObjectCount(0, cRelic);
        crucibleRelicsFound = crucibleRelicsFound + crucibleRelicsCarried();
    }
    float there = crucibleRelicsFound;
    if (xsTriggerVariable(cRelicGiven) > 1) {
        there = there + 1.0;
    }
    crucibleKeep(1, cAtRelicsOnMap, there);
}

// The game counts 0 for much of a match in its last tick, so what is of the moment is read only while a player is in
// the game and has something, and what only grows keeps its highest value.
void crucibleTally() {
    crucibleMake();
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
        crucibleCleared(p);
        if (here == true) {
            crucibleLimit(p);
            float limit = 0.0;
            limit = limit + crucibleBase(p);
            limit = limit + xsPlayerAttribute(p, cCrucibleRoom);
            crucibleKeep(p, cAtLimit, limit);
        }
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

// Each tick, as two kills in one second could not be told apart. It stands before the report, which writes what it
// found, and ends itself where there is no King to watch.
rule crucibleKing
    active
    highFrequency
{
    if (cKings == true) {
        crucibleKings();
        crucibleKingTrickle();
    }
    if ((cKings == false) || ((cKingTrickle == 0) && (crucibleKingsStanding == 0) && (xsGetGameTime() > 5))) {
        xsDisableSelf();
    }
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
        crucibleShares();
        crucibleRelics();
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
