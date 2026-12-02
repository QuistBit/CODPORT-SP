# OPT R57B15 — keep prediction live during the CoD pregame fade

Base commit `01a33c7219072f0935b8ea8152021f6bb8aa00dc`.

## Reproduction

The paired R241 capture on Pathfinder joined 998 gameplay frames by QPC,
CGAME call enclosure, game time and stereo view. During the first three
seconds of world drawing, present intervals had a median of 10.98 ms,
p95 of 12.89 ms and maximum of 19.96 ms. Predicted command time advanced
in steps of 1 to 43 ms while motion was visible. At similar horizontal
speeds, successive position changes could run from 0.19 to 7.42 game
units as prediction fell behind input and a new snapshot caught it up.
The largest raw-to-predicted command gap was 42 ms. About three seconds
in, predicted command time aligned with the current command and the steps
settled to 9–13 ms through the next five seconds. The initial server
interval had a single 11.22 ms peak at the first joined world frame.

The pregame Start command starts a 3,000 ms visual fade when no original
script HUD owns the fade. The prediction loop treated any nonzero fade
alpha as an input lock. It cleared movement and action buttons, substituted
the previous look angles and capped each replayed command to a 1 ms step.
The resulting changes to predicted position persisted while the already
visible player could move on the server.

## Change and checks

Mark only the local CoD single-player pregame fade as eligible to leave
input live. Retain the previous gate while the local server is reloading,
rendering is disabled or a scripted camera is active. Ordinary fades
replace the marker and CGAME clears it on map restart. The original HUD
fade, duration, draw path, server events and authoritative movement paths
are untouched.

GCC compiled all four affected CGAME translation units at O2 using their
Windows build header revisions and feature defines adapted for the Linux
compiler. A focused harness using the actual command setup, fade and
prediction guard checked 256 combinations and 256 replacement fades
at O2 and under UBSan. The normal Windows builder requires an x86 MSVC
environment. A Windows DLL link and post-change gameplay were unavailable.

Next check the same initial window on a matching Windows build. Compare
snapshot and command time, early movement and camera motion together with
present cadence, then verify a load from save and a campaign transition.
The server startup tick remains a separate measurement.
