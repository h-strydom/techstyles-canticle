# F-0001: Two programs of the checks, basedpyright and deptry, do not run when they are installed on a Windows network drive

- Status: current
- Confidence: very-low
- Game: none

## Evidence

Tried once on 2026-12-24, on one Windows PC with the repository on a NAS:

- basedpyright 1.40.3 stopped. Its Node could not open the network path: `EISDIR lstat UNC`.
- deptry 0.25.1 stopped. Windows did not load its library: `DLL load failed: The parameter is incorrect`.
- 176 of 184 tests of the checks passed. All 8 failures came from deptry.
- With the repository on the PC's own disk, everything passed.

We moved the owner's copy to the PC for this reason: [decision 0008](../../standards/decisions/0008-owners-copy-is-on-the-pc.md).

## Limits

One PC, one NAS and these versions. Other programs that use Node or load a library may fail too, but that was not tried.

## Rechecks
