# Build guide

From a bag of parts to two blinking eyes in about an hour. No soldering is needed if your displays
come with header pins.

## 1. Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | **ESP32 DevKit V1** (ESP32-WROOM-32, 30 or 38 pins) | the common board with a CH340 or CP2102 USB chip |
| 2 | **1.28" round TFT, GC9A01 driver, 240 × 240** | 8 pins: VCC GND SCL SDA DC RES CS BLK |
| 1 | push button (6 × 6 mm tactile or panel button) | changes the iris |
| ~20 | female–female jumper wires (or a breadboard) | short wires = fewer SPI glitches |
| 1 | USB cable that carries **data** (micro-USB or USB-C, to match your board) | some cables only charge |

Optional: a 3D-printed mask, cosplay goggles or a skull to mount the eyes in.

<p align="center"><img src="../media/hardware.jpg" width="620" alt="Finished build on a breadboard"></p>

## 2. Wire it

<p align="center"><img src="../media/wiring.svg" width="820" alt="Wiring diagram"></p>


**How the wiring works.** It is one bus with **one master and two slaves**: the ESP32 is the master and each display is a slave. The two displays sit on the same lines and the ESP32 picks which one it is talking to with that display's **CS** pin (GPIO 5 = left, GPIO 21 = right).

The bus is **SPI**, not I²C, even though the module prints **SCL / SDA** on it: SCL is the SPI clock (SCLK) and SDA is SPI data out of the ESP32 (MOSI). The other pins only control the LCD itself:

- **DC** (data/command) tells the display whether the bytes are a command or pixels,
- **RES** resets it at start-up,
- **BLK** turns the backlight on,
- **VCC / GND** power it.

So in practice: 2 bus wires + 1 CS per eye + 2 control wires (DC, RES) shared by both + power.

| Display pin | LEFT eye | RIGHT eye | Note |
|---|---|---|---|
| VCC | 3V3 | 3V3 | ⚠️ **3.3 V only.** Never 5 V, never swap VCC and GND |
| GND | GND | GND | |
| SCL | GPIO 18 | GPIO 18 | SPI clock, shared |
| SDA | GPIO 23 | GPIO 23 | SPI data (MOSI), shared |
| DC | GPIO 22 | GPIO 22 | shared |
| RES | GPIO 4 | GPIO 4 | shared |
| CS | **GPIO 5** | **GPIO 21** | one chip-select per eye |
| BLK | 3V3 | 3V3 | backlight always on |

Button: one leg to **GPIO 27**, the other to **GND** (the ESP32's internal pull-up is used, no resistor).

Check twice before plugging in USB: a display wired to 5 V or with VCC/GND swapped is usually dead.

## 3. Install the tools

1. Install [VS Code](https://code.visualstudio.com/).
2. In VS Code, open Extensions and install **PlatformIO IDE**.
3. If Windows does not see the board, install the USB driver for its chip
   ([CH340](https://www.wch-ic.com/downloads/CH341SER_EXE.html) or [CP210x](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)).

## 4. Get the code and flash it

```bash
git clone https://github.com/kienbh/Sharingan_eyes.git
```

(or **Code → Download ZIP** on GitHub and unzip it).

1. VS Code → **File → Open Folder…** → the `Sharingan_eyes` folder. PlatformIO downloads the ESP32
   toolchain and the TFT_eSPI library the first time (a few minutes).
2. Plug in the ESP32.
3. Click **→ Upload** in the blue status bar (or run `pio run -t upload`).
   If it cannot find the board, set your port in `platformio.ini`: `upload_port = COM5` (Windows) or
   `/dev/ttyUSB0` (Linux/Mac). If upload stalls at `Connecting....`, hold the board's **BOOT** button
   until it starts.
4. Click the **plug icon** (Serial Monitor, 115200 baud). You should see `Starting`, `Initialising displays`.

The eyes start in the **Mangekyou Sasuke** iris. Press the button to cycle:
human → tomoe → Kamui → Sasuke → Rinnegan. Each press prints `Doi loi mat -> <name>` on the serial monitor.

## 5. Make it yours

| Want to… | Change |
|---|---|
| start in another iris | `irisStyleIndex` (0–4) and `curIris` near the top of `src/main.cpp` |
| add your own iris | [make-your-own-iris.md](make-your-own-iris.md) |
| use one display | `NUM_EYES 1` and `TFT_COUNT 1` in `include/config.h` |
| other pins | `TFT_*` build flags in `platformio.ini`, `TFT1_CS` / `TFT2_CS` / `IRIS_SWITCH_PIN` in `include/config.h` |
| steer the eyes with a joystick | uncomment `JOYSTICK_X_PIN` / `JOYSTICK_Y_PIN` in `include/config.h` |
| eyelids that do not follow the pupil | comment out `TRACKING` in `include/config.h` |

Stuck? See [troubleshooting](troubleshooting.md).
