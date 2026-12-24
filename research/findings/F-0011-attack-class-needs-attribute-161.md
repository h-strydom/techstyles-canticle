# F-0011: A trigger can give a unit an attack class that it lacks only after Modify Object Attribute has set Add Attack Type (161) to that class

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Tested on 2026-11-09 against buildings (class 11):

- An Axeman with 161 set to 11 and then an attack of 50 destroyed a House in about 15 s. With the attack alone it took about 80 s.
- Four other ways on a tower failed. A script read the class as -1 each time.

Source: fact 35 and 36 in `engine-facts.md` of the old mission editor (SHA-256 `5f8a524fd022c3215fe83b4a8c82bf9b915e0da3d432f81db9d6348817eeea20`), [sorted here](../old-findings.md#attack-classes). Fact 36 says that triggers cannot do it at all. It was written before this test.

## Limits

One unit and one class for the way that works. The build follows from the date: [builds](../old-findings.md#builds).

## Rechecks
