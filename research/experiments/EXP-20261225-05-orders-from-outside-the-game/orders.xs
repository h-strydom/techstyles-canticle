// Writes a state of 400 objects in each run, takes orders from outside, and notes how late they are.
const int cOrders = 150;
const int cFirstOrder = 60000;  // the speed is set by then
const int cEvery = 4000;
const int cStand = 5000;        // for so long a scout must have stood
const int cLost = 2000;         // an order without movement after this is lost
const int cScouts = 20;
const int cObjects = 400;

int orAll = -1;        // the scouts first
int orSeed = 0;
int orTurn = 0;        // the number of this run
int orStateTurn = -1;  // for the last 1000 runs: which one, and when
int orStateTime = -1;
int orPlaces = -1;     // where each scout was in the run before
int orStill = -1;      // since when each scout stands
int orAsk = 0;         // the order that the state asks for, from 1 on
int orWho = -1;
int orOwn = 0;
int orHalf = 0;
int orForeign = 0;
int orDone = 0;
int orStood = -1; int orAsked = -1; int orGot = -1; int orMoved = -1; int orThought = -1;
int orOwnStood = -1; int orOwnGiven = -1; int orOwnMoved = -1;
int orWatch = 0;       // the order whose movement is awaited, 0 for none
vector orFrom = vector(0.0, 0.0, 0.0);
int orOwnWatch = 0;
vector orOwnFrom = vector(0.0, 0.0, 0.0);

int orNew(string name = "", int size = 1) {
    return (xsArrayCreateInt(size, -1, name));
}

void orSetup(int now = 0) {
    orSeed = xsGetMapSeed();
    orAll = roomNewSquad("orAll", cObjects);
    orStateTurn = orNew("orStateTurn", 1000);
    orStateTime = orNew("orStateTime", 1000);
    orStill = orNew("orStill", cScouts);
    orPlaces = xsArrayCreateVector(cScouts, vector(0.0, 0.0, 0.0), "orPlaces");
    orStood = orNew("orStood", cOrders + 1);
    orAsked = orNew("orAsked", cOrders + 1);
    orGot = orNew("orGot", cOrders + 1);
    orMoved = orNew("orMoved", cOrders + 1);
    orThought = orNew("orThought", cOrders + 1);
    orOwnStood = orNew("orOwnStood", cOrders + 1);
    orOwnGiven = orNew("orOwnGiven", cOrders + 1);
    orOwnMoved = orNew("orOwnMoved", cOrders + 1);
    for (i = 0; < cScouts) {
        roomRow(orAll, i, 1, 1, 448, roomAt(30.5 + 12.0 * (i % 5), 24.5 + 8.0 * (i / 5)), roomAt(1.0, 0.0), cStanceNoAttack);
        xsArraySetVector(orPlaces, i, xsGetUnitPosition(xsArrayGetInt(orAll, i)));
        xsArraySetInt(orStill, i, now);
    }
    // 190 men-at-arms for each player, far from the scouts and from each other.
    for (k = 0; < 19) {
        roomRow(orAll, cScouts + 10 * k, 10, 1, 75, roomAt(12.5 + 1.5 * k, 100.5), roomAt(1.0, 0.0), cStanceNoAttack);
        roomRow(orAll, cScouts + 190 + 10 * k, 10, 2, 75, roomAt(80.5 + 1.5 * k, 100.5), roomAt(1.0, 0.0), cStanceNoAttack);
    }
}

int orScout(int who = 0) {
    return (xsArrayGetInt(orAll, who));
}

int orHasStood(int who = 0, int now = 0) {
    if (now - xsArrayGetInt(orStill, who) >= cStand) {
        return (1);
    }
    return (0);
}

void orLookAtScouts(int now = 0) {
    for (i = 0; < cScouts) {
        vector place = xsGetUnitPosition(orScout(i));
        if (roomDistance(place, xsArrayGetVector(orPlaces, i)) > 0.001) {
            xsArraySetVector(orPlaces, i, place);
            xsArraySetInt(orStill, i, now);
        }
    }
    if (orWatch > 0) {
        if (roomDistance(xsGetUnitPosition(orScout((orWatch - 1) % 10)), orFrom) > 0.001) {
            xsArraySetInt(orMoved, orWatch, now);
            orWatch = 0;
        } else if (now - xsArrayGetInt(orGot, orWatch) > cLost) {
            orWatch = 0;
        }
    }
    if (orOwnWatch > 0) {
        if (roomDistance(xsGetUnitPosition(orScout(10 + (orOwnWatch - 1) % 10)), orOwnFrom) > 0.001) {
            xsArraySetInt(orOwnMoved, orOwnWatch, now);
            orOwnWatch = 0;
        } else if (now - xsArrayGetInt(orOwnGiven, orOwnWatch) > cLost) {
            orOwnWatch = 0;
        }
    }
}

// The answer: mark, state, order, scout, thinking time, x, y, state, mark.
void orReadAnswer(int now = 0) {
    if (xsOpenFile("canticle-orders") == false) {
        return;
    }
    if (xsGetFileSize() < 36) {
        xsCloseFile();
        orHalf = orHalf + 1;
        return;
    }
    int mark = xsReadInt();
    int turn = xsReadInt();
    int order = xsReadInt();
    int who = xsReadInt();
    int thought = xsReadInt();
    float x = xsReadFloat();
    float y = xsReadFloat();
    int turnAgain = xsReadInt();
    int markAgain = xsReadInt();
    xsCloseFile();
    if ((turn != turnAgain) || (mark != markAgain)) {
        orHalf = orHalf + 1;
        return;
    }
    if (mark != orSeed) {
        orForeign = orForeign + 1;
        return;
    }
    if ((order != orAsk) || (who != orWho) || (orAsk == 0)) {
        return;
    }
    if (xsArrayGetInt(orGot, order) >= 0) {
        return;
    }
    if (xsArrayGetInt(orStateTurn, turn % 1000) != turn) {
        return;
    }
    xsArraySetInt(orAsked, order, xsArrayGetInt(orStateTime, turn % 1000));
    xsArraySetInt(orGot, order, now);
    xsArraySetInt(orThought, order, thought);
    orFrom = xsGetUnitPosition(orScout(who));
    orWatch = order;
    roomOrderOne(orScout(who), cActionTypeMove, roomAt(x, y));
}

void orAskNext(int now = 0) {
    if ((orAsk < cOrders) && (now >= cFirstOrder + cEvery * orAsk)) {
        orAsk = orAsk + 1;
        orWho = (orAsk - 1) % 10;
        xsArraySetInt(orStood, orAsk, orHasStood(orWho, now));
    }
    if ((orOwn < cOrders) && (now >= cFirstOrder + cEvery * orOwn + 2000)) {
        orOwn = orOwn + 1;
        int own = 10 + (orOwn - 1) % 10;
        float step = 3.0;
        if (((orOwn - 1) / 10) % 2 == 1) {
            step = 0.0 - 3.0;
        }
        xsArraySetInt(orOwnStood, orOwn, orHasStood(own, now));
        xsArraySetInt(orOwnGiven, orOwn, now);
        orOwnFrom = xsGetUnitPosition(orScout(own));
        orOwnWatch = orOwn;
        roomOrderOne(orScout(own), cActionTypeMove, orOwnFrom + roomAt(step, 0.0));
    }
}

void orWriteState(int now = 0) {
    orTurn = orTurn + 1;
    xsArraySetInt(orStateTurn, orTurn % 1000, orTurn);
    xsArraySetInt(orStateTime, orTurn % 1000, now);
    restartFile();
    openRecord("state");
    recordInt(orSeed);
    recordInt(orTurn);
    recordInt(now);
    recordInt(orAsk);
    recordInt(orWho);
    recordFloats(8 * cObjects);
    for (i = 0; < cObjects) {
        int unit = xsArrayGetInt(orAll, i);
        vector place = xsGetUnitPosition(unit);
        xsWriteFloat(0.0 + unit);
        xsWriteFloat(0.0 + xsGetUnitOwner(unit));
        xsWriteFloat(0.0 + xsGetUnitObjectId(unit));
        xsWriteFloat(xsVectorGetX(place));
        xsWriteFloat(xsVectorGetY(place));
        xsWriteFloat(xsGetUnitHitpoints(unit));
        xsWriteFloat(0.0 + xsGetUnitTargetUnitId(unit));
        xsWriteFloat(xsGetUnitProperty(unit, cUnitActionId));
    }
    recordInt(orTurn);
    recordInt(orSeed);
    closeRecord();
}

void orResults() {
    restartFile();
    openRecord("orders");
    recordInt(orSeed);
    recordInt(orTurn);
    recordInt(orHalf);
    recordInt(orForeign);
    recordInt(roomAlive(orAll));
    closeRecord();
    roomGapRecords();
    for (i = 1; <= cOrders) {
        openRecord("outside");
        recordInt(i);
        recordInt(xsArrayGetInt(orStood, i));
        recordInt(xsArrayGetInt(orAsked, i));
        recordInt(xsArrayGetInt(orGot, i));
        recordInt(xsArrayGetInt(orMoved, i));
        recordInt(xsArrayGetInt(orThought, i));
        closeRecord();
        openRecord("own");
        recordInt(i);
        recordInt(xsArrayGetInt(orOwnStood, i));
        recordInt(xsArrayGetInt(orOwnGiven, i));
        recordInt(xsArrayGetInt(orOwnMoved, i));
        closeRecord();
    }
}

rule orTick
    active
    highFrequency
{
    int now = xsGetWorldTime();
    if ((now < 3000) || (orDone == 1)) {
        return;
    }
    if (orAll < 0) {
        orSetup(now);
    }
    if (now >= (cLimit - 6) * 1000) {
        orDone = 1;
        orResults();
        return;
    }
    if (now >= cFirstOrder) {
        roomRun(now);
    }
    orLookAtScouts(now);
    orReadAnswer(now);
    orAskNext(now);
    orWriteState(now);
}
