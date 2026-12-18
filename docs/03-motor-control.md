# 3. Motor control

`control/two_motor_sync.py` is the motor script. It moves both motors together: +60°, then −60°, then back to where they started. Angles are relative to each motor's starting position.

## Setup

| | |
|---|---|
| Motors | 2 × Dynamixel XM430-W350, IDs 12 and 13 |
| Adapter | U2D2 |
| Protocol | 2.0 |

```
pip install dynamixel-sdk
cd control
python two_motor_sync.py
```

Set the port and baud rate at the top of the script to match your setup.

## Safety

- Start with the cables slack and small angles.
- Limit the motor current or PWM in Dynamixel Wizard before the first run. These motors can pull far harder than the printed parts should see.
- Keep a hand near the power switch.

## Status

We ran this script on the hardware.
