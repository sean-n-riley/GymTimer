# GymTimer

A gym timer display built on an ESP32 "Cheap Yellow Display" (CYD), in a 3D-printed box.

Status: placeholder. Firmware and case are still to be built.

## What it does

A configurable interval countdown timer, set up and run from the touch screen.

- **Total duration**: how long the whole workout lasts, for example 30 minutes.
- **Activity**: length of each activity period, for example 1 minute.
- **Rest**: length of each rest between activities, for example 20 seconds.
- **Step through**: set each value on screen, then press the green play button to start the countdown.
- **Buzzer**: sounds at the start of each activity period.
- **Memories**: two saved setups that can be stored and recalled, kept after power-off.

## Screen

- Current time of day, small, top left.
- Countdown timer, top right.
- Green play button to start.

## Hardware

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32 Cheap Yellow Display | ESP32 with a built-in TFT touch screen |
| 1 | Buzzer | Signals the start of each activity |
| 1 | USB cable | Data-capable for flashing |
| 1 | USB power supply | |
| 1 | 3D-printed box | Dimensions to follow |

## Layout

- `firmware/`: PlatformIO project
- `case/`: 3D-printed box
- `docs/`: photos and notes
