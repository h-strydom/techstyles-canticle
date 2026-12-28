// Crucible: tells the app how the battle goes and who won, in the file <name of the scenario>.xsdat.
// Every value is a little-endian int32: magic, version, mark, game second, player 1 in the game, player 2 in the
// game, winner, player 1 defeated, player 2 defeated. The file is written anew each time, so it stays small.
// The last two come from triggers of the scenario with the condition "player defeated", in variables 0 and 1.
// The winner alone says nothing: until somebody has won, the game names who leads.
const int cMark = 0;  // the number of this battle. The app fills it in.

int crucibleSecond = -1;
int crucibleIn = 0;
int crucibleEndWrites = 0;
int crucibleDefeats = 0;

void crucibleWrite(int in1 = 0, int in2 = 0) {
    xsCreateFile(false);
    xsWriteInt(7341);
    xsWriteInt(3);
    xsWriteInt(cMark);
    xsWriteInt(crucibleSecond);
    xsWriteInt(in1);
    xsWriteInt(in2);
    xsWriteInt(xsGetVictoryPlayer());
    xsWriteInt(xsTriggerVariable(0));
    xsWriteInt(xsTriggerVariable(1));
    xsCloseFile();
}

rule crucibleReport
    active
    highFrequency
{
    int in1 = 0;
    if (xsGetPlayerInGame(1) == true) {
        in1 = 1;
    }
    int in2 = 0;
    if (xsGetPlayerInGame(2) == true) {
        in2 = 1;
    }
    int in = in1 + 2 * in2;
    if (in > 0) {
        int now = xsGetGameTime();
        int defeats = xsTriggerVariable(0) + 2 * xsTriggerVariable(1);
        crucibleEndWrites = 0;
        if ((now != crucibleSecond) || (in != crucibleIn) || (defeats != crucibleDefeats)) {
            crucibleSecond = now;
            crucibleIn = in;
            crucibleDefeats = defeats;
            crucibleWrite(in1, in2);
        }
    } else {
        // When the match ends, both read as out, and the game time may read 0: the last second is kept. It stays -1
        // when the match was over before the game was seen running. A trigger may set its variable a tick later, so
        // the end is written in each tick that still comes.
        if (crucibleEndWrites < 10) {
            crucibleWrite(0, 0);
            crucibleEndWrites = crucibleEndWrites + 1;
        }
    }
}
