<h1 align="center">Sharingan Eyes 👁️👁️</h1>

<p align="center"><b>Animated eyes on an ESP32 and two round 1.28" displays, with irises you switch at the press of a button.</b><br>
Human → Sharingan → Mangekyou Kamui → Mangekyou Sasuke → Rinnegan. Open source, about an hour to build.</p>

<p align="center">
  <a href="https://kienbh.github.io/Sharingan_eyes/"><img src="https://img.shields.io/badge/▶_Try_it-in_your_browser-e0262b?style=for-the-badge" alt="Try it in your browser"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea44f?style=for-the-badge" alt="MIT"></a>
  <a href="https://github.com/kienbh/Sharingan_eyes/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/kienbh/Sharingan_eyes/ci.yml?style=for-the-badge&label=build" alt="Build"></a>
</p>

<p align="center"><b>English</b> · <a href="README.vi.md">Tiếng Việt</a></p>

<p align="center"><img src="media/demo.gif" width="560" alt="The real build: two round displays on an ESP32, eyes moving and blinking"></p>
<p align="center"><sub>The real thing on an ESP32 · <a href="media/demo.mp4">full video (MP4)</a> · below: the same engine in the simulator, all five irises</sub></p>
<p align="center"><img src="media/sim-demo.gif" width="560" alt="Simulator: the two eyes looking around, blinking and switching through five irises"></p>

## ✨ What it does

* The eyes **look around, blink and squint** on their own; the upper lid follows the pupil like a real eye.
* **5 irises built in**, switched while running with one button: human (pupil dilates), Sharingan tomoe,
  Mangekyou Kamui, Mangekyou Sasuke, Rinnegan.
* **Make your own iris** from any round picture with one Python command.
* **Preview without hardware:** a [browser simulator](https://kienbh.github.io/Sharingan_eyes/) and a Python
  simulator run the firmware's own tables and maths.

<p align="center"><img src="media/irises.png" width="100%" alt="The five irises"></p>

## 🧰 What you need

| Qty | Part |
|---|---|
| 1 | ESP32 DevKit V1 (ESP32-WROOM-32) |
| 2 | 1.28" round TFT, GC9A01, 240 × 240 (pins VCC GND SCL SDA DC RES CS BLK) |
| 1 | push button |
| ~20 | jumper wires, a data USB cable |

## 🔌 Wiring

<p align="center"><img src="media/wiring.svg" width="860" alt="Schematic: ESP32 SPI master to two GC9A01 displays (slaves) and a button"></p>


**How the wiring works.** It is one bus with **one master and two slaves**: the ESP32 is the master and each display is a slave. The two displays sit on the same lines and the ESP32 picks which one it is talking to with that display's **CS** pin (GPIO 5 = left, GPIO 21 = right).

The bus is **SPI**, not I²C, even though the module prints **SCL / SDA** on it: SCL is the SPI clock (SCLK) and SDA is SPI data out of the ESP32 (MOSI). The other pins only control the LCD itself:

- **DC** (data/command) tells the display whether the bytes are a command or pixels,
- **RES** resets it at start-up,
- **BLK** turns the backlight on,
- **VCC / GND** power it.

So in practice: 2 bus wires + 1 CS per eye + 2 control wires (DC, RES) shared by both + power.

| Display | LEFT eye | RIGHT eye |
|---|---|---|
| VCC / BLK | 3V3 | 3V3 |
| GND | GND | GND |
| SCL | GPIO 18 | GPIO 18 |
| SDA | GPIO 23 | GPIO 23 |
| DC | GPIO 22 | GPIO 22 |
| RES | GPIO 4 | GPIO 4 |
| CS | **GPIO 5** | **GPIO 21** |

Button: **GPIO 27 ↔ GND**. ⚠️ Displays on **3.3 V only**.

## 🚀 Build and flash

1. Install **VS Code** and the **PlatformIO IDE** extension.
2. `git clone https://github.com/kienbh/Sharingan_eyes.git` and open the folder in VS Code.
3. Plug in the ESP32 and click **→ Upload** (PlatformIO fetches the ESP32 toolchain and TFT_eSPI on its own).
4. Press the button to change the iris. Serial monitor (115200) shows `Doi loi mat -> <name>`.

Step-by-step with checks: **[docs/build-guide.md](docs/build-guide.md)** · stuck? **[troubleshooting](docs/troubleshooting.md)**

## 🎨 Your own iris

```bash
pip install pillow numpy
python tools/make_iris.py my_eye.png iris_my_eye tools/iris_my_eye.h   # round picture -> firmware table
cp tools/iris_my_eye.h src/eyes/
python tools/eye_sim.py --style my_eye --out check.png                  # see it before flashing
```

Then add one `#include` and one table line – **[docs/make-your-own-iris.md](docs/make-your-own-iris.md)**.

## 🧠 How it works

A 375 × 375 white-of-the-eye picture slides behind the screen, the iris is drawn through a polar
look-up table (so the pupil can dilate), and the eyelids are grey "threshold maps" that close as one
number rises. Explained simply in **[docs/how-it-works.md](docs/how-it-works.md)**.

```
Sharingan_eyes/
├── src/main.cpp            eye engine + button iris switching
├── src/eyes/               default eye tables + 4 iris tables
├── include/config.h        pins, number of eyes, blink/tracking options
├── platformio.ini          board + TFT_eSPI display settings
├── tools/make_iris.py      round picture -> iris table
├── tools/eye_sim.py        PC simulator (PNG / GIF)
├── web/                    browser simulator (GitHub Pages)
├── ressources/             original Adafruit image -> table converter
└── docs/                   build guide, iris guide, how it works, troubleshooting
```

## 🙏 Credits and license

* Eye engine: [Uncanny Eyes](https://github.com/adafruit/Uncanny_Eyes) by Phil Burgess for Adafruit (MIT),
  via an ESP32 + [TFT_eSPI](https://github.com/Bodmer/TFT_eSPI) port ([notes](docs/original-port-notes.md)).
* Iris switching, Sharingan/Rinnegan irises, tools, simulators and docs: this repository, by
  [Bùi Huy Kiên](https://github.com/kienbh).
* Code and docs: [MIT](LICENSE). The Sharingan and Rinnegan designs are fan recreations from *Naruto* by
  Masashi Kishimoto, for personal and educational use – see [THIRD_PARTY.md](THIRD_PARTY.md).

⭐ If you build one, share a photo or video in an issue!
