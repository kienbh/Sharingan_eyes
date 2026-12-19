# Make your own iris

Any round picture can become an iris: a cat eye, a galaxy, your logo.

## How the firmware stores an iris

The engine does not keep a round picture. It keeps a **256 × 64 strip** in "polar" form:

* each **column** is an angle around the centre (0° → 360°),
* each **row** is a distance from the edge of the iris (row 0) to the centre (row 63).

At run time every screen pixel inside the iris looks up its angle and distance in a pre-computed
table and copies the colour from the strip. That is why the eye can scroll, the pupil can grow and
the lids can move without ever re-drawing the picture.

<p align="center"><img src="../media/irises.png" width="100%" alt="The five irises that ship with the project"></p>

## Steps

```bash
pip install pillow
python tools/make_iris.py my_eye.png iris_my_eye tools/iris_my_eye.h               # circle = image centre, r = half the shorter side
python tools/make_iris.py my_eye.png iris_my_eye tools/iris_my_eye.h 512 500 480    # or give the circle: cx cy r
cp tools/iris_my_eye.h src/eyes/
```

1. Look at `tools/iris_my_eye_preview.png` (and `_unwrap.png`, the flat strip): the script rebuilds the round image from the strip so you can see
   what the display will show.
2. Preview it moving and blinking on your PC, with the same maths as the ESP32:
   ```bash
   pip install numpy
   python tools/eye_sim.py --style my_eye --out check.png
   ```
3. Add it to the firmware:
   * `include/config.h`: `#include "eyes/iris_my_eye.h"`
   * `src/main.cpp`, table `irisStyles[]`: `{ iris_my_eye, 121, 121 },`
   * `src/main.cpp`, table `irisStyleNames[]`: `"my eye",`
4. Upload. Press the button until your iris appears.

## Good to know

* **Use `121, 121`** for a flat iris that fills the whole circle, not 120. Pixels just outside the iris
  have distance code 127, and `121 × 127 / 240 = 64` pushes them to the white of the eye. With 120 they
  land on row 63 and the iris looks **square**.
* The human iris uses `180, 280` instead, so its pupil grows and shrinks on its own.
* Strong outlines and flat colours read best on a 240 × 240 screen; fine detail disappears.
* Each iris adds 32 KB of flash (256 × 64 × 2 bytes). The ESP32 has room for dozens.
