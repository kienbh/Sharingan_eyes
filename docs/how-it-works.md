# How it works

The eyes look alive because of four small tricks. None of them needs a GPU: the ESP32 computes every
one of the 2 × 57 600 pixels on every frame and streams them to the displays over SPI with DMA.

## 1. The white of the eye is a big picture that slides

`sclera` is a 375 × 375 picture, bigger than the 240 × 240 screen. To look left, the firmware just
starts reading the picture further right. Moving the window is free; nothing is redrawn.

## 2. The iris is drawn through a polar look-up table

`polar` is a 150 × 150 table. For each pixel of the iris area it stores the **angle** (top 9 bits) and
the **distance from the edge** (low 7 bits). The firmware turns the distance into a row of the
256 × 64 iris strip and the angle into a column, and copies that colour:

```
d = iScale × distance / 240          row in the strip  (≥ 64 means "outside the iris")
a = 256 × angle / 512                column in the strip
```

Changing `iScale` changes how much of the strip fits inside the circle: that is how the human pupil
dilates and contracts. A flat iris (Sharingan, Rinnegan) keeps `iScale` fixed at 121.

## 3. Eyelids are threshold maps

`upper` and `lower` are 240 × 240 grey images. A pixel is covered by the lid when its grey value is
**below a threshold**. Raising the threshold closes the lid smoothly along the shape painted in the
image, so a whole blink is one number going up and down.

* **Blink:** the threshold goes to 254 and back, closing in ~1/20 s and opening at half that speed.
* **Lid tracking:** the upper lid samples its own map just above the pupil, so it drops when the eye
  looks down and lifts when it looks up, like a real eye.

## 4. Movement follows saccades

Eyes do not glide: they jump quickly to a new point, rest, then jump again. The firmware picks a random
point inside a circle, moves there in 1/14 – 1/7 s with an ease-in-out curve, rests up to 3 s, repeats.
The two eyes are offset by 4 pixels so they look slightly converged, as if focusing at talking distance.

## Two displays, one bus

Both displays share SCL, SDA, DC and RES. The firmware draws eye 0 with CS 5 low, then eye 1 with
CS 21 low. The left lid image is mirrored for the right eye.

## Try it without hardware

* [Live browser simulator](https://kienbh.github.io/Sharingan_eyes/) – the same tables and maths in JavaScript.
* `python tools/eye_sim.py` – the same in Python, to make GIFs or check a new iris.

Based on [Uncanny Eyes](https://github.com/adafruit/Uncanny_Eyes) by Phil Burgess for Adafruit (MIT).
