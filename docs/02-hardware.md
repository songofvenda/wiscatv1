# 2. Hardware overview

<p>
  <img src="images/final1.jpeg" width="30%" alt="The printed spine on the test base">
  <img src="images/spine-model-view.png" width="62%" alt="3D model view of the spine on the test base">
</p>

## The spine

A stack of disks that roll on each other. Each joint lets the stack tilt about one axis, and the axes alternate from joint to joint, so the whole stack can bend in any direction.

| Property | Value |
|---|---|
| Joints | 12 rolling joints, axes alternating |
| Cables | 4, in two opposing pairs |
| Centre | Hollow, for wiring |
| Material | Ordinary rigid 3D-printed plastic |

## The test base

The test base is a box that stands upright on the table with the spine on top. It holds:

- two Dynamixel motors, each with a printed pulley
- idler bearings that guide the cables
- the mount that the spine bolts onto

Each motor pulls one opposing pair of cables: turn it one way and one cable shortens while its partner pays out. This is the hardware that was shown at the final demonstration.

## Motors

| | |
|---|---|
| Type | Dynamixel XM430-W350, two of them, IDs 12 and 13 |
| Interface | U2D2, Protocol 2.0 |

The test base was driven directly from a laptop through the U2D2, with no on-board controller.

## The full robot (planned)

The full robot is the spine with a torso at each end: one torso carries the motors, the other carries the battery and electronics. It has not been built as hardware.

We simulated drops of this two-torso body. These frames are from one simulated drop:

![Frames from a simulated drop](images/sim-drop-frames.jpg)
