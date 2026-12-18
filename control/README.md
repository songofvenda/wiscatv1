# control

Python script that drives the two real Dynamixel motors (IDs 12 and 13) through a U2D2.

| Script | What it does |
|---|---|
| `two_motor_sync.py` | Script: both motors +60°, −60°, back |

```
pip install dynamixel-sdk
python two_motor_sync.py
```

Testing status: we ran `two_motor_sync.py` on the hardware. Start with small angles.

Guide: [docs/03-motor-control.md](../docs/03-motor-control.md)
