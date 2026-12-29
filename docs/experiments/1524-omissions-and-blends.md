# 1524. A nominee can remain when the source is missing

[1520](1520-version-opportunities.md), [capture](1522-nomination-replay.md).
Count confident recording names once per search across copies. A direct
error is any unplayed direct version neighbor of either deck. Other errors
include unverified relationships. Alongside counts searches with at least
one direct error and a correct name, among searches with a direct error.

| Index | Split | Searches | Correct | Direct | Other | Alongside | Blank |
|---|---|---:|---:|---:|---:|---:|---:|
| Present | Pilot | 12 | 16 | 6 | 0 | 6/6 | 0 |
| Present | Main | 144 | 168 | 70 | 40 | 40/40 | 3 |
| Absent | Pilot | 12 | 3 | 6 | 0 | 0/6 | 3 |
| Absent | Main | 144 | 36 | 85 | 40 | 10/55 | 54 |
| Copy | Pilot | 6 | 7 | 4 | 0 | 4/4 | 0 |
| Copy | Main | 66 | 75 | 56 | 5 | 26/26 | 2 |

The main split reproduces [1001](1001-version-results.md) before any
action. Its 211 direct errors cover nine unplayed recordings, nine
first-deck recordings and four families. With all files, all 98 direct
error lines across splits nominate the actual first file. Without its
recording, 96 of 113 still nominate something, including 30 copies of
the candidate. Only one selects a played recording, on the second deck.
With only the source file removed all 60 direct error lines nominate a
played recording. The exact source is unavailable. Copies of deck one
recover 62 of 72 plays across eight sources. No transfer is certified.

On the 18 version cues with only the designated unplayed file among
family members, it reaches possible or better 17 times and confidence
ten times. With only the played file, it reaches possible or better 18
times and confidence 17 times. Neither index condition yields any
alternate on any of the 26 cues. In the 32-file panel minus the played
cluster, seven of ten confident version candidates on the 18 cues
nominate something, including two copies of themselves.
