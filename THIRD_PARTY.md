# Credits and third-party material

| Item | Source | License |
|---|---|---|
| Eye engine (`src/main.cpp` structure, `src/eyes/defaultEye.h`, `ressources/tablegen.py`, `ressources/hextable.py`, default eye images) | [Uncanny Eyes](https://github.com/adafruit/Uncanny_Eyes) by Phil Burgess / Paint Your Dragon for Adafruit Industries, via the ESP32 + TFT_eSPI port described in [docs/original-port-notes.md](docs/original-port-notes.md) | MIT |
| Display driver (downloaded by PlatformIO, not included) | [Bodmer/TFT_eSPI](https://github.com/Bodmer/TFT_eSPI) | see its repository |
| Runtime iris switching, Sharingan / Rinnegan iris tables, `tools/make_iris.py`, `tools/eye_sim.py`, web simulator, docs | this repository | MIT |

## Fan-art notice

The Sharingan, Mangekyou Sharingan (Kamui, Sasuke) and Rinnegan patterns are fan recreations of
designs from **Naruto** by Masashi Kishimoto (Shueisha / Studio Pierrot). They are included for
personal, educational and non-commercial maker use, and are not covered by the MIT License. If you sell
something built from this project, replace them with your own irises
([how](docs/make-your-own-iris.md)) – the human iris and everything else is yours to use under MIT.

No official artwork or images from the series are included: only the generated iris tables in
`src/eyes/`. This is a non-commercial teaching project, made for students to tinker with.
