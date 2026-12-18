#!/usr/bin/env python3

"""
Synchronized motion control for two DYNAMIXEL XM430-W350-T motors.

Motor IDs: 12 and 13
Interface: U2D2
Protocol: 2.0

Motion sequence for BOTH motors:
    Original position
        |
        v
    +60 degrees
        |
        v
    -60 degrees
        |
        v
    Original position

Both motors receive goal positions using GroupSyncWrite.

Angles are relative to each motor's own starting position.
"""

import sys
import time
import argparse

from dynamixel_sdk import (
    PortHandler,
    PacketHandler,
    GroupSyncWrite,
    COMM_SUCCESS
)


# ============================================================
# USER CONFIGURATION
# ============================================================

PORT = "/dev/ttyUSB0"
BAUDRATE = 2000000

MOTOR_IDS = [12, 13]

# Motion amplitude
ANGLE_DEG = 60.0

# Motor movement parameters
SPEED_RPM = 10.0
ACCEL_DEG_S2 = 300.0

# Pause at each target
PAUSE_AT_TARGET = 0.5

# Communication and monitoring
CONTROL_PERIOD = 0.02
POSITION_TOLERANCE_DEG = 0.8
VELOCITY_TOLERANCE_RPM = 0.5
MOVE_TIMEOUT_MARGIN = 5.0

# XM430 conversion factors
TICKS_PER_REV = 4096
DEG_PER_TICK = 360.0 / TICKS_PER_REV

RPM_PER_UNIT = 0.229
ACCEL_DEG_S2_PER_UNIT = 21.4577

# Extended position mode limits
EXT_MIN = -1048575
EXT_MAX = 1048575

# ============================================================
# XM430 CONTROL TABLE
# ============================================================

ADDR_OPERATING_MODE = 11
ADDR_VELOCITY_LIMIT = 44
ADDR_TORQUE_ENABLE = 64

ADDR_PROFILE_ACCELERATION = 108
ADDR_PROFILE_VELOCITY = 112

ADDR_GOAL_POSITION = 116

ADDR_PRESENT_VELOCITY = 128
ADDR_PRESENT_POSITION = 132

EXTENDED_POSITION_MODE = 4


# ============================================================
# DYNAMIXEL INITIALIZATION
# ============================================================

port = PortHandler(PORT)
packet = PacketHandler(2.0)


def check_result(comm_result, error, operation):

    if comm_result != COMM_SUCCESS:
        raise RuntimeError(
            f"{operation}: {packet.getTxRxResult(comm_result)}"
        )

    if error != 0:
        raise RuntimeError(
            f"{operation}: {packet.getRxPacketError(error)}"
        )


def ping_motor(motor_id):

    model, comm_result, error = packet.ping(
        port, motor_id
    )

    check_result(
        comm_result,
        error,
        f"Ping motor {motor_id}"
    )

    print(f"Motor ID {motor_id} detected. Model number: {model}")


def write1(motor_id, address, value):

    comm_result, error = packet.write1ByteTxRx(
        port,
        motor_id,
        address,
        value
    )

    check_result(
        comm_result,
        error,
        f"Write 1 byte to motor {motor_id}, address {address}"
    )


def write4(motor_id, address, value):

    comm_result, error = packet.write4ByteTxRx(
        port,
        motor_id,
        address,
        value & 0xFFFFFFFF
    )

    check_result(
        comm_result,
        error,
        f"Write 4 bytes to motor {motor_id}, address {address}"
    )


def read1(motor_id, address):

    value, comm_result, error = packet.read1ByteTxRx(
        port,
        motor_id,
        address
    )

    check_result(
        comm_result,
        error,
        f"Read motor {motor_id}, address {address}"
    )

    return value


def read4(motor_id, address):

    value, comm_result, error = packet.read4ByteTxRx(
        port,
        motor_id,
        address
    )

    check_result(
        comm_result,
        error,
        f"Read motor {motor_id}, address {address}"
    )

    return value


def read_signed4(motor_id, address):

    value = read4(motor_id, address)

    if value >= 0x80000000:
        value -= 0x100000000

    return value


# ============================================================
# MOTOR POSITION AND VELOCITY
# ============================================================

def get_position_ticks(motor_id):

    return read_signed4(
        motor_id,
        ADDR_PRESENT_POSITION
    )


def get_velocity_rpm(motor_id):

    velocity_unit = read_signed4(
        motor_id,
        ADDR_PRESENT_VELOCITY
    )

    return velocity_unit * RPM_PER_UNIT


def ticks_to_degrees(ticks):

    return ticks * DEG_PER_TICK


def degrees_to_ticks(degrees):

    return int(round(degrees / DEG_PER_TICK))


# ============================================================
# MOTOR CONFIGURATION
# ============================================================

def configure_motor(motor_id, speed_rpm, acceleration):

    print(f"\nConfiguring motor ID {motor_id}")

    ping_motor(motor_id)

    # Torque must be disabled before changing operating mode.
    write1(motor_id, ADDR_TORQUE_ENABLE, 0)

    current_mode = read1(
        motor_id,
        ADDR_OPERATING_MODE
    )

    if current_mode != EXTENDED_POSITION_MODE:

        print("Switching to Extended Position Control Mode...")

        write1(
            motor_id,
            ADDR_OPERATING_MODE,
            EXTENDED_POSITION_MODE
        )

        comm_result, error = packet.reboot(
            port,
            motor_id
        )

        check_result(
            comm_result,
            error,
            f"Reboot motor {motor_id}"
        )

        time.sleep(1.5)

        ping_motor(motor_id)

    # Read motor velocity limit.
    velocity_limit = read4(
        motor_id,
        ADDR_VELOCITY_LIMIT
    )

    requested_velocity_unit = max(
        1,
        int(round(speed_rpm / RPM_PER_UNIT))
    )

    velocity_unit = min(
        requested_velocity_unit,
        velocity_limit
    )

    actual_speed = velocity_unit * RPM_PER_UNIT

    acceleration_unit = max(
        1,
        int(round(acceleration / ACCEL_DEG_S2_PER_UNIT))
    )

    # Configure motion profile.
    write4(
        motor_id,
        ADDR_PROFILE_ACCELERATION,
        acceleration_unit
    )

    write4(
        motor_id,
        ADDR_PROFILE_VELOCITY,
        velocity_unit
    )

    print(f"Velocity: {actual_speed:.2f} RPM")
    print(
        f"Acceleration: "
        f"{acceleration_unit * ACCEL_DEG_S2_PER_UNIT:.1f} deg/s^2"
    )


# ============================================================
# SYNCHRONIZED POSITION COMMAND
# ============================================================



def send_synchronized_positions(goals):

    group_sync_write.clearParam()

    for motor_id, goal in goals.items():

        value = goal & 0xFFFFFFFF

        param = [
            value & 0xFF,
            (value >> 8) & 0xFF,
            (value >> 16) & 0xFF,
            (value >> 24) & 0xFF
        ]

        if not group_sync_write.addParam(
            motor_id,
            param
        ):
            raise RuntimeError(
                f"Could not add motor {motor_id} to SyncWrite"
            )

    comm_result = group_sync_write.txPacket()

    if comm_result != COMM_SUCCESS:
        raise RuntimeError(
            packet.getTxRxResult(comm_result)
        )


# ============================================================
# MOVE TIME ESTIMATION
# ============================================================

def estimate_move_time(distance_deg, speed_rpm, acceleration):

    distance = abs(distance_deg)
    max_velocity = speed_rpm * 6.0

    if distance == 0:
        return 0.1

    if acceleration <= 0:
        return distance / max_velocity

    if distance >= (max_velocity ** 2) / acceleration:

        return (
            distance / max_velocity
            + max_velocity / acceleration
        )

    peak_velocity = (distance * acceleration) ** 0.5

    return 2.0 * peak_velocity / acceleration


# ============================================================
# WAIT UNTIL BOTH MOTORS REACH THEIR TARGETS
# ============================================================

def wait_until_reached(goals, timeout):

    start_time = time.monotonic()

    tolerance_ticks = max(
        3,
        degrees_to_ticks(POSITION_TOLERANCE_DEG)
    )

    while True:

        all_reached = True

        for motor_id, goal in goals.items():

            position = get_position_ticks(motor_id)
            velocity = get_velocity_rpm(motor_id)

            position_error = abs(goal - position)

            if (
                position_error > tolerance_ticks
                or abs(velocity) > VELOCITY_TOLERANCE_RPM
            ):

                all_reached = False

        if all_reached:
            return

        if time.monotonic() - start_time > timeout:

            raise TimeoutError(
                "Motors did not reach the target within the expected time."
            )

        time.sleep(CONTROL_PERIOD)


# ============================================================
# SYNCHRONIZED MOVEMENT
# ============================================================

def move_both(goals, label, speed_rpm, acceleration):

    print(f"\n{label}")

    current_positions = {
        motor_id: get_position_ticks(motor_id)
        for motor_id in MOTOR_IDS
    }

    distances = [
        abs(goals[motor_id] - current_positions[motor_id])
        * DEG_PER_TICK
        for motor_id in MOTOR_IDS
    ]

    longest_distance = max(distances)

    expected_time = estimate_move_time(
        longest_distance,
        speed_rpm,
        acceleration
    )

    timeout = expected_time * 2.0 + MOVE_TIMEOUT_MARGIN

    # Both goals are transmitted in one SyncWrite packet.
    send_synchronized_positions(goals)

    wait_until_reached(
        goals,
        timeout
    )

    for motor_id in MOTOR_IDS:

        actual_position = get_position_ticks(motor_id)

        print(
            f"Motor {motor_id}: "
            f"{ticks_to_degrees(actual_position):.2f} deg"
        )

    print("Both motors reached their targets.")


# ============================================================
# MAIN MOTION SEQUENCE
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Synchronized two XM430 motor motion"
    )

    parser.add_argument(
        "--port",
        default=PORT
    )

    parser.add_argument(
        "--baud",
        type=int,
        default=BAUDRATE
    )

    parser.add_argument(
        "--speed",
        type=float,
        default=SPEED_RPM
    )

    parser.add_argument(
        "--accel",
        type=float,
        default=ACCEL_DEG_S2
    )

    parser.add_argument(
        "--angle",
        type=float,
        default=ANGLE_DEG
    )

    parser.add_argument(
        "--pause",
        type=float,
        default=PAUSE_AT_TARGET
    )

    parser.add_argument(
        "--cycles",
        type=int,
        default=1
    )

    args = parser.parse_args()

    if args.speed <= 0:
        sys.exit("Speed must be greater than zero.")

    if args.accel <= 0:
        sys.exit("Acceleration must be greater than zero.")

    if args.angle <= 0 or args.angle > 180:
        sys.exit("Angle must be greater than 0 and no greater than 180.")

    if args.cycles < 1:
        sys.exit("Cycles must be at least 1.")

    global port, group_sync_write

    port = PortHandler(args.port)

    print("\n========================================")
    print(" TWO XM430 SYNCHRONIZED MOTION CONTROL")
    print("========================================")

    print(f"Port: {args.port}")
    print(f"Baud rate: {args.baud}")
    print(f"Motor IDs: {MOTOR_IDS}")
    print(f"Motion amplitude: {args.angle} degrees")
    print(f"Speed: {args.speed} RPM")
    print(f"Acceleration: {args.accel} deg/s^2")

    if not port.openPort():
        sys.exit(f"Could not open {args.port}")

    if not port.setBaudRate(args.baud):
        port.closePort()
        sys.exit(f"Could not set baud rate to {args.baud}")
    # Initialize SyncWrite using the newly opened port
    group_sync_write = GroupSyncWrite(
        port,
        packet,
        ADDR_GOAL_POSITION,
        4
    )

    print("Synchronized communication initialized.")

    try:

        # ----------------------------------------------------
        # 1. Configure both motors
        # ----------------------------------------------------

        for motor_id in MOTOR_IDS:

            configure_motor(
                motor_id,
                args.speed,
                args.accel
            )

        # ----------------------------------------------------
        # 2. Read original positions
        # ----------------------------------------------------

        start_positions = {}

        print("\nOriginal motor positions:")

        for motor_id in MOTOR_IDS:

            position = get_position_ticks(motor_id)

            start_positions[motor_id] = position

            print(
                f"Motor {motor_id}: "
                f"{ticks_to_degrees(position):.2f} deg"
            )

        # ----------------------------------------------------
        # 3. Calculate relative targets
        # ----------------------------------------------------

        offset_ticks = degrees_to_ticks(args.angle)

        target_positive = {}
        target_negative = {}
        target_original = {}

        for motor_id in MOTOR_IDS:

            start = start_positions[motor_id]

            target_positive[motor_id] = (
                start + offset_ticks
            )

            target_negative[motor_id] = (
                start - offset_ticks
            )

            target_original[motor_id] = start

            if not (
                EXT_MIN <= target_positive[motor_id] <= EXT_MAX
                and EXT_MIN <= target_negative[motor_id] <= EXT_MAX
            ):

                raise ValueError(
                    f"Motor {motor_id}: target exceeds Extended Position limits."
                )

        # ----------------------------------------------------
        # 4. Set initial position goals before enabling torque
        # ----------------------------------------------------

        send_synchronized_positions(
            target_original
        )

        for motor_id in MOTOR_IDS:

            write1(
                motor_id,
                ADDR_TORQUE_ENABLE,
                1
            )

        print("\nBoth motors are torque enabled.")

        input(
            "\nCheck the mechanical setup and ensure both motors "
            "can move freely. Press ENTER to start, or Ctrl+C to abort..."
        )

        # ----------------------------------------------------
        # 5. Execute motion sequence
        # ----------------------------------------------------

        for cycle in range(1, args.cycles + 1):

            print("\n========================================")
            print(f" CYCLE {cycle}/{args.cycles}")
            print("========================================")

            # Move both motors +60 degrees.
            move_both(
                target_positive,
                "STEP 1: Moving both motors to +60 degrees",
                args.speed,
                args.accel
            )

            time.sleep(args.pause)

            # Reverse and move both motors to -60 degrees.
            move_both(
                target_negative,
                "STEP 2: Moving both motors to -60 degrees",
                args.speed,
                args.accel
            )

            time.sleep(args.pause)

            # Return both motors to their original positions.
            move_both(
                target_original,
                "STEP 3: Returning both motors to original positions",
                args.speed,
                args.accel
            )

            print(f"\nCycle {cycle} completed.")

            if cycle < args.cycles:
                time.sleep(args.pause)

        print("\n========================================")
        print(" MOTION SEQUENCE COMPLETED")
        print(" Both motors returned to their starting positions.")
        print("========================================")

    except KeyboardInterrupt:

        print("\nMotion interrupted by user.")

    except Exception as error:

        print(f"\nERROR: {error}")

    finally:

        print("\nDisabling motor torque...")

        for motor_id in MOTOR_IDS:

            try:
                write1(
                    motor_id,
                    ADDR_TORQUE_ENABLE,
                    0
                )
            except Exception:
                pass

        group_sync_write.clearParam()
        port.closePort()

        print("Communication closed.")


if __name__ == "__main__":
    main()
