// 12 rooms, two rounds. In each room soldiers march to a square of palisade, and the script notes who gets in.
const int cRooms = 12;
const int cSoldiers = 10;
const int cPieces = 32;
const int cFirstRound = 60000;  // the speed is set by then
const int cRound = 120000;      // how long the soldiers have
const int cNextRound = 130000;  // from one round to the next
const int cBuildBefore = 5000;
const int cLookEvery = 10000;
const float cInside = 3.5;      // from the middle of the square to the inner side of the palisade

const int cWayWithout = 0;
const int cWayRule = 1;
const int cWayGap = 2;
const int cWayAttackMove = 3;   // a check: no palisade, an enemy beside the way
const int cWayPlainMove = 4;    // a check: the same with a plain move
const int cWayOneSoldier = 5;   // a check: one soldier with a plain move to a closed square

int paSquads = -1; int paWalls = -1; int paOthers = -1;  // for each room an array: soldiers, palisade, house or enemy
int paWay = -1; int paDirection = -1; int paAttacker = -1; int paPlace = -1; int paMissing = -1;
int paInsideAt = -1; int paQuietSince = -1; int paTarget = -1; int paHelped = -1; int paFallen = -1;
int paHitpoints = -1; int paReference = -1; int paMiddle = -1; int paFirstHit = -1;
int paRound = -1;               // the round that stands on the map, -1 for none
int paOrdered = 0;
int paNextLook = 0;
int paDone = 0;

int paNew(string name = "") {
    return (xsArrayCreateInt(cRooms, -1, name));
}

void paSetup() {
    paSquads = paNew("paSquads"); paWalls = paNew("paWalls"); paOthers = paNew("paOthers");
    paWay = paNew("paWay"); paDirection = paNew("paDirection"); paAttacker = paNew("paAttacker"); paPlace = paNew("paPlace");
    paMissing = paNew("paMissing"); paInsideAt = paNew("paInsideAt"); paQuietSince = paNew("paQuietSince");
    paTarget = paNew("paTarget"); paHelped = paNew("paHelped"); paFallen = paNew("paFallen"); paFirstHit = paNew("paFirstHit");
    paHitpoints = xsArrayCreateFloat(cRooms, 0.0, "paHitpoints");
    paMiddle = xsArrayCreateVector(cRooms, vector(0.0, 0.0, 0.0), "paMiddle");
    paReference = xsArrayCreateVector(cRooms * cSoldiers, vector(0.0, 0.0, 0.0), "paReference");
    for (r = 0; < cRooms) {
        xsArraySetInt(paSquads, r, roomNewSquad("paSquad" + r, cSoldiers));
        xsArraySetInt(paWalls, r, roomNewSquad("paWall" + r, cPieces));
        xsArraySetInt(paOthers, r, roomNewSquad("paOther" + r, 1));
    }
}

vector paDirectionOf(int direction = 0) {
    if (direction == 0) { return (roomAt(0.0, 1.0)); }
    if (direction == 1) { return (roomAt(1.0, 0.0)); }
    if (direction == 2) { return (roomAt(0.0, 0.0 - 1.0)); }
    if (direction == 3) { return (roomAt(0.0 - 1.0, 0.0)); }
    return (roomAt(0.70711, 0.70711));
}

// Rooms 0 to 9 take the five directions, each with and without the rule. 10 and 11 have a gap. The second round swaps
// the players, so each way meets each direction from both sides. In one round all soldiers belong to one player: when
// both had some, soldiers died in rooms without an enemy soldier. They probably left to defend their own palisades.
void paPlan(int r = 0, int turn = 0) {
    int way = r % 2;
    int direction = (r / 2) % 5;
    int attacker = 1 + turn;
    if (r >= 10) {
        way = cWayGap;
        direction = r - 10 + 2 * turn;
    }
    if ((cChecks == 1) && (turn == 0)) {
        way = cWayAttackMove + r / 4;
        direction = r % 4;
    }
    // The rooms of the plan stand somewhere else on the map in each match.
    int shift = xsGetMapSeed() % cRooms;
    if (shift < 0) {
        shift = 0 - shift;
    }
    xsArraySetInt(paWay, r, way);
    xsArraySetInt(paDirection, r, direction);
    xsArraySetInt(paAttacker, r, attacker);
    xsArraySetInt(paPlace, r, (r + shift) % cRooms);
}

void paBuildSquare(int r = 0, int owner = 1, vector middle = vector(0.0, 0.0, 0.0), vector way = vector(1.0, 0.0, 0.0)) {
    int wall = xsArrayGetInt(paWalls, r);
    int at = 0;
    for (i = 0 - 4; <= 4) {
        for (k = 0 - 4; <= 4) {
            if ((i == 4) || (i == 0 - 4) || (k == 4) || (k == 0 - 4)) {
                // The gap: the middle of the far side and the piece beside it.
                float along = xsVectorGetX(way) * i + xsVectorGetY(way) * k;
                float beside = xsVectorGetX(way) * k - xsVectorGetY(way) * i;
                bool gap = (xsArrayGetInt(paWay, r) == cWayGap) && (along < 0.0 - 3.9) && (beside > 0.0 - 0.1) && (beside < 1.1);
                if (gap == false) {
                    xsArraySetInt(wall, at, xsCreateUnit(72, owner, middle + roomAt(0.0 + i, 0.0 + k), false, false, false));
                }
                at = at + 1;
            }
        }
    }
    xsArraySetInt(xsArrayGetInt(paOthers, r), 0, xsCreateUnit(70, owner, middle + roomAt(2.5, 2.5), false, false, false));
}

void paBuild(int turn = 0) {
    for (r = 0; < cRooms) {
        paPlan(r, turn);
        int kind = xsArrayGetInt(paWay, r);
        int direction = xsArrayGetInt(paDirection, r);
        int attacker = xsArrayGetInt(paAttacker, r);
        int place = xsArrayGetInt(paPlace, r);
        vector way = paDirectionOf(direction);
        float back = 5.75;
        float far = 16.0;  // the closest piece is 4 tiles from the middle, and the soldiers 12 from it
        if (direction == 4) {
            back = 6.364;
            far = 17.657;
        }
        vector corner = roomAt(15.0 + 30.0 * (place % 4), 38.0 + 32.0 * (place / 4)) - way * back;
        int x = xsVectorGetX(corner);
        int y = xsVectorGetY(corner);
        vector middle = roomAt(0.5 + x, 0.5 + y);
        xsArraySetVector(paMiddle, r, middle);
        int squad = xsArrayGetInt(paSquads, r);
        vector start = middle + way * far;
        if (kind == cWayOneSoldier) {
            roomRow(squad, 0, 1, attacker, 75, start, way, cStanceAggressive);
        } else {
            roomRow(squad, 0, 5, attacker, 75, start - way * 0.5, way, cStanceAggressive);
            roomRow(squad, 5, 5, attacker, 75, start + way * 0.5, way, cStanceAggressive);
        }
        if ((kind == cWayAttackMove) || (kind == cWayPlainMove)) {
            // An enemy that does not fight, 3 tiles beside the middle of the way.
            vector aside = roomAt(0.0 - xsVectorGetY(way), xsVectorGetX(way));
            roomRow(xsArrayGetInt(paOthers, r), 0, 1, 3 - attacker, 75, middle + way * 8.0 + aside * 3.0, way, cStanceNoAttack);
        } else {
            paBuildSquare(r, 3 - attacker, middle, way);
        }
        xsArraySetInt(paInsideAt, r, -1);
        xsArraySetInt(paTarget, r, -1);
        xsArraySetInt(paHelped, r, 0);
        xsArraySetInt(paFallen, r, 0);
        xsArraySetInt(paFirstHit, r, -1);
    }
}

float paDefence(int r = 0) {
    return (roomHitpoints(xsArrayGetInt(paWalls, r)) + roomHitpoints(xsArrayGetInt(paOthers, r)));
}

void paRemember(int r = 0, int now = 0) {
    int squad = xsArrayGetInt(paSquads, r);
    for (i = 0; < cSoldiers) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            xsArraySetVector(paReference, r * cSoldiers + i, xsGetUnitPosition(unit));
        }
    }
    xsArraySetInt(paQuietSince, r, now);
}

int paInsideCount(int r = 0) {
    int squad = xsArrayGetInt(paSquads, r);
    int count = 0;
    for (i = 0; < cSoldiers) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            vector off = xsGetUnitPosition(unit) - xsArrayGetVector(paMiddle, r);
            float dx = xsVectorGetX(off);
            float dy = xsVectorGetY(off);
            if ((dx < cInside) && (dx > 0.0 - cInside) && (dy < cInside) && (dy > 0.0 - cInside)) {
                count = count + 1;
            }
        }
    }
    return (count);
}

void paMarch(int r = 0) {
    int kind = xsArrayGetInt(paWay, r);
    int action = cActionTypeAttackMove;
    if ((kind == cWayPlainMove) || (kind == cWayOneSoldier)) {
        action = cActionTypeMove;
    }
    roomOrder(xsArrayGetInt(paSquads, r), action, xsArrayGetVector(paMiddle, r));
}

void paStart(int now = 0) {
    for (r = 0; < cRooms) {
        int kind = xsArrayGetInt(paWay, r);
        int wanted = cPieces;
        if (kind == cWayGap) {
            wanted = cPieces - 2;
        }
        if ((kind == cWayAttackMove) || (kind == cWayPlainMove)) {
            wanted = 0;
        }
        xsArraySetInt(paMissing, r, wanted - roomAlive(xsArrayGetInt(paWalls, r)));
        xsArraySetFloat(paHitpoints, r, paDefence(r));
        paRemember(r, now);
        paMarch(r);
    }
}

// The rule: without a step of a tile or any damage for a while, all attack the closest piece. When it falls, on they go.
void paHelp(int r = 0, int now = 0) {
    int squad = xsArrayGetInt(paSquads, r);
    int target = xsArrayGetInt(paTarget, r);
    if (target >= 0) {
        if (roomLives(target) == false) {
            xsArraySetInt(paTarget, r, -1);
            xsArraySetInt(paFallen, r, xsArrayGetInt(paFallen, r) + 1);
            paMarch(r);
            paRemember(r, now);
            return;
        }
    }
    if (now - xsArrayGetInt(paQuietSince, r) < cPatience) {
        return;
    }
    int piece = roomClosest(roomMiddle(squad), xsArrayGetInt(paWalls, r));
    if (piece < 0) {
        return;
    }
    xsArraySetInt(paTarget, r, piece);
    xsArraySetInt(paHelped, r, xsArrayGetInt(paHelped, r) + 1);
    roomOrder(squad, cActionTypeDefault, xsGetUnitPosition(piece), piece);
    paRemember(r, now);
}

void paWatch(int r = 0, int now = 0, int since = 0) {
    int squad = xsArrayGetInt(paSquads, r);
    float defence = paDefence(r);
    bool progress = false;
    if (defence < xsArrayGetFloat(paHitpoints, r) - 0.001) {
        progress = true;
        if (xsArrayGetInt(paFirstHit, r) < 0) {
            xsArraySetInt(paFirstHit, r, since);
        }
    }
    xsArraySetFloat(paHitpoints, r, defence);
    for (i = 0; < cSoldiers) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            if (roomDistance(xsGetUnitPosition(unit), xsArrayGetVector(paReference, r * cSoldiers + i)) >= 1.0) {
                progress = true;
            }
        }
    }
    if (progress) {
        paRemember(r, now);
    }
    if ((xsArrayGetInt(paInsideAt, r) < 0) && (paInsideCount(r) > 0)) {
        xsArraySetInt(paInsideAt, r, since);
    }
    if ((xsArrayGetInt(paWay, r) == cWayRule) && (xsArrayGetInt(paInsideAt, r) < 0)) {
        paHelp(r, now);
    }
}

// What the soldiers do meanwhile.
void paLook(int r = 0, int since = 0) {
    int squad = xsArrayGetInt(paSquads, r);
    int aiming = 0;
    for (i = 0; < cSoldiers) {
        int unit = xsArrayGetInt(squad, i);
        if (roomLives(unit)) {
            if (xsGetUnitTargetUnitId(unit) >= 0) {
                aiming = aiming + 1;
            }
        }
    }
    openRecord("look");
    recordInt(paRound); recordInt(r); recordInt(since); recordInt(roomAlive(squad)); recordInt(aiming); recordInt(paInsideCount(r));
    recordFloat(roomDistance(roomMiddle(squad), xsArrayGetVector(paMiddle, r)));
    recordFloat(xsArrayGetFloat(paHitpoints, r));
    closeRecord();
}

void paResult(int r = 0) {
    openRecord("room");
    recordInt(paRound); recordInt(r); recordInt(xsArrayGetInt(paPlace, r)); recordInt(xsArrayGetInt(paWay, r));
    recordInt(xsArrayGetInt(paDirection, r)); recordInt(xsArrayGetInt(paAttacker, r)); recordInt(xsArrayGetInt(paMissing, r));
    recordInt(xsArrayGetInt(paInsideAt, r)); recordInt(xsArrayGetInt(paFirstHit, r)); recordInt(xsArrayGetInt(paHelped, r));
    recordInt(xsArrayGetInt(paFallen, r)); recordInt(roomAlive(xsArrayGetInt(paSquads, r)));
    closeRecord();
    roomClear(xsArrayGetInt(paSquads, r));
    roomClear(xsArrayGetInt(paWalls, r));
    roomClear(xsArrayGetInt(paOthers, r));
}

rule paTick
    active
    highFrequency
{
    int now = xsGetWorldTime();
    if ((now < cFirstRound - cBuildBefore) || (paDone == 1)) {
        return;
    }
    if (paSquads < 0) {
        paSetup();
    }
    roomRun(now);
    int turn = (now - cFirstRound + cBuildBefore) / cNextRound;
    int since = now - cFirstRound - cNextRound * turn;
    if (paRound != turn) {
        if (turn >= 2) {
            paDone = 1;
            roomGapRecords();
            openRecord("done"); recordInt(cPatience); closeRecord();
            return;
        }
        paRound = turn;
        paOrdered = 0;
        paBuild(turn);
        return;
    }
    if (since < 0) {
        return;
    }
    if (paOrdered == 0) {
        paOrdered = 1;
        paNextLook = cLookEvery;
        paStart(now);
        return;
    }
    if (paOrdered == 2) {
        return;
    }
    if (since >= cRound) {
        paOrdered = 2;
        for (r = 0; < cRooms) { paResult(r); }
        return;
    }
    for (k = 0; < cRooms) { paWatch(k, now, since); }
    if (since >= paNextLook) {
        paNextLook = paNextLook + cLookEvery;
        for (m = 0; < cRooms) { paLook(m, since); }
    }
}
