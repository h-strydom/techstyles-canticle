// Writes the state of a match to a file once per game second, and says who won.
// Every value is a little-endian int32 or float32. A string is an int32 length and then the bytes.
const int cLimit = 0;         // game seconds after which the match is ended, 0 for never. The runner fills it in.
const int cUnitsEvery = 60;   // game seconds between two full lists of units

const int cKindStart = 1001;
const int cKindState = 1002;
const int cKindUnits = 1003;
const int cKindLimit = 1004;

int lastTime = -1;
int lastIn = -1;
int limitDone = 0;

int inGame(int p = 1) {
    if (xsGetPlayerInGame(p) == true) {
        return (1);
    }
    return (0);
}

void writeAttribute(int p = 1, int a = 0) {
    xsWriteFloat(xsPlayerAttribute(p, a));
}

void writeHead(int kind = 0) {
    xsWriteInt(kind);
    xsWriteInt(xsGetGameTime());
    xsWriteInt(xsGetWorldTime());
    xsWriteInt(xsGetTurn());
    xsWriteInt(xsGetVictoryPlayer());
}

void writePlayer(int p = 1) {
    xsWriteInt(inGame(p));
    writeAttribute(p, cAttributeFood);
    writeAttribute(p, cAttributeWood);
    writeAttribute(p, cAttributeStone);
    writeAttribute(p, cAttributeGold);
    writeAttribute(p, cAttributeCurrentAge);
    writeAttribute(p, cAttributePopulation);
    writeAttribute(p, cAttributePopulationCap);  // the room left: houses minus population
    writeAttribute(p, cAttributeCivilianPopulation);
    writeAttribute(p, cAttributeMilitaryPopulation);
    writeAttribute(p, cAttributeKills);
    writeAttribute(p, cAttributeRazings);
    writeAttribute(p, cAttributeTotalValueOfKills);
    writeAttribute(p, cAttributeTotalValueOfRazings);
    writeAttribute(p, cAttributeFoodTotal);
    writeAttribute(p, cAttributeWoodTotal);
    writeAttribute(p, cAttributeStoneTotal);
    writeAttribute(p, cAttributeGoldTotal);
    writeAttribute(p, cAttributeValueCurrentUnits);
    writeAttribute(p, cAttributeValueCurrentBuildings);
    writeAttribute(p, cAttributeResearchCount);
    writeAttribute(p, cAttributeExploration);
    writeAttribute(p, cAttributeVillagersCreatedTotal);
    writeAttribute(p, cAttributeVillagersIdleSecondsTotal);
    writeAttribute(p, cAttributeRelics);
    xsWriteInt(xsGetObjectCount(p, cVillagerClass));
    xsWriteInt(xsGetObjectCount(p, cInfantryClass));
    xsWriteInt(xsGetObjectCount(p, cArcherClass));
    xsWriteInt(xsGetObjectCount(p, cCavalryClass));
    xsWriteInt(xsGetObjectCount(p, cSiegeWeaponClass));
    xsWriteInt(xsGetObjectCount(p, cBuildingClass));
}

void writeState() {
    xsCreateFile(true);
    writeHead(cKindState);
    writePlayer(1);
    writePlayer(2);
    xsCloseFile();
}

void writeUnits(int p = 1) {
    int n = xsGetPlayerNumberOfObjects(p);
    int c = 0;
    xsCreateFile(true);
    writeHead(cKindUnits);
    xsWriteInt(p);
    for (i = 0; < n) {
        c = xsGetObjectCount(p, i);
        // 900 to 999 also answer as classes, and would count units twice.
        if ((c > 0) && ((i < 900) || (i > 999))) {
            xsWriteInt(i);
            xsWriteInt(c);
        }
    }
    xsWriteInt(-1);
    xsCloseFile();
}

void main() {
    xsCreateFile(false);
    writeHead(cKindStart);
    xsWriteInt(1);
    xsWriteInt(xsGetMapSeed());
    xsWriteInt(xsGetNumPlayers());
    xsWriteInt(xsGetVictoryType());
    xsWriteInt(xsGetDifficulty());
    xsWriteInt(cLimit);
    for (p = 1; <= 2) {
        xsWriteInt(xsGetPlayerCivilization(p));
        xsWriteInt(xsGetPlayerType(p));
        xsWriteString(xsGetPlayerName(p));
    }
    xsCloseFile();
}

rule matchState
    active
    highFrequency
{
    int now = xsGetGameTime();
    int in = inGame(1) + 2 * inGame(2);
    if ((now != lastTime) || (in != lastIn)) {
        if ((now != lastTime) && (now % cUnitsEvery == 0)) {
            writeUnits(1);
            writeUnits(2);
        }
        lastTime = now;
        lastIn = in;
        writeState();
        if ((cLimit > 0) && (now >= cLimit) && (limitDone == 0)) {
            limitDone = 1;
            // The game needs a winner to end the match. This record says that nobody won.
            xsCreateFile(true);
            writeHead(cKindLimit);
            xsCloseFile();
            xsDeclareVictory(1, true);
        }
    }
}
