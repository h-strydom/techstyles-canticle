// Writes the state of a match to a file once per game second, and says who won.
// The game writes at most 1 MiB to a file (F-0029). So most values are written only every ten seconds and at the end.
// Every value is a little-endian int32 or float32. A string is an int32 length and then the bytes.
const int cLimit = 0;         // game seconds after which the match is ended, 0 for never. The runner fills it in.
const int cMark = 0;          // a short hash of the map and all scripts. The runner fills it in.
const int cUnitsEvery = 60;   // game seconds between two full lists of units
const int cAllEvery = 10;     // game seconds between two records with every value

const int cKindStart = 1001;
const int cKindState = 1002;
const int cKindUnits = 1003;
const int cKindLimit = 1004;
const int cKindAll = 1005;
const int cKindRecord = 1006;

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
    xsWriteInt(xsGetVictoryPlayer());
}

// For the script of a test, which follows after this one. openRecord, then any of the five, then closeRecord.
void openRecord(string name = "") {
    xsCreateFile(true);
    writeHead(cKindRecord);
    xsWriteString(name);
}

void recordInt(int value = 0) {
    xsWriteInt(1);
    xsWriteInt(value);
}

void recordFloat(float value = 0.0) {
    xsWriteInt(2);
    xsWriteFloat(value);
}

void recordText(string value = "") {
    xsWriteInt(3);
    xsWriteString(value);
}

void recordPlace(vector value = vector(0.0, 0.0, 0.0)) {
    xsWriteInt(4);
    xsWriteVector(value);
}

// Many numbers at once. As many calls of xsWriteFloat have to follow as it says.
void recordFloats(int count = 0) {
    xsWriteInt(5);
    xsWriteInt(count);
}

void closeRecord() {
    xsWriteInt(0);
    xsCloseFile();
}

// 44 bytes in every game second.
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
}

void writeMore(int p = 1) {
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

void writeState(int complete = 0) {
    xsCreateFile(true);
    if (complete == 1) {
        writeHead(cKindAll);
    } else {
        writeHead(cKindState);
    }
    writePlayer(1);
    writePlayer(2);
    if (complete == 1) {
        writeMore(1);
        writeMore(2);
    }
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

void writeStart() {
    xsCreateFile(false);
    writeHead(cKindStart);
    xsWriteInt(3);  // the version of this file
    xsWriteInt(xsGetMapSeed());
    xsWriteInt(xsGetNumPlayers());
    xsWriteInt(xsGetVictoryType());
    xsWriteInt(xsGetDifficulty());
    xsWriteInt(cLimit);
    xsWriteInt(cMark);
    for (p = 1; <= 2) {
        xsWriteInt(xsGetPlayerCivilization(p));
        xsWriteInt(xsGetPlayerType(p));
        xsWriteString(xsGetPlayerName(p));
    }
    xsCloseFile();
}

void main() {
    writeStart();
}

void writeLimit() {
    xsCreateFile(true);
    writeHead(cKindLimit);
    xsCloseFile();
}

// For the script of a test that writes more than the 1 MiB of F-0029. The file begins again, with all that the runner
// has to see. All records are gone then, and the plan of the batch has to say "state_each_second": false.
void restartFile() {
    writeStart();
    if (limitDone == 1) {
        writeLimit();
    }
    writeState(1);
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
        if ((now % cAllEvery == 0) || (in != 3)) {
            writeState(1);
        } else {
            writeState(0);
        }
        lastTime = now;
        lastIn = in;
        if ((cLimit > 0) && (now >= cLimit) && (limitDone == 0)) {
            limitDone = 1;
            // The game needs a winner to end the match. This record says that nobody won.
            writeLimit();
            xsDeclareVictory(1, true);
        }
    }
}
