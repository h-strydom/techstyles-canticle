// Crucible: tells the app how the battle goes and who won, in the file <name of the scenario>.xsdat.
// Every value is a little-endian int32: magic, version, mark, game second, player 1 in the game, player 2 in the
// game, winner. The file is written anew each time, so it stays small.
const int cMark = 0;  // the number of this battle. The app fills it in.

int crucibleSecond = -1;
int crucibleIn = 0;
int crucibleEndWrites = 0;

void crucibleWrite(int in1 = 0, int in2 = 0) {
    xsCreateFile(false);
    xsWriteInt(7341);
    xsWriteInt(2);
    xsWriteInt(cMark);
    xsWriteInt(crucibleSecond);
    xsWriteInt(in1);
    xsWriteInt(in2);
    xsWriteInt(xsGetVictoryPlayer());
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
        if ((now != crucibleSecond) || (in != crucibleIn)) {
            crucibleSecond = now;
            crucibleIn = in;
            crucibleWrite(in1, in2);
        }
    } else {
        // When the match ends, both read as out, and the game time may read 0: the last second is kept. An end
        // counts only after the game was seen running. The winner is written again in each tick that still comes.
        if ((crucibleIn > 0) && (crucibleEndWrites < 10)) {
            crucibleWrite(0, 0);
            crucibleEndWrites = crucibleEndWrites + 1;
        }
    }
}
