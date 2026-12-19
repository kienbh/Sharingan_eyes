<h1 align="center">Sharingan Eyes 👁️👁️</h1>

<p align="center"><b>Đôi mắt hoạt hình (animated eyes) trên ESP32 và hai màn hình tròn 1.28", đổi lõi mắt (iris) bằng một nút bấm.</b><br>
Mắt người → Sharingan → Mangekyou Kamui → Mangekyou Sasuke → Rinnegan. Mã nguồn mở, làm khoảng một giờ là xong.</p>

<p align="center">
  <a href="https://kienbh.github.io/Sharingan_eyes/"><img src="https://img.shields.io/badge/▶_Chạy_thử-trên_trình_duyệt-e0262b?style=for-the-badge" alt="Chạy thử trên trình duyệt"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/giấy_phép-MIT-2ea44f?style=for-the-badge" alt="MIT"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Tiếng Việt</b></p>

<p align="center"><img src="media/demo.gif" width="560" alt="Bản thật: hai màn tròn trên ESP32, mắt đảo và chớp"></p>
<p align="center"><sub>Bản thật chạy trên ESP32 · <a href="media/demo.mp4">video đầy đủ (MP4)</a> · bên dưới: cùng bộ máy chạy trong trình mô phỏng (simulator), đủ 5 lõi mắt</sub></p>
<p align="center"><img src="media/sim-demo.gif" width="560" alt="Mô phỏng: đôi mắt đảo tròng, chớp mắt và đổi qua 5 lõi mắt"></p>

## ✨ Tính năng

* Mắt **tự đảo tròng, chớp mắt**; mí trên bám theo con ngươi (eyelid tracking) như mắt thật.
* **5 lõi mắt có sẵn**, đổi lúc đang chạy bằng một nút: mắt người (đồng tử tự giãn/co), Sharingan tomoe,
  Mangekyou Kamui, Mangekyou Sasuke, Rinnegan.
* **Tự tạo lõi mắt mới** từ một ảnh tròn bất kỳ chỉ bằng một lệnh Python.
* **Xem trước khi chưa có phần cứng:** [mô phỏng trên trình duyệt](https://kienbh.github.io/Sharingan_eyes/) và
  bản mô phỏng Python dùng đúng bảng dữ liệu và công thức của firmware.

<p align="center"><img src="media/irises.png" width="100%" alt="Năm lõi mắt"></p>

## 🧰 Linh kiện

| SL | Linh kiện |
|---|---|
| 1 | ESP32 DevKit V1 (ESP32-WROOM-32, chip USB CH340 hoặc CP2102) |
| 2 | Màn hình TFT tròn 1.28" driver GC9A01, 240 × 240 (chân VCC GND SCL SDA DC RES CS BLK) |
| 1 | Nút bấm |
| ~20 | Dây cắm (jumper), cáp USB **có truyền dữ liệu** |

## 🔌 Đấu dây

<p align="center"><img src="media/wiring.svg" width="860" alt="Sơ đồ đấu dây ESP32 với hai màn GC9A01 và nút bấm"></p>


**Nguyên lý đấu nối.** Về cơ bản là một bus theo kiến trúc **1 master – 2 slave** (một chủ, hai tớ): ESP32 là master, mỗi màn hình là một slave. Hai màn nằm chung trên các đường dây, ESP32 chọn màn đang nói chuyện bằng chân **CS** (chip select) của màn đó (GPIO 5 = trái, GPIO 21 = phải).

Lưu ý: bus ở đây là **SPI** chứ không phải I²C, dù trên module in chữ **SCL / SDA**: SCL là xung nhịp SPI (SCLK), SDA là dữ liệu SPI đi ra từ ESP32 (MOSI). Các chân còn lại chỉ để điều khiển LCD:

- **DC** (data/command – dữ liệu/lệnh): báo cho màn biết byte gửi tới là lệnh hay điểm ảnh,
- **RES** (reset): khởi động lại màn khi bật,
- **BLK** (backlight – đèn nền): bật đèn nền,
- **VCC / GND**: cấp nguồn.

Tóm lại: 2 dây bus + 1 dây CS riêng cho mỗi mắt + 2 dây điều khiển (DC, RES) dùng chung + nguồn.

| Chân màn hình | Màn TRÁI | Màn PHẢI | Ghi chú |
|---|---|---|---|
| VCC | 3V3 | 3V3 | ⚠️ **Chỉ 3,3 V.** Không cắm 5 V, không đảo VCC/GND |
| GND | GND | GND | |
| SCL | GPIO 18 | GPIO 18 | xung nhịp SPI (clock), dùng chung |
| SDA | GPIO 23 | GPIO 23 | dữ liệu SPI (MOSI), dùng chung |
| DC | GPIO 22 | GPIO 22 | dùng chung |
| RES | GPIO 4 | GPIO 4 | dùng chung |
| CS | **GPIO 5** | **GPIO 21** | mỗi màn một chân chọn chip (chip select) riêng |
| BLK | 3V3 | 3V3 | đèn nền luôn bật |

Nút bấm: một chân vào **GPIO 27**, chân kia vào **GND** (dùng điện trở kéo lên nội – internal pull-up, không cần điện trở ngoài).

## 🚀 Nạp chương trình

1. Cài **VS Code** và tiện ích **PlatformIO IDE**.
2. `git clone https://github.com/kienbh/Sharingan_eyes.git` (hoặc **Code → Download ZIP**), mở thư mục bằng VS Code.
   Lần đầu PlatformIO tự tải bộ công cụ ESP32 và thư viện TFT_eSPI (vài phút).
3. Cắm ESP32, bấm **→ Upload** trên thanh trạng thái. Nếu không nhận cổng, mở `platformio.ini` và đặt
   `upload_port = COM5` (đổi số cổng cho đúng). Nếu đứng ở `Connecting....`, giữ nút **BOOT** trên ESP32.
4. Mở Serial Monitor (115200): thấy `Starting`, `Initialising displays`. Mắt khởi động ở lõi **Mangekyou Sasuke**.
5. Bấm nút để đổi lõi; mỗi lần đổi Serial in `Doi loi mat -> <tên>`.

Hướng dẫn chi tiết từng bước: **[docs/build-guide.md](docs/build-guide.md)** · gặp lỗi: **[troubleshooting](docs/troubleshooting.md)**

## 🎨 Tự tạo lõi mắt

Firmware không lưu ảnh tròn mà lưu một dải 256 × 64 "trải phẳng" theo toạ độ cực (polar): cột là góc 0–360°,
hàng là khoảng cách từ mép vào tâm. Script tự chuyển đổi:

```bash
pip install pillow numpy
python tools/make_iris.py anh_tron.png iris_ten_moi tools/iris_ten_moi.h   # ảnh tròn -> bảng cho firmware
cp tools/iris_ten_moi.h src/eyes/
python tools/eye_sim.py --style ten_moi --out xem_thu.png                   # xem trước khi nạp
```

Sau đó thêm `#include "eyes/iris_ten_moi.h"` vào `include/config.h` và một dòng `{ iris_ten_moi, 121, 121 },`
vào bảng `irisStyles[]` trong `src/main.cpp` – chi tiết ở **[docs/make-your-own-iris.md](docs/make-your-own-iris.md)**.

> **Lưu ý:** lõi "phẳng" (phủ kín vòng iris) phải dùng `121`, không phải `120`. Điểm ảnh ngoài vòng iris có mã
> khoảng cách 127; cần `121 × 127 / 240 = 64` để chúng rơi ra lòng trắng – với 120 chúng rơi vào hàng 63 và iris bị **vuông**.

## 🧠 Nguyên lý

Ảnh lòng trắng 375 × 375 trượt sau màn hình để mắt "nhìn" quanh; tròng mắt vẽ qua bảng tra toạ độ cực nên đồng tử
giãn/co được; mí mắt là ảnh xám dùng làm ngưỡng (threshold map) – tăng một con số là mí khép lại. Giải thích dễ hiểu
ở **[docs/how-it-works.md](docs/how-it-works.md)**.

## 🙏 Ghi công và giấy phép

* Engine mắt: [Uncanny Eyes](https://github.com/adafruit/Uncanny_Eyes) của Phil Burgess cho Adafruit (MIT), qua bản
  port ESP32 + [TFT_eSPI](https://github.com/Bodmer/TFT_eSPI) ([ghi chú gốc](docs/original-port-notes.md)).
* Đổi lõi mắt bằng nút, các lõi Sharingan/Rinnegan, công cụ, bản mô phỏng và tài liệu: repo này, của
  [TS. Bùi Huy Kiên](https://github.com/kienbh).
* Mã nguồn và tài liệu: [MIT](LICENSE). Hoạ tiết Sharingan và Rinnegan là bản vẽ lại của người hâm mộ (fan art) từ
  *Naruto* của Masashi Kishimoto, dùng cho mục đích cá nhân và giáo dục – xem [THIRD_PARTY.md](THIRD_PARTY.md).

⭐ Làm xong thì chia sẻ ảnh hoặc video trong mục Issues nhé!
