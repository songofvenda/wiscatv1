# WiSCat v1

A cat-inspired self-righting robot built around a cable-driven continuum spine.

A falling cat turns itself feet-down with no push from outside: it bends its spine, then moves the direction of that bend once around its body. WiSCat copies that move with a 12-joint spine pulled by four cables and two motors.

We built it as a team project at the Winter School on Soft and Continuum Robotics (WiSCr 2026), held at IIT Gandhinagar from 7 to 11 December 2026.

<p>
  <img src="docs/images/demo-table.jpg" width="62%" alt="The spine on its black test base at the demo table">
  <img src="docs/images/final1.jpeg" width="24%" alt="The printed spine standing on the test base">
</p>

## About this repository

This repository covers the idea, an overview of the hardware, the motor script and notes on how the design changed. It is work in progress.

## What exists

| Part | State |
|---|---|
| The righting idea (bend, then sweep) | Written up, see [docs/01-concept.md](docs/01-concept.md) |
| Rolling-disk spine, 12 joints, 4 cables | Printed and assembled |
| Test base with two Dynamixel XM430-W350 motors | Built. The spine bends when the motors pull the cables |
| Motor script | Written and run on the hardware, see [control/](control/) |
| Early body parts | Two part files, see [hardware/](hardware/) |
| Drop simulation | Frames from one simulated drop are in [docs/02-hardware.md](docs/02-hardware.md) |
| Free-fall test on hardware | Not done |

## Repository map

| Folder | What is in it |
|---|---|
| [docs/](docs/) | The written documentation and photos |
| [control/](control/) | Python script that drives the two real motors |
| [hardware/](hardware/) | Two 3D part files from the early body design |

## Documentation

1. [The idea: how a cat turns, and why two degrees of freedom](docs/01-concept.md)
2. [Hardware overview: spine, test base, motors](docs/02-hardware.md)
3. [Motor control: the motor script](docs/03-motor-control.md)
4. [Design notes: what we tried and dropped](docs/04-design-notes.md)
5. [Status and next steps](docs/05-status-and-next-steps.md)

## Quick start

Python 3.10 or newer, two Dynamixel motors (IDs 12 and 13) and a U2D2.

```
pip install -r requirements.txt
cd control
python two_motor_sync.py
```

## Team and credits

Team: Vidya Kathare, Spandan Satpathy and Hari Vignesh.

Mentors: Parth Joshi, Sarvesh Patki and Madhu Vadali.

Built at WiSCr 2026, IIT Gandhinagar.

This work builds on:

- T. R. Kane and M. P. Scher, "A dynamical explanation of the falling cat phenomenon", 1969. The two-body bend-and-sweep model.
- MuJoCo (physics) and the DYNAMIXEL SDK (motors).

## Rights

Copyright © 2026 Vidya Kathare, Spandan Satpathy and Hari Vignesh. All rights reserved. See [NOTICE.md](NOTICE.md).
