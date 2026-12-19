# Troubleshooting

| Symptom | Check |
|---|---|
| Upload stuck at `Connecting....` | hold **BOOT** on the ESP32 until upload starts; try another USB cable (data, not charge-only) |
| No COM port appears | install the CH340 / CP210x driver; set `upload_port` in `platformio.ini` |
| Both screens black, serial says `Starting` | VCC must be 3V3; check SCL→18, SDA→23, DC→22, RES→4; BLK→3V3 |
| One screen black | its CS: left → GPIO 5, right → GPIO 21; swap the two displays to find a bad one |
| Same picture on both, flickering | the two CS wires are swapped or shorted together |
| Noise, stripes, wrong colours | long or loose wires: shorten them, or lower `-DSPI_FREQUENCY` in `platformio.ini` (e.g. 10000000) |
| Image mirrored or rotated | `TFT_1_ROT` / `TFT_2_ROT` in `include/config.h` (0–3) |
| Iris looks square | a flat iris must use `121, 121` in `irisStyles[]`, see [make-your-own-iris.md](make-your-own-iris.md) |
| Button does nothing | button between **GPIO 27 and GND**; watch the serial monitor for `Doi loi mat ->` |
| Display gets hot | power off at once: VCC is probably on 5 V or reversed |
