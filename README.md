# GymTimer

A gym timer display built on an ESP32 "Cheap Yellow Display" (CYD), in a 3D-printed box.

Status: placeholder. Firmware and case are still to be built.

## What it does

A clock that doubles as a configurable interval countdown timer, run from the touch screen.

### Clock mode

When no timer is in use, the screen shows the current time as `HH:mm.ss`.

### Timer settings

- **Duration**: how long the whole workout lasts, for example 30 minutes.
- **Interval**: length of each activity period, for example 1 minute.
- **Rest**: length of each rest between intervals, for example 20 seconds.

### Running a timer

1. Tap the grey cog in the bottom right.
2. Pick one of the three saved timers, the last timer, or start a new one. The last timer is the most recent timer started without being saved to a memory.
3. For a new timer, step through duration, interval and rest. Saving it to one of the three memories is optional.
4. Press the green play button to start the countdown.

When the timer has a rest period, the buzzer signals the start of each interval with two short blasts, then one long blast three times the length of a short one. The interval starts with the long blast.

Saved timers are kept after power-off.

## Screen

| Position | Clock mode | Timer mode |
|---|---|---|
| Main area | Current time, `HH:mm.ss` | Countdown and settings |
| Top left | Hidden | Current time, small |
| Top right | | Countdown timer |
| Bottom right | Grey cog | Grey cog |

## Hardware

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32 Cheap Yellow Display, 3.5" | ESP32 with a built-in 480x320 TFT touch screen |
| 1 | Buzzer | Signals the start of each interval |
| 1 | USB cable | Data-capable for flashing |
| 1 | USB power supply | |
| 1 | 3D-printed box | Dimensions to follow |

## Layout

- `mock/`: browser mock of the screen, open `mock/index.html`
- `firmware/`: PlatformIO project
- `case/`: 3D-printed box
- `docs/`: photos and notes
