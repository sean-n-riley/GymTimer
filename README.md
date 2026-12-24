# GymTimer

**A bedside-clock style interval timer for the gym, built on a 3.5" ESP32 Cheap Yellow Display.**

GymTimer sits on the wall or a shelf as a big red digital clock. Tap the cog, pick a workout, press play, and it counts you through every work and rest period with a buzzer to call the start of each round.

<p align="center">
  <img src="docs/build/01-clock.jpeg" alt="The finished GymTimer showing the clock" width="600">
</p>

> **Status:** built. The firmware runs on the display, and the printed case holds the display, battery, speaker, power switch and stylus. See [The finished build](#the-finished-build).

## Contents

- [The finished build](#the-finished-build)
- [At a glance](#at-a-glance)
- [Screens](#screens)
- [How a workout runs](#how-a-workout-runs)
- [Memories and the last timer](#memories-and-the-last-timer)
- [Look and feel](#look-and-feel)
- [Trying the mock](#trying-the-mock)
- [Hardware](#hardware)
- [Case](#case)
- [Repository layout](#repository-layout)

## The finished build

<table>
  <tr>
    <td align="center" colspan="2">
      <img src="docs/build/01-clock.jpeg" alt="Front, showing the clock" width="600"><br>
      <b>Front</b><br>
      <sub>The clock screen, with the battery level top left. Only the screen shows through the cover.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/build/02-usb-and-switch.jpeg" alt="USB-C port and power switch" width="300"><br>
      <b>USB-C end</b><br>
      <sub>The USB-C port for charging and flashing, with the power switch beside it.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/build/03-back.jpeg" alt="Back of the case" width="300"><br>
      <b>Back</b><br>
      <sub>The speaker grille, and the stylus head in its slot at the end.</sub>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/build/04-inside.jpeg" alt="Inside the tray and the display in its cover" width="300"><br>
      <b>Inside</b><br>
      <sub>The battery and switch in the tray, the stylus bore along the side, and the display sitting in the cover.</sub>
    </td>
    <td align="center">
      <img src="docs/build/05-inside-2.jpeg" alt="Tray, display, inserts and screws" width="300"><br>
      <b>Parts</b><br>
      <sub>The tray with the battery, the display in the cover, the heat-set inserts and the four M3 screws.</sub>
    </td>
  </tr>
</table>

## At a glance

- **Clock first.** When no workout is running, the whole screen is a red seven-segment clock showing `HH:mm.ss`, with the day and date above it.
- **Interval timer.** Set a total duration, a work interval and a rest period. GymTimer works out the rounds and counts down each one.
- **Touch control.** Everything is set from the touch screen with large buttons that work with sweaty fingers.
- **Three memories.** Save your favourite workouts to M1, M2 or M3 and recall them in two taps.
- **Last timer.** The most recent unsaved workout is remembered, so you can repeat it without setting it up again.
- **Buzzer.** Two short blasts and one long blast call the start of every work interval.
- **Pause and stop.** Pause for a break and carry on where you left off, or stop and go back to the clock.

## Screens

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/01-clock.png" alt="Clock" width="360"><br>
      <b>Clock</b><br>
      <sub>The resting screen. Big red <code>HH:mm.ss</code> with the day and date. The grey cog opens the menu.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/02-menu.png" alt="Menu" width="360"><br>
      <b>Menu</b><br>
      <sub>Three memories, the last timer and New timer. Each entry shows its duration, interval and rest. Empty slots are greyed out.</sub>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/screenshots/03-setup.png" alt="Setting up a timer" width="360"><br>
      <b>Set up</b><br>
      <sub>Three steps: duration, interval and rest. Tap or hold <b>−</b> and <b>+</b> to change the value, then Next.</sub>
    </td>
    <td align="center">
      <img src="docs/screenshots/04-summary.png" alt="Summary" width="360"><br>
      <b>Summary</b><br>
      <sub>Review the workout and the number of rounds, save it to a memory, edit it, clear the memory, or press play.</sub>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/screenshots/05-work.png" alt="Work interval" width="360"><br>
      <b>Work</b><br>
      <sub>The work countdown in red, with the round number. Total time left is in green at the top right.</sub>
    </td>
    <td align="center">
      <img src="docs/screenshots/06-rest.png" alt="Rest period" width="360"><br>
      <b>Rest</b><br>
      <sub>The rest countdown in green. The buzzer starts the next round as it reaches zero.</sub>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/screenshots/07-paused.png" alt="Paused" width="360"><br>
      <b>Paused</b><br>
      <sub>Everything stops. The pause button turns into play to carry on. Stop ends the workout.</sub>
    </td>
    <td align="center">
      <img src="docs/screenshots/08-done.png" alt="Done" width="360"><br>
      <b>Done</b><br>
      <sub>Shown for five seconds when the workout ends, then back to the clock. Tap to return sooner.</sub>
    </td>
  </tr>
</table>

## How a workout runs

### Setting up

1. Tap the **cog** on the clock screen.
2. Choose a **memory**, the **last timer**, or **New timer**.
3. For a new timer, step through the three settings:

   | Setting | What it is | Range | Step |
   |---|---|---|---|
   | Duration | Length of the whole workout | 1 to 999 minutes | 1 minute |
   | Interval | Length of each work period | 5 seconds to 99 minutes | 5 seconds |
   | Rest | Length of each rest between work periods | 0 to 99 minutes | 5 seconds |

   Hold **−** or **+** to change the value quickly.
4. Check the **summary**. It shows the settings and the number of rounds the duration allows.
5. Press the green **play** button.

### Counting down

Each round is one work interval followed by one rest. For example, 30 minutes of 1:00 work and 0:20 rest gives 23 rounds. The workout always stops at the set duration, so the last round may be cut short.

While the timer runs, the screen shows:

| Where | What |
|---|---|
| Centre | Time left in the current period: **red** during work, **green** during rest |
| Above the countdown | `WORK` or `REST` (or `PAUSED`) |
| Below the countdown | The current round and the total, for example `Round 3/23` |
| Top left | The time of day |
| Top centre | The day and date |
| Top right | Total time left in the workout, in green |
| Bottom right | Pause and stop buttons |

### The buzzer

When the workout has a rest period, the buzzer calls the start of every work interval with **two short blasts and one long blast** three times as long. The short blasts come in the last two seconds of the rest, and the work interval starts on the long blast. The first interval starts with the long blast when you press play.

### Pause and stop

- **Pause** freezes the countdown and shows `PAUSED`. Press play to carry on from the same point.
- **Stop** ends the workout and goes straight back to the clock.

## Memories and the last timer

- **Memories M1, M2 and M3.** On the summary screen, tap M1, M2 or M3 to save the current workout there. The button of the memory in use is highlighted in green.
- **Clear.** When a workout was opened from a memory, the red **Clear** button next to Edit deletes that memory.
- **Last timer.** Every time you start a workout that is not from a memory, it becomes the last timer. It appears under Memory 3 in the menu, ready to run again.
- Memories and the last timer are kept after power-off.

Until a workout is chosen, the green total in the top right shows `00:00`.

## Look and feel

The display is styled after an old digital bedside clock.

| Element | Style |
|---|---|
| Time, countdowns, settings and round numbers | Seven-segment digits, only the lit segments drawn |
| Clock and work countdown | Red |
| Rest countdown and total time left | Bright green |
| Day, date and labels | Plain white or grey text |
| Summary values | Right-aligned so the digits line up (`000:00` for duration, `00:00` for interval and rest) |
| Buttons | Dark grey; stop, pause and play in muted red, amber and green while running |

## Trying the mock

The mock is a single HTML file with no dependencies that behaves like the real screen at 480x320.

- **Online:** https://raw.githack.com/sean-n-riley/GymTimer/main/mock/index.html
- **Locally:** open `mock/index.html` in any browser.

The controls above the screen let you:

- scale the screen up
- speed time up (10x or 60x) to watch a whole workout quickly
- turn the buzzer sound on or off
- clear the saved memories

Memories are stored in the browser, so they survive a page reload.

## Hardware

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32 Cheap Yellow Display, 3.5" | ESP32-32E with a built-in 480x320 TFT resistive touch screen |
| 1 | LiPo battery, 3.7 V 3000 mAh (11.1 Wh) | MakerFocus, plugs into the display's BAT connector (charged on board from USB-C) |
| 1 | Buzzer | Signals the start of each interval |
| 1 | USB-C cable | Data-capable for flashing |
| 1 | USB power supply | Charges the battery |
| 1 | 3D-printed case | Cover, tray and stand, see [Case](#case) |

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/parts/esp32-cyd.jpeg" alt="ESP32 Cheap Yellow Display" width="360"><br>
      <b>ESP32 Cheap Yellow Display, 3.5"</b>
    </td>
    <td align="center" width="50%">
      <img src="docs/parts/battery.jpeg" alt="LiPo battery" width="360"><br>
      <b>LiPo battery, 3.7 V 3000 mAh</b>
    </td>
  </tr>
</table>

## Case

Two printed parts and four screws. The screws go through the cover and the display's own mounting holes into heat-set inserts in the tray. The cover's front skin hides the board and the edges of the glass, so only the screen shows. The battery and speaker sit in the tray behind the display, and the stylus slides into the end of the tray just above the floor. Click a part name to turn the model in GitHub's 3D viewer.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/case/cover-front-r2.png" alt="Cover, front" width="360"><br>
      <a href="case/gymtimer_cover.stl"><b>Cover</b></a> (front)
    </td>
    <td align="center" width="50%">
      <img src="docs/case/cover-back-r2.png" alt="Cover, back" width="360"><br>
      <a href="case/gymtimer_cover.stl"><b>Cover</b></a> (back, glass pocket)
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/case/tray-r2.png" alt="Tray" width="360"><br>
      <a href="case/gymtimer_tray.stl"><b>Tray</b></a>
    </td>
    <td align="center">
      <img src="docs/case/tray-end-r2.png" alt="Tray, switch end" width="360"><br>
      <a href="case/gymtimer_tray.stl"><b>Tray</b></a> (USB-C and power switch end)
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="docs/case/tray-under-r2.png" alt="Tray, underside" width="360"><br>
      <a href="case/gymtimer_tray.stl"><b>Tray</b></a> (underside)
    </td>
    <td align="center">
      <img src="docs/case/stand-r2.png" alt="Desk stand" width="360"><br>
      <a href="case/gymtimer_stand.stl"><b>Desk stand</b></a>
    </td>
  </tr>
</table>

| Part | Size | Print |
|---|---|---|
| Cover | 107.5 x 61.5 x 6.1 mm | Front face down |
| Tray | 107.5 x 61.5 x 20.6 mm | Floor down |
| Desk stand | 77.5 x 41.3 x 23 mm | Flat side down |

Assembled, the case is 107.5 x 61.5 x 26.7 mm.

**What else you need:** 4 Ruthex RX-M3S x 4.0 heat-set inserts, 4 M3 x 10 screws, and a slide switch with a 15.25 mm screw pitch (the same cut-out as the "3.5 CYD Case for Halehound") with its two screws.

**Assembly**

1. Melt the inserts into the four corner bosses of the tray.
2. Fit the power switch in the USB-C end wall, beside the USB-C opening, and wire it into the battery lead. With the switch off the battery does not charge either.
3. Put the battery in the top of the tray at the USB-C end, the speaker (cone down) in its corner fences over the grille at the stylus end, and plug both into the display.
4. Lay the display face up on the bosses, with the USB-C port at the tray's opening.
5. Put the cover on and screw it down through the display's corner holes.
6. Slide the stylus into the hole in the end of the tray away from the USB-C port, with its head upright. The head's slot is open underneath, so grip the head from below to pull it out.

The desk stand holds the case leaning back at 15 degrees. Stand the case on its long bottom edge in the slot.

`case/make_case.py` builds the STLs and checks that the display, battery, speaker, switch and stylus fit. `case/render_views.py` makes the pictures above. Both need `trimesh` and `manifold3d`.

## Repository layout

| Path | Contents |
|---|---|
| `mock/` | Browser mock of the screen |
| `docs/screenshots/` | Screenshots used in this README |
| `docs/parts/` | Photos of the hardware parts |
| `docs/build/` | Photos of the finished GymTimer |
| `firmware/` | PlatformIO project for the display |
| `case/` | 3D-printed case: STLs and the scripts that build them |
| `docs/case/` | Pictures of the case parts used in this README |
