// Squads for tests in separate places of one flat map. A test names this script before its own.
// A squad is an array of unit ids. -1 and dead units stay in it, and every function here leaves them out.
int roomOne = -1;
int roomSome = -1;
int roomGaps = -1;
int roomLastRun = -1;
int roomRuns = 0;

vector roomAt(float x = 0.0, float y = 0.0) {
    return (xsVectorSet(x, y, 0.0));
}

int roomNewSquad(string name = "", int size = 1) {
    return (xsArrayCreateInt(size, -1, name));
}

// A dead unit can still exist for a while.
bool roomLives(int unit = -1) {
    if (unit < 0) {
        return (false);
    }
    if (xsDoesUnitExist(unit) == false) {
        return (false);
    }
    return (xsGetUnitHitpoints(unit) > 0.0);
}

// One row of units across the way, one tile from each other. The way is a vector of length 1.
void roomRow(int squad = -1, int from = 0, int count = 1, int player = 1, int object = 0, vector middle = vector(0.0, 0.0, 0.0), vector way = vector(1.0, 0.0, 0.0), int stance = 0) {
    vector across = roomAt(0.0 - xsVectorGetY(way), xsVectorGetX(way));
    for (i = 0; < count) {
        int unit = xsCreateUnit(object, player, middle + across * (0.0 + i - (count - 1) * 0.5), false, false, false);
        xsSetUnitProperty(unit, cUnitStance, 0.0 + stance);
        xsArraySetInt(squad, from + i, unit);
    }
}

void roomClear(int squad = -1) {
    for (i = 0; < xsArrayGetSize(squad)) {
        int unit = xsArrayGetInt(squad, i);
        if (unit >= 0) {
            if (xsDoesUnitExist(unit)) {
                xsRemoveUnit(unit);
            }
        }
        xsArraySetInt(squad, i, -1);
    }
}

int roomAlive(int squad = -1) {
    int count = 0;
    for (i = 0; < xsArrayGetSize(squad)) {
        if (roomLives(xsArrayGetInt(squad, i))) {
            count = count + 1;
        }
    }
    return (count);
}

float roomHitpoints(int squad = -1) {
    float sum = 0.0;
    for (i = 0; < xsArrayGetSize(squad)) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            sum = sum + xsGetUnitHitpoints(unit);
        }
    }
    return (sum);
}

float roomDistance(vector one = vector(0.0, 0.0, 0.0), vector other = vector(0.0, 0.0, 0.0)) {
    return (xsVectorLength(one - other));
}

// The living unit of a squad that is closest to a place, or -1.
int roomClosest(vector place = vector(0.0, 0.0, 0.0), int squad = -1) {
    int best = -1;
    float least = 9999.0;
    for (i = 0; < xsArrayGetSize(squad)) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            float far = roomDistance(place, xsGetUnitPosition(unit));
            if (far < least) {
                least = far;
                best = unit;
            }
        }
    }
    return (best);
}

vector roomMiddle(int squad = -1) {
    vector sum = vector(0.0, 0.0, 0.0);
    int count = 0;
    for (i = 0; < xsArrayGetSize(squad)) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            sum = sum + xsGetUnitPosition(unit);
            count = count + 1;
        }
    }
    if (count == 0) {
        return (sum);
    }
    return (sum / (0.0 + count));
}

void roomOrderOne(int unit = -1, int action = 0, vector place = vector(0.0, 0.0, 0.0), int target = -1) {
    if (roomOne < 0) {
        roomOne = xsArrayCreateInt(1, -1, "roomOne");
    }
    xsArraySetInt(roomOne, 0, unit);
    if (target >= 0) {
        xsTaskUnits(roomOne, action, xsGetUnitPosition(target), target);
    } else {
        xsTaskUnits(roomOne, action, place);
    }
}

// One order for all who live.
void roomOrder(int squad = -1, int action = 0, vector place = vector(0.0, 0.0, 0.0), int target = -1) {
    int living = roomAlive(squad);
    int at = 0;
    if (living == 0) {
        return;
    }
    if (roomSome < 0) {
        roomSome = xsArrayCreateInt(1, -1, "roomSome");
    }
    xsArrayResizeInt(roomSome, living);
    for (i = 0; < xsArrayGetSize(squad)) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            xsArraySetInt(roomSome, at, unit);
            at = at + 1;
        }
    }
    if (target >= 0) {
        xsTaskUnits(roomSome, action, xsGetUnitPosition(target), target);
    } else {
        xsTaskUnits(roomSome, action, place);
    }
}

// Call it in each run of the fast rule. It counts how many game milliseconds lie between two runs.
void roomRun(int now = 0) {
    if (roomGaps < 0) {
        roomGaps = xsArrayCreateInt(1000, 0, "roomGaps");
    }
    if (roomLastRun >= 0) {
        int gap = now - roomLastRun;
        if (gap > 999) {
            gap = 999;
        }
        xsArraySetInt(roomGaps, gap, xsArrayGetInt(roomGaps, gap) + 1);
    }
    roomLastRun = now;
    roomRuns = roomRuns + 1;
}

// One record "gap" for each length: the milliseconds, and how often.
void roomGapRecords() {
    for (i = 0; < 1000) {
        if (xsArrayGetInt(roomGaps, i) > 0) {
            openRecord("gap");
            recordInt(i);
            recordInt(xsArrayGetInt(roomGaps, i));
            closeRecord();
        }
    }
}
