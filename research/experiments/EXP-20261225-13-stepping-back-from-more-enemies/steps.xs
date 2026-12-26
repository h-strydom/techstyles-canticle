// 5 lanes with 16 fights each: 8 archers against 5 or 8 men-at-arms. A copy of stepping.xs of EXP-20261225-07, with
// a third way to lead the archers, and with notes about units that leave their lane.
const int cWayKeep = 0;         // A: they stand, and keep a target until it is dead
const int cWayChoose = 1;       // B: they stand, and choose the closest enemy at each shot
const int cWayStep = 2;         // C: as B, and they step back between the shots
const int cLanes = 5;
const int cFights = 16;
const int cArchers = 8;
const int cMostMen = 10;
const int cFirstFight = 60000;  // the speed is set by then
const int cNextFight = 75000;
const int cLongest = 60000;
const int cEvents = 60;         // at most so many notes of damage before the first hit on an archer
const int cReload = 2000;
const float cReach = 4.3;       // the range of an archer, and the half widths of two soldiers
const float cClose = 6.0;       // a squad steps back only from an enemy closer than this
const float cEnd = 3.0;         // so close to the end of its lane, a squad stands
const float cStep = 3.0;        // further than a squad comes before it turns
const float cHalfLane = 8.5;    // a lane is 17 tiles wide
const int cMostUnits = 18;      // of both sides in a lane: 8 archers, then up to 10 men-at-arms
const int cWatch = 200;         // game milliseconds between two looks at who is outside of his lane

int stArchers = -1; int stMen = -1;                 // for each lane an array
int stFight = -1; int stBegan = -1; int stOver = -1;
int stWay = -1; int stSetting = -1; int stSide = -1; int stCount = -1; int stToward = -1;
int stPhase = -1;                                   // stepping back: 0 ready to shoot, 1 shooting, 2 walking
int stShotAt = -1; int stLooked = -1; int stFirstDamage = -1; int stFirstHit = -1; int stAtEnd = -1; int stOrders = -1;
int stEvents = -1; int stAimArchers = -1; int stAimMen = -1; int stNotes = -1;
int stHealthMen = -1; int stHealthArchers = -1;
int stWatched = -1; int stLeftAt = -1; int stOutside = -1; int stFurthest = -1;  // the last three for each unit
int stDone = 0;

int stNew(string name = "", int size = 5) {
    return (xsArrayCreateInt(size, -1, name));
}

void stSetup() {
    stArchers = stNew("stArchers"); stMen = stNew("stMen"); stFight = stNew("stFight"); stBegan = stNew("stBegan");
    stOver = stNew("stOver"); stWay = stNew("stWay"); stSetting = stNew("stSetting"); stSide = stNew("stSide");
    stCount = stNew("stCount"); stToward = stNew("stToward"); stPhase = stNew("stPhase"); stShotAt = stNew("stShotAt");
    stLooked = stNew("stLooked"); stFirstDamage = stNew("stFirstDamage"); stFirstHit = stNew("stFirstHit");
    stAtEnd = stNew("stAtEnd"); stOrders = stNew("stOrders"); stEvents = stNew("stEvents");
    stAimArchers = stNew("stAimArchers", cLanes * cArchers); stAimMen = stNew("stAimMen", cLanes * cMostMen);
    stNotes = xsArrayCreateFloat(cLanes * cEvents * 3, 0.0, "stNotes");
    stHealthMen = xsArrayCreateFloat(cLanes, 0.0, "stHealthMen");
    stHealthArchers = xsArrayCreateFloat(cLanes, 0.0, "stHealthArchers");
    stWatched = stNew("stWatched"); stLeftAt = stNew("stLeftAt", cLanes * cMostUnits);
    stOutside = stNew("stOutside", cLanes * cMostUnits);
    stFurthest = xsArrayCreateFloat(cLanes * cMostUnits, 0.0, "stFurthest");
    for (l = 0; < cLanes) {
        xsArraySetInt(stArchers, l, roomNewSquad("stArchers" + l, cArchers));
        xsArraySetInt(stMen, l, roomNewSquad("stMen" + l, cMostMen));
    }
    // What this build says about the units. The plan was calculated with 0.96 tiles, 4 tiles and 2 seconds.
    for (p = 1; <= 2) {
        for (k = 0; < 2) {
            int object = 4 + 71 * k;
            openRecord("unit");
            recordInt(p); recordInt(object);
            recordFloat(xsGetObjectAttribute(p, object, cMovementSpeed, -1)); recordFloat(xsGetObjectAttribute(p, object, cMaxRange, -1));
            recordFloat(xsGetObjectAttribute(p, object, cAttackReloadTime, -1)); recordFloat(xsGetObjectAttribute(p, object, cAttackDelay, -1));
            recordFloat(xsGetObjectAttribute(p, object, cHitpoints, -1));
            closeRecord();
        }
    }
}

// Game milliseconds after the start of a shot, when the squad gets its next order to shoot.
int stShootAgain(int way = 0) {
    if (way == cWayChoose) {
        return (cChooseAgain);
    }
    return (cShootAgain);
}

void stBegin(int l = 0, int fight = 0, int now = 0) {
    // In each round every lane has another kind of fight, and the kinds move on by one lane from round to round. So in 16
    // rounds each kind is played 16 times: 8 times from each side, and from each side 4 times in each direction.
    int kind = (fight + l) % 5;
    int men = 5;
    int way = kind;
    if (kind > 2) {
        men = 8;
        way = kind - 2;
    }
    int side = 1 + fight % 2;
    int turn = (fight / 2) % 2;
    if (cTrial == 1) {
        // Only A and B against 5, 40 times each.
        men = 5;
        way = (fight + l) % 2;
        side = 1 + (fight / 2 + l) % 2;
        turn = (fight / 4 + l) % 2;
    }
    // The archers walk away from the enemy, towards the end of the lane that is further from them.
    int toward = 1;
    if (turn == 1) {
        toward = 0 - 1;
    }
    vector away = roomAt(0.0 + toward, 0.0);
    vector place = roomAt(60.0 - 4.0 * toward, 30.5 + 17.0 * l);
    int archers = xsArrayGetInt(stArchers, l);
    int enemies = xsArrayGetInt(stMen, l);
    roomRow(archers, 0, cArchers, side, 4, place, away, cStanceStandGround);
    roomRow(enemies, 0, men, 3 - side, 75, place - away * 8.0, away, cStanceAggressive);
    xsArraySetInt(stFight, l, fight); xsArraySetInt(stBegan, l, now); xsArraySetInt(stOver, l, 0);
    xsArraySetInt(stWay, l, way); xsArraySetInt(stSetting, l, 0); xsArraySetInt(stSide, l, side);
    xsArraySetInt(stCount, l, men); xsArraySetInt(stToward, l, toward); xsArraySetInt(stPhase, l, 0);
    xsArraySetInt(stShotAt, l, 0 - 9999); xsArraySetInt(stLooked, l, 0 - 9999); xsArraySetInt(stFirstDamage, l, -1);
    xsArraySetInt(stFirstHit, l, -1); xsArraySetInt(stAtEnd, l, 0); xsArraySetInt(stOrders, l, 0); xsArraySetInt(stEvents, l, 0);
    for (i = 0; < cArchers) { xsArraySetInt(stAimArchers, l * cArchers + i, -1); }
    for (k = 0; < cMostMen) { xsArraySetInt(stAimMen, l * cMostMen + k, -1); }
    xsArraySetInt(stWatched, l, now);
    for (u = 0; < cMostUnits) {
        xsArraySetInt(stLeftAt, l * cMostUnits + u, -1); xsArraySetInt(stOutside, l * cMostUnits + u, 0);
        xsArraySetFloat(stFurthest, l * cMostUnits + u, 0.0);
    }
    xsArraySetFloat(stHealthMen, l, roomHitpoints(enemies));
    xsArraySetFloat(stHealthArchers, l, roomHitpoints(archers));
}

// Each man goes for the closest archer. He gets a new order only when his archer is dead or another is closer by a tile.
void stLeadMen(int l = 0) {
    int enemies = xsArrayGetInt(stMen, l);
    int archers = xsArrayGetInt(stArchers, l);
    for (i = 0; < xsArrayGetInt(stCount, l)) {
        int man = xsArrayGetInt(enemies, i);
        if (roomLives(man)) {
            vector place = xsGetUnitPosition(man);
            int aim = xsArrayGetInt(stAimMen, l * cMostMen + i);
            int closest = roomClosest(place, archers);
            bool change = false;
            if (closest >= 0) {
                if (roomLives(aim) == false) {
                    change = true;
                } else if (roomDistance(place, xsGetUnitPosition(aim)) > roomDistance(place, xsGetUnitPosition(closest)) + 1.0) {
                    change = true;
                }
            }
            if (change) {
                xsArraySetInt(stAimMen, l * cMostMen + i, closest);
                roomOrderOne(man, cActionTypeDefault, place, closest);
            }
        }
    }
}

// Each archer shoots at the enemy closest to him, once one is in reach. again: also when he aims at one that lives.
int stShoot(int l = 0, bool again = false) {
    int archers = xsArrayGetInt(stArchers, l);
    int enemies = xsArrayGetInt(stMen, l);
    int given = 0;
    for (i = 0; < cArchers) {
        int archer = xsArrayGetInt(archers, i);
        if (roomLives(archer)) {
            int aim = xsArrayGetInt(stAimArchers, l * cArchers + i);
            if (again || (roomLives(aim) == false)) {
                vector place = xsGetUnitPosition(archer);
                int closest = roomClosest(place, enemies);
                if (closest >= 0) {
                    if (roomDistance(place, xsGetUnitPosition(closest)) <= cReach) {
                        xsArraySetInt(stAimArchers, l * cArchers + i, closest);
                        roomOrderOne(archer, cActionTypeDefault, place, closest);
                        given = given + 1;
                    } else {
                        xsArraySetInt(stAimArchers, l * cArchers + i, -1);
                    }
                }
            }
        }
    }
    return (given);
}

// The distance from the squad to its closest enemy, and whether the squad is at the end of its lane.
float stEnemyDistance(int l = 0) {
    vector middle = roomMiddle(xsArrayGetInt(stArchers, l));
    int closest = roomClosest(middle, xsArrayGetInt(stMen, l));
    if (closest < 0) {
        return (999.0);
    }
    return (roomDistance(middle, xsGetUnitPosition(closest)));
}

bool stIsAtEnd(int l = 0) {
    float x = xsVectorGetX(roomMiddle(xsArrayGetInt(stArchers, l)));
    if (xsArrayGetInt(stToward, l) > 0) {
        return (x > 115.0 - cEnd);
    }
    return (x < 5.0 + cEnd);
}

void stStepBack(int l = 0) {
    int archers = xsArrayGetInt(stArchers, l);
    for (i = 0; < cArchers) {
        int archer = xsArrayGetInt(archers, i);
        if (roomLives(archer)) {
            roomOrderOne(archer, cActionTypeMove, xsGetUnitPosition(archer) + roomAt(cStep * xsArrayGetInt(stToward, l), 0.0));
        }
    }
    xsArraySetInt(stOrders, l, xsArrayGetInt(stOrders, l) + 1);
}

// The ways B and C. Both shoot at the same moments, and only C walks in between.
void stLeadByShots(int l = 0, int now = 0) {
    int phase = xsArrayGetInt(stPhase, l);
    int way = xsArrayGetInt(stWay, l);
    int shotAt = xsArrayGetInt(stShotAt, l);
    if (phase == 0) {
        if (stShoot(l, true) > 0) {
            // The shot starts now, or when the bows are ready again.
            if (now < shotAt + cReload) {
                xsArraySetInt(stShotAt, l, shotAt + cReload);
            } else {
                xsArraySetInt(stShotAt, l, now);
            }
            xsArraySetInt(stPhase, l, 1);
        }
        return;
    }
    if (phase == 1) {
        if (now < shotAt + cWalkAfter) {
            return;
        }
        if (way == cWayStep) {
            if (stIsAtEnd(l)) {
                xsArraySetInt(stAtEnd, l, 1);
            }
            if ((xsArrayGetInt(stAtEnd, l) == 0) && (stEnemyDistance(l) < cClose)) {
                stStepBack(l);
            }
        }
        xsArraySetInt(stPhase, l, 2);
        return;
    }
    if (now >= shotAt + stShootAgain(way)) {
        xsArraySetInt(stPhase, l, 0);
        stLeadByShots(l, now);
    }
}

int stUnit(int l = 0, int u = 0) {
    if (u < cArchers) {
        return (xsArrayGetInt(xsArrayGetInt(stArchers, l), u));
    }
    return (xsArrayGetInt(xsArrayGetInt(stMen, l), u - cArchers));
}

// How many tiles a place is outside of a lane. 0 inside.
float stBeyond(int l = 0, vector place = vector(0.0, 0.0, 0.0)) {
    float x = xsVectorGetX(place);
    float y = xsVectorGetY(place) - (30.5 + 17.0 * l);
    float beyond = 0.0;
    if (y < 0.0) { y = 0.0 - y; }
    if (y - cHalfLane > beyond) { beyond = y - cHalfLane; }
    if (5.0 - x > beyond) { beyond = 5.0 - x; }
    if (x - 115.0 > beyond) { beyond = x - 115.0; }
    return (beyond);
}

// Notes for each unit when it first left its lane, for how long it was outside, and how far.
void stWatchLane(int l = 0, int now = 0) {
    int passed = now - xsArrayGetInt(stWatched, l);
    if (passed < cWatch) {
        return;
    }
    xsArraySetInt(stWatched, l, now);
    for (u = 0; < cMostUnits) {
        int unit = stUnit(l, u);
        if (roomLives(unit)) {
            int slot = l * cMostUnits + u;
            float beyond = stBeyond(l, xsGetUnitPosition(unit));
            if (beyond > 0.0) {
                if (xsArrayGetInt(stLeftAt, slot) < 0) {
                    xsArraySetInt(stLeftAt, slot, now - xsArrayGetInt(stBegan, l));
                }
                xsArraySetInt(stOutside, slot, xsArrayGetInt(stOutside, slot) + passed);
                if (beyond > xsArrayGetFloat(stFurthest, slot)) {
                    xsArraySetFloat(stFurthest, slot, beyond);
                }
            }
        }
    }
}

// One record "left" for each unit that was outside of its lane in this fight.
void stLeftRecords(int l = 0) {
    for (u = 0; < cMostUnits) {
        int slot = l * cMostUnits + u;
        if (xsArrayGetInt(stLeftAt, slot) >= 0) {
            int object = 4;
            if (u >= cArchers) { object = 75; }
            openRecord("left");
            recordInt(l); recordInt(xsArrayGetInt(stFight, l)); recordInt(object); recordInt(u);
            recordInt(xsArrayGetInt(stLeftAt, slot)); recordInt(xsArrayGetInt(stOutside, slot));
            recordFloat(xsArrayGetFloat(stFurthest, slot));
            closeRecord();
        }
    }
}

void stNoteDamage(int l = 0, int since = 0) {
    int enemies = xsArrayGetInt(stMen, l);
    float men = roomHitpoints(enemies);
    float before = xsArrayGetFloat(stHealthMen, l);
    float archers = roomHitpoints(xsArrayGetInt(stArchers, l));
    if (men < before - 0.001) {
        if (xsArrayGetInt(stFirstDamage, l) < 0) {
            xsArraySetInt(stFirstDamage, l, since);
        }
        int at = xsArrayGetInt(stEvents, l);
        if ((xsArrayGetInt(stFirstHit, l) < 0) && (at < cEvents)) {
            int slot = 3 * (l * cEvents + at);
            xsArraySetFloat(stNotes, slot, 0.0 + since);
            xsArraySetFloat(stNotes, slot + 1, before - men);
            xsArraySetFloat(stNotes, slot + 2, 0.0 + roomAlive(enemies));
        }
        if (xsArrayGetInt(stFirstHit, l) < 0) {
            xsArraySetInt(stEvents, l, at + 1);
        }
    }
    if ((archers < xsArrayGetFloat(stHealthArchers, l) - 0.001) && (xsArrayGetInt(stFirstHit, l) < 0)) {
        xsArraySetInt(stFirstHit, l, since);
    }
    xsArraySetFloat(stHealthMen, l, men);
    xsArraySetFloat(stHealthArchers, l, archers);
}

void stResult(int l = 0, int since = 0) {
    int events = xsArrayGetInt(stEvents, l);
    int noted = events;
    if (noted > cEvents) { noted = cEvents; }
    openRecord("fight");
    recordInt(l); recordInt(xsArrayGetInt(stFight, l)); recordInt(xsArrayGetInt(stWay, l)); recordInt(xsArrayGetInt(stSetting, l));
    recordInt(xsArrayGetInt(stSide, l)); recordInt(xsArrayGetInt(stToward, l)); recordInt(xsArrayGetInt(stCount, l));
    recordInt(roomAlive(xsArrayGetInt(stMen, l))); recordInt(roomAlive(xsArrayGetInt(stArchers, l))); recordInt(since);
    recordInt(xsArrayGetInt(stFirstDamage, l)); recordInt(xsArrayGetInt(stFirstHit, l)); recordInt(xsArrayGetInt(stAtEnd, l));
    recordInt(xsArrayGetInt(stOrders, l)); recordInt(events);
    recordFloats(3 * noted);
    for (i = 0; < 3 * noted) { xsWriteFloat(xsArrayGetFloat(stNotes, 3 * l * cEvents + i)); }
    closeRecord();
    stLeftRecords(l);
    xsArraySetInt(stOver, l, 1);
}

void stLead(int l = 0, int now = 0) {
    int since = now - xsArrayGetInt(stBegan, l);
    stNoteDamage(l, since);
    stWatchLane(l, now);
    if ((roomAlive(xsArrayGetInt(stMen, l)) == 0) || (roomAlive(xsArrayGetInt(stArchers, l)) == 0) || (since >= cLongest)) {
        stResult(l, since);
        return;
    }
    if (now - xsArrayGetInt(stLooked, l) >= 1000) {
        xsArraySetInt(stLooked, l, now);
        stLeadMen(l);
    }
    if (xsArrayGetInt(stWay, l) == cWayKeep) {
        stShoot(l, false);
    } else {
        stLeadByShots(l, now);
    }
}

rule stTick
    active
    highFrequency
{
    int now = xsGetWorldTime();
    if ((now < cFirstFight) || (stDone == 1)) {
        return;
    }
    if (stArchers < 0) {
        stSetup();
    }
    roomRun(now);
    int fight = (now - cFirstFight) / cNextFight;
    if (fight >= cFights) {
        stDone = 1;
        roomGapRecords();
        openRecord("done"); recordInt(cTrial); recordInt(cWalkAfter); recordInt(cShootAgain); recordInt(cChooseAgain); closeRecord();
        return;
    }
    for (l = 0; < cLanes) {
        if (xsArrayGetInt(stFight, l) != fight) {
            roomClear(xsArrayGetInt(stArchers, l));
            roomClear(xsArrayGetInt(stMen, l));
            stBegin(l, fight, now);
        } else if (xsArrayGetInt(stOver, l) == 0) {
            stLead(l, now);
        }
    }
}
