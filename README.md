# Tanjiro's cars

Python (pygame + OpenGL) da yozilgan 3D mashina o'yini.

## Imkoniyatlar

- 50 xil mashina va tuning (dvigatel, shinalar, nitro, rang)
- 3 xarita, shaharda erkin aylanish
- Poyga rejimi: 6 ta AI raqib, 3-2-1-GO start, o'rin va mukofot
- Katta shahar: 420 x 420 m, yo'llar, binolar, chiroqlar, bog'lar
- Statistika va saqlash

## Boshqaruv

- WASD — harakat
- Space — tormoz
- Shift — nitro
- T — sport rejim (drift) yoqish / o'chirish
- R — qayta boshlash
- Esc — menyu / orqaga
- M — ovozni o'chirish / yoqish

## Ekran va ovoz

- O'yin to'liq ekranda ochiladi va monitor o'lchamiga moslashadi.
- Ovoz effektlari: menyu, 3-2-1 start, dvigatel, nitro, to'qnashuv, darvoza, g'alaba va mag'lubiyat.

## O'rnatish

```bash
pip install pygame PyOpenGL
python game.py
```

## EXE yasash

```bash
python -m PyInstaller --noconfirm --onefile --windowed --name "Tanjiro's cars" --collect-submodules OpenGL game.py
```

Tayyor fayl: `dist/Tanjiro's cars.exe`
