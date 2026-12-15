import json
import math
import os
import random
import sys

import pygame
from pygame.locals import *

WORLD_HALF = 210.0          # Maydon: 420 x 420 metr (eski maydondan ~50 barobar katta)
ROAD_STEP = 60.0            # Shahar ko'chalari orasidagi masofa
ROAD_HALF = 4.0
SCREEN_W, SCREEN_H = 1000, 700

# --- Mashina katalogi ---

PAINTS = [
    ("Yashil", (0.13, 0.40, 0.22)),
    ("Qizil", (0.72, 0.12, 0.10)),
    ("Ko'k", (0.12, 0.32, 0.72)),
    ("Sariq", (0.90, 0.72, 0.10)),
    ("Oq", (0.88, 0.88, 0.85)),
    ("Qora", (0.08, 0.08, 0.10)),
    ("Binafsha", (0.42, 0.18, 0.62)),
    ("Havorang", (0.10, 0.55, 0.65)),
]

PREFIXES = ["Tanjiro", "Nezuko", "Zenitsu", "Inosuke", "Yoriichi", "Kokushibo", "Rengoku", "Giyu",
            "Shinobu", "Mitsuri", "Muichiro", "Obanai", "Sanemi", "Gyomei", "Kanao", "Genya",
            "Urokodaki", "Sabito", "Makomo", "Kagaya"]
SUFFIXES = ["RS", "GT", "Turbo", "Sport", "X", "Pro", "Max", "Plus", "Evo", "Elite"]


def build_catalog():
    rnd = random.Random(1234)
    styles = ["sedan", "sport", "suv", "pickup", "van", "coupe"]
    cars = []
    n = 0
    for p in PREFIXES:
        for s in SUFFIXES:
            if n >= 50:
                break
            style = styles[n % len(styles)]
            # Uslubga qarab bazaviy xususiyatlar
            if style == "sport":
                top = rnd.uniform(260, 335)
                accel = rnd.uniform(7.5, 10.0)
                handling = rnd.uniform(7.0, 9.5)
            elif style == "coupe":
                top = rnd.uniform(220, 290)
                accel = rnd.uniform(6.5, 9.0)
                handling = rnd.uniform(6.5, 9.0)
            elif style == "suv":
                top = rnd.uniform(170, 240)
                accel = rnd.uniform(4.5, 7.0)
                handling = rnd.uniform(4.0, 6.5)
            elif style == "pickup":
                top = rnd.uniform(160, 220)
                accel = rnd.uniform(4.0, 6.5)
                handling = rnd.uniform(3.5, 6.0)
            elif style == "van":
                top = rnd.uniform(150, 210)
                accel = rnd.uniform(3.5, 6.0)
                handling = rnd.uniform(3.0, 5.5)
            else:
                top = rnd.uniform(190, 270)
                accel = rnd.uniform(5.5, 8.5)
                handling = rnd.uniform(5.5, 8.0)
            cars.append({
                "name": f"{p} {s}",
                "style": style,
                "top": round(top),
                "accel": round(accel, 1),
                "handling": round(handling, 1),
                "paint": rnd.randrange(len(PAINTS)),
            })
            n += 1
        if n >= 50:
            break
    return cars


CARS = build_catalog()

# Har bir uslub uchun tana kesimlari: (z foiz, tom balandligi, pastki yarim kenglik, yuqori yarim kenglik)
STYLES = {
    "sedan": {"length": 2.50, "width": 1.34, "wheel_r": 0.34, "bottom": 0.30,
              "profile": [(-0.50, 0.62, 0.63, 0.55), (-0.40, 0.68, 0.67, 0.61), (-0.30, 1.04, 0.67, 0.47),
                          (0.02, 1.12, 0.67, 0.46), (0.20, 0.74, 0.67, 0.59), (0.42, 0.70, 0.65, 0.57),
                          (0.50, 0.58, 0.58, 0.51)]},
    "sport": {"length": 2.56, "width": 1.42, "wheel_r": 0.33, "bottom": 0.26, "spoiler": True,
              "profile": [(-0.50, 0.58, 0.65, 0.56), (-0.40, 0.66, 0.71, 0.62), (-0.28, 0.96, 0.71, 0.49),
                          (-0.02, 1.02, 0.71, 0.46), (0.22, 0.66, 0.71, 0.60), (0.42, 0.58, 0.69, 0.58),
                          (0.50, 0.44, 0.59, 0.51)]},
    "coupe": {"length": 2.48, "width": 1.38, "wheel_r": 0.33, "bottom": 0.28,
              "profile": [(-0.50, 0.60, 0.64, 0.55), (-0.38, 0.66, 0.69, 0.61), (-0.26, 0.98, 0.69, 0.47),
                          (0.00, 1.04, 0.69, 0.45), (0.22, 0.68, 0.69, 0.59), (0.42, 0.62, 0.67, 0.57),
                          (0.50, 0.48, 0.59, 0.51)]},
    "suv": {"length": 2.72, "width": 1.50, "wheel_r": 0.46, "bottom": 0.42, "rack": True,
            "profile": [(-0.50, 0.82, 0.71, 0.62), (-0.42, 0.88, 0.75, 0.67), (-0.36, 1.36, 0.75, 0.53),
                        (0.10, 1.42, 0.75, 0.52), (0.22, 1.04, 0.75, 0.64), (0.42, 1.00, 0.73, 0.62),
                        (0.50, 0.84, 0.65, 0.55)]},
    "pickup": {"length": 2.82, "width": 1.50, "wheel_r": 0.42, "bottom": 0.42,
               "profile": [(-0.50, 0.78, 0.70, 0.64), (-0.46, 0.86, 0.75, 0.68), (0.00, 0.90, 0.75, 0.68),
                           (0.02, 1.44, 0.75, 0.56), (0.20, 1.46, 0.75, 0.55), (0.30, 0.98, 0.75, 0.65),
                           (0.46, 0.94, 0.72, 0.62), (0.50, 0.80, 0.65, 0.56)]},
    "van": {"length": 2.92, "width": 1.52, "wheel_r": 0.38, "bottom": 0.34,
            "profile": [(-0.50, 1.04, 0.72, 0.64), (-0.44, 1.10, 0.76, 0.68), (-0.40, 1.58, 0.76, 0.57),
                        (0.22, 1.62, 0.76, 0.55), (0.34, 1.16, 0.76, 0.67), (0.44, 1.10, 0.74, 0.64),
                        (0.50, 0.90, 0.65, 0.55)]},
}

MISSIONS = [
    {"id": "race", "name": "Poyga", "desc": "6 ta raqib bilan 10 ta darvoza orqali poyga. 3-2-1 dan keyin start!"},
    {"id": "collect", "name": "Sonlarni yig'ish", "desc": "Katta maydonda 1 dan 10 gacha sonlarni tartib bilan toping."},
    {"id": "city", "name": "Shahar sayri", "desc": "Katta shaharda maqsadsiz aylanib yuring. Erkin haydash."},
    {"id": "free", "name": "Erkin sayr", "desc": "Tanlangan xaritada chegarasiz haydash."},
]

MAPS = [
    {"name": "Yashil vodiy", "ground": (0.34, 0.53, 0.28), "line": (0.29, 0.46, 0.24),
     "wall": (0.50, 0.36, 0.22), "sky": (0.55, 0.78, 0.94), "fog": (0.62, 0.82, 0.95),
     "rock_lo": 0.42, "rock_hi": 0.56, "rocks": 150, "ambient": 0.38},
    {"name": "Cho'l", "ground": (0.76, 0.60, 0.36), "line": (0.68, 0.53, 0.31),
     "wall": (0.52, 0.36, 0.20), "sky": (0.63, 0.81, 0.95), "fog": (0.86, 0.80, 0.66),
     "rock_lo": 0.50, "rock_hi": 0.64, "rocks": 130, "ambient": 0.40},
    {"name": "Tungi shahar", "ground": (0.21, 0.22, 0.25), "line": (0.55, 0.52, 0.22),
     "wall": (0.28, 0.30, 0.36), "sky": (0.02, 0.03, 0.07), "fog": (0.03, 0.04, 0.09),
     "rock_lo": 0.28, "rock_hi": 0.40, "rocks": 150, "ambient": 0.26},
]

UPGRADE_COSTS = {
    "engine": [40, 70, 110],
    "tires": [30, 60, 100],
    "nitro": [30, 60, 100],
}
TUNE_ROWS = [("engine", "Dvigatel"), ("tires", "Shinalar"), ("nitro", "Nitro"), ("paint", "Rang")]

REWARD = {"collect": 30, "race": 0, "city": 0, "free": 0}
RACE_REWARD = [120, 80, 55, 25, 15, 10, 5]

# --- Saqlash ---

SAVE_PATH = os.path.join(os.path.expanduser("~"), ".tanjiros_cars.json")


def load_save():
    data = {"coins": 0, "car": 0, "map": 0, "best": {}, "tuning": {},
            "wins": 0, "top_speed": 0, "distance": 0.0, "missions_done": 0, "sport": False}
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, dict):
            data["coins"] = int(raw.get("coins", 0))
            data["car"] = max(0, min(len(CARS) - 1, int(raw.get("car", 0))))
            data["map"] = max(0, min(len(MAPS) - 1, int(raw.get("map", 0))))
            data["best"] = raw.get("best", {}) if isinstance(raw.get("best", {}), dict) else {}
            data["tuning"] = raw.get("tuning", {}) if isinstance(raw.get("tuning", {}), dict) else {}
            data["wins"] = int(raw.get("wins", 0))
            data["top_speed"] = int(raw.get("top_speed", 0))
            data["distance"] = float(raw.get("distance", 0.0))
            data["missions_done"] = int(raw.get("missions_done", 0))
            data["sport"] = bool(raw.get("sport", False))
    except Exception:
        pass
    return data


def write_save(save):
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(save, f, ensure_ascii=False)
    except Exception:
        pass


def car_tuning(save, car_idx):
    key = str(car_idx)
    t = save["tuning"].get(key)
    if not isinstance(t, dict):
        t = {}
    return {
        "engine": int(t.get("engine", 0)),
        "tires": int(t.get("tires", 0)),
        "nitro": int(t.get("nitro", 0)),
        "paint": t.get("paint", None),
    }


def set_car_tuning(save, car_idx, tun):
    save["tuning"][str(car_idx)] = tun


def car_physics_stats(car, tun):
    top = car["top"] * (1.0 + 0.07 * tun["engine"])
    accel = car["accel"] * (1.0 + 0.10 * tun["engine"])
    handling = car["handling"] * (1.0 + 0.10 * tun["tires"])
    nitro_cap = 1.6 + 0.55 * tun["nitro"]
    vmax = top / 14.4
    return {
        "vmax": vmax,
        "accel_speed": vmax * (0.95 + accel * 0.05),
        "turn": 2.0 + handling * 0.13,
        "nitro_cap": nitro_cap,
    }


# --- Pygame / OpenGL ---

pygame.init()
try:
    _info = pygame.display.Info()
    _desk = (_info.current_w, _info.current_h)
except Exception:
    _desk = (1000, 700)
if _desk[0] >= 1024 and _desk[1] >= 640:
    try:
        screen = pygame.display.set_mode((0, 0), DOUBLEBUF | OPENGL | FULLSCREEN)
    except Exception:
        screen = pygame.display.set_mode((1000, 700), DOUBLEBUF | OPENGL)
else:
    screen = pygame.display.set_mode((1000, 700), DOUBLEBUF | OPENGL)
WIN_W, WIN_H = screen.get_size()
# Katta ekran: UI 700 balandlikda masshtablanadi, kenglik monitorga moslashadi
SCREEN_H = 700
SCREEN_W = max(1000, int(round(WIN_W * SCREEN_H / float(WIN_H))))
pygame.display.set_caption("Tanjiro's cars")
clock = pygame.time.Clock()

from OpenGL.GL import *
from OpenGL.GLU import *

glEnable(GL_DEPTH_TEST)
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glEnable(GL_COLOR_MATERIAL)
glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.92, 0.92, 0.84, 1.0))
glEnable(GL_BLEND)
glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
glEnable(GL_NORMALIZE)
glShadeModel(GL_SMOOTH)
glLightModeli(GL_LIGHT_MODEL_TWO_SIDE, 1)
glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
glEnable(GL_FOG)
glFogi(GL_FOG_MODE, GL_LINEAR)

quadric = gluNewQuadric()
gluQuadricNormals(quadric, GLU_SMOOTH)


# --- Ovoz (fayllarsiz, Python bilan yasalgan effektlar) ---

_MIX_RATE = 22050
SOUND_ON = False
MUTED = False
SOUNDS = {}
ENGINE_CH = []
NITRO_CH = None
SKID_CH = None


def _tone(freq, dur, vol=0.5, kind="sine", freq_to=None, release=0.05):
    n = max(1, int(_MIX_RATE * dur))
    nr = max(1, int(_MIX_RATE * release))
    out = []
    phase = 0.0
    for i in range(n):
        t = i / float(n)
        f = freq if freq_to is None else freq + (freq_to - freq) * t
        phase += math.tau * f / _MIX_RATE
        if kind == "square":
            s = 1.0 if math.sin(phase) >= 0 else -1.0
        elif kind == "saw":
            s = sum(math.sin(phase * k) / k for k in range(1, 7)) * 0.55
        else:
            s = math.sin(phase)
        env = 1.0
        if i < nr:
            env = i / float(nr)
        elif i > n - nr:
            env = (n - i) / float(nr)
        out.append(s * env * vol)
    return out


def _noise(dur, vol=0.5, decay=5.0, lowpass=0.22):
    n = max(1, int(_MIX_RATE * dur))
    out = []
    prev = 0.0
    for i in range(n):
        prev += (random.uniform(-1.0, 1.0) - prev) * lowpass
        env = math.exp(-decay * i / float(n)) * (1.0 - i / float(n))
        out.append(prev * env * vol * 2.2)
    return out


def _seq(parts, gap=0.0):
    out = []
    pad = [0.0] * int(_MIX_RATE * gap)
    for p in parts:
        out.extend(p)
        if gap > 0:
            out.extend(pad)
    return out


def _engine_loop(freq, vol=0.5):
    n = max(64, int(round(_MIX_RATE * 2.0 / freq)))
    out = []
    for i in range(n):
        ph = math.tau * i * 2.0 / n
        s = (math.sin(ph) + 0.5 * math.sin(2 * ph) + 0.3 * math.sin(3 * ph) + 0.15 * math.sin(4 * ph)) * 0.55
        out.append(s * vol)
    return out


def _whoosh_loop():
    n = int(_MIX_RATE * 0.25)
    freqs = [172.0, 232.0, 312.0, 420.0, 560.0, 732.0]
    out = []
    for i in range(n):
        t = i / float(_MIX_RATE)
        s = sum(math.sin(math.tau * fr * t + k) for k, fr in enumerate(freqs)) / len(freqs)
        out.append(s * 0.9)
    return out


def _skid_loop():
    n = int(_MIX_RATE * 0.25)
    freqs = [1400.0, 1580.0, 1732.0, 1912.0, 2120.0, 2344.0]
    out = []
    for i in range(n):
        t = i / float(_MIX_RATE)
        s = sum(math.sin(math.tau * fr * t + k * 1.7) for k, fr in enumerate(freqs)) / len(freqs)
        mod = 0.6 + 0.4 * math.sin(math.tau * 28.0 * t)
        out.append(s * mod)
    return out


def _to_sound(samples):
    import array
    import io
    import wave
    buf = io.BytesIO()
    w = wave.open(buf, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(_MIX_RATE)
    data = array.array("h", (int(max(-1.0, min(1.0, s)) * 23000) for s in samples))
    w.writeframes(data.tobytes())
    w.close()
    buf.seek(0)
    return pygame.mixer.Sound(file=buf)


def init_sounds():
    global SOUND_ON
    try:
        pygame.mixer.quit()
        pygame.mixer.init(_MIX_RATE, -16, 1, 512)
        pygame.mixer.set_num_channels(16)
        SOUNDS["move"] = _to_sound(_tone(720, 0.055, 0.35, release=0.03))
        SOUNDS["select"] = _to_sound(_seq([_tone(660, 0.07, 0.4), _tone(990, 0.11, 0.4)]))
        SOUNDS["back"] = _to_sound(_tone(480, 0.1, 0.35, freq_to=320))
        SOUNDS["beep"] = _to_sound(_tone(520, 0.16, 0.5))
        SOUNDS["go"] = _to_sound(_tone(1040, 0.38, 0.55))
        SOUNDS["gate"] = _to_sound(_seq([_tone(660, 0.07, 0.45), _tone(880, 0.07, 0.45), _tone(1320, 0.14, 0.45)]))
        SOUNDS["pickup"] = _to_sound(_seq([_tone(990, 0.06, 0.4), _tone(1320, 0.1, 0.4)]))
        SOUNDS["crash"] = _to_sound(_seq([_noise(0.32, 0.55, decay=5.0, lowpass=0.18),
                                          _tone(90, 0.2, 0.45, freq_to=45, release=0.15)]))
        SOUNDS["nitro"] = _to_sound(_noise(0.5, 0.35, decay=1.5, lowpass=0.55))
        SOUNDS["nitro_loop"] = _to_sound(_whoosh_loop())
        SOUNDS["skid"] = _to_sound(_skid_loop())
        SOUNDS["win"] = _to_sound(_seq([_tone(523, 0.12, 0.45), _tone(659, 0.12, 0.45),
                                        _tone(784, 0.12, 0.45), _tone(1047, 0.32, 0.45, release=0.12)]))
        SOUNDS["lose"] = _to_sound(_seq([_tone(392, 0.16, 0.45), _tone(311, 0.16, 0.45),
                                         _tone(233, 0.34, 0.45, freq_to=180)]))
        SOUNDS["buy"] = _to_sound(_seq([_tone(880, 0.06, 0.4), _tone(1320, 0.06, 0.4), _tone(1760, 0.12, 0.4)]))
        SOUNDS["engine_lo"] = _to_sound(_engine_loop(48))
        SOUNDS["engine_mid"] = _to_sound(_engine_loop(92))
        SOUNDS["engine_hi"] = _to_sound(_engine_loop(150))
        SOUND_ON = True
        _start_loops()
    except Exception:
        SOUND_ON = False
        SOUNDS.clear()
        ENGINE_CH.clear()


def _start_loops():
    global NITRO_CH, SKID_CH
    if not SOUND_ON:
        return
    ENGINE_CH.clear()
    for idx, name in ((1, "engine_lo"), (2, "engine_mid"), (3, "engine_hi")):
        ch = pygame.mixer.Channel(idx)
        ch.play(SOUNDS[name], loops=-1)
        ch.set_volume(0.0)
        ENGINE_CH.append(ch)
    NITRO_CH = pygame.mixer.Channel(4)
    NITRO_CH.play(SOUNDS["nitro_loop"], loops=-1)
    NITRO_CH.set_volume(0.0)
    SKID_CH = pygame.mixer.Channel(5)
    SKID_CH.play(SOUNDS["skid"], loops=-1)
    SKID_CH.set_volume(0.0)


def play_sound(name, vol=1.0):
    if not SOUND_ON or MUTED:
        return
    s = SOUNDS.get(name)
    if s is None:
        return
    try:
        s.set_volume(clamp(vol, 0.0, 1.0))
        s.play()
    except Exception:
        pass


def toggle_mute():
    global MUTED
    MUTED = not MUTED
    if not SOUND_ON:
        return
    if MUTED:
        pygame.mixer.stop()
    else:
        _start_loops()


def set_engine_volume(frac):
    if not SOUND_ON or len(ENGINE_CH) < 3:
        return
    f = clamp(frac, 0.0, 1.0)
    lo = max(0.0, 1.0 - f * 2.4)
    mid = max(0.0, 1.0 - abs(f - 0.55) * 2.6)
    hi = max(0.0, (f - 0.5) * 2.0)
    m = 0.0 if MUTED else 1.0
    try:
        ENGINE_CH[0].set_volume(lo * 0.34 * m)
        ENGINE_CH[1].set_volume(mid * 0.28 * m)
        ENGINE_CH[2].set_volume(hi * 0.24 * m)
    except Exception:
        pass


def update_audio(g):
    if not SOUND_ON:
        return
    if g is None or MUTED:
        return
    car = g["car"]
    frac = abs(car["speed"]) / max(1.0, g["stats"]["vmax"])
    set_engine_volume(frac)
    if NITRO_CH is not None:
        try:
            NITRO_CH.set_volume(0.32 if g.get("nitro_on") else 0.0)
        except Exception:
            pass
    if SKID_CH is not None:
        try:
            skid = min(0.3, g.get("drift", 0.0) * 0.03) if g.get("sport") else 0.0
            SKID_CH.set_volume(skid)
        except Exception:
            pass


def silence_audio():
    if not SOUND_ON:
        return
    for ch in ENGINE_CH:
        try:
            ch.set_volume(0.0)
        except Exception:
            pass
    if NITRO_CH is not None:
        try:
            NITRO_CH.set_volume(0.0)
        except Exception:
            pass
    if SKID_CH is not None:
        try:
            SKID_CH.set_volume(0.0)
        except Exception:
            pass


def make_font(size, bold=True, symbol=False):
    name = "segoeuisymbol" if symbol else "segoeui"
    try:
        f = pygame.font.SysFont(name, size, bold=bold)
        if f is not None:
            return f
    except Exception:
        pass
    return pygame.font.SysFont(None, size, bold=bold)


FONT_BIG = make_font(62)
FONT_TITLE = make_font(44)
FONT_MED = make_font(28)
FONT_SMALL = make_font(20)
FONT_TINY = make_font(16)
FONT_HEART = make_font(26, symbol=True)
FONT_DIGIT = make_font(84)
FONT_SPEED = make_font(46)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def dist2(ax, az, bx, bz):
    return math.hypot(ax - bx, az - bz)


def surf_bytes(surf):
    fn = getattr(pygame.image, "tobytes", None) or pygame.image.tostring
    return fn(surf, "RGBA", True)


def surface_to_tex(surf):
    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surf.get_width(), surf.get_height(), 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, surf_bytes(surf))
    return tex


def make_digit_texture(number):
    surf = pygame.Surface((128, 128), pygame.SRCALPHA)
    txt = FONT_DIGIT.render(str(number), True, (255, 255, 255))
    dark = FONT_DIGIT.render(str(number), True, (20, 20, 20))
    rect = txt.get_rect(center=(64, 64))
    for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (2, -2), (-2, 2)):
        surf.blit(dark, rect.move(ox, oy))
    surf.blit(txt, rect)
    return surface_to_tex(surf)


DIGIT_TEX = {}


def build_digit_textures():
    for n in range(1, 11):
        DIGIT_TEX[n] = make_digit_texture(n)


# --- 3D primitivlar ---

def draw_box(w, h, d, color):
    x, y, z = w / 2.0, h / 2.0, d / 2.0
    glColor3f(*color)
    glBegin(GL_QUADS)
    glNormal3f(1, 0, 0)
    glVertex3f(x, -y, -z); glVertex3f(x, -y, z); glVertex3f(x, y, z); glVertex3f(x, y, -z)
    glNormal3f(-1, 0, 0)
    glVertex3f(-x, -y, z); glVertex3f(-x, -y, -z); glVertex3f(-x, y, -z); glVertex3f(-x, y, z)
    glNormal3f(0, 1, 0)
    glVertex3f(-x, y, -z); glVertex3f(x, y, -z); glVertex3f(x, y, z); glVertex3f(-x, y, z)
    glNormal3f(0, -1, 0)
    glVertex3f(-x, -y, z); glVertex3f(x, -y, z); glVertex3f(x, -y, -z); glVertex3f(-x, -y, -z)
    glNormal3f(0, 0, 1)
    glVertex3f(-x, -y, z); glVertex3f(x, -y, z); glVertex3f(x, y, z); glVertex3f(-x, y, z)
    glNormal3f(0, 0, -1)
    glVertex3f(x, -y, -z); glVertex3f(-x, -y, -z); glVertex3f(-x, y, -z); glVertex3f(x, y, -z)
    glEnd()


def draw_shadow(x, z, radius):
    glDisable(GL_LIGHTING)
    glColor4f(0.0, 0.0, 0.0, 0.30)
    glPushMatrix()
    glTranslatef(x, 0.02, z)
    glScalef(radius, 1.0, radius)
    glRotatef(-90, 1, 0, 0)
    gluDisk(quadric, 0.0, 1.0, 18, 1)
    glPopMatrix()
    glEnable(GL_LIGHTING)


def draw_wheel(wx, wy, wz, r, width, spin_deg):
    tire = (0.055, 0.055, 0.06)
    glPushMatrix()
    glTranslatef(wx, wy, wz)
    glRotatef(90, 0, 0, 1)
    glTranslatef(0, 0, -width / 2.0)
    glColor3f(*tire)
    gluCylinder(quadric, r, r, width, 14, 1)
    glPushMatrix(); glRotatef(180, 1, 0, 0); gluDisk(quadric, 0.0, r, 14, 1); glPopMatrix()
    glTranslatef(0, 0, width)
    gluDisk(quadric, 0.0, r, 14, 1)
    glPopMatrix()
    # Metall disk va aylanadigan gupchaklar
    rim = (0.70, 0.72, 0.76)
    for side in (-1, 1):
        glPushMatrix()
        glTranslatef(wx + side * (width / 2.0 + 0.012), wy, wz)
        glRotatef(90 * side, 0, 1, 0)
        glColor3f(*rim)
        gluDisk(quadric, 0.0, r * 0.64, 12, 1)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(wx + side * (width / 2.0 + 0.022), wy, wz)
        glRotatef(spin_deg, 1, 0, 0)
        for _ in range(3):
            draw_box(0.02, r * 1.03, 0.085, (0.25, 0.26, 0.28))
            glRotatef(60, 1, 0, 0)
        draw_box(0.03, r * 0.30, r * 0.30, (0.82, 0.84, 0.88))
        glPopMatrix()


def _ring(z, yt, wb, wt, y0):
    ym = y0 + (yt - y0) * 0.48
    return [(-wb, y0, z), (wb, y0, z), (wb, ym, z), (wt, yt, z), (-wt, yt, z), (-wb, ym, z)]


def _quad(p1, p2, p3, p4, color):
    ux, uy, uz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    vx, vy, vz = p4[0] - p1[0], p4[1] - p1[1], p4[2] - p1[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    glNormal3f(nx / ln, ny / ln, nz / ln)
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex3f(*p1); glVertex3f(*p2); glVertex3f(*p3); glVertex3f(*p4)
    glEnd()


def _cap(ring_pts, color):
    p1, p2, p3 = ring_pts[0], ring_pts[1], ring_pts[2]
    ux, uy, uz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
    vx, vy, vz = p3[0] - p1[0], p3[1] - p1[1], p3[2] - p1[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    glNormal3f(nx / ln, ny / ln, nz / ln)
    glColor3f(*color)
    glBegin(GL_POLYGON)
    for p in ring_pts:
        glVertex3f(*p)
    glEnd()


def draw_vehicle_at(x, z, heading_deg, car, tun, wheel_deg):
    st = STYLES[car["style"]]
    paint_idx = tun.get("paint")
    if paint_idx is None:
        paint_idx = car["paint"]
    paint = PAINTS[int(paint_idx) % len(PAINTS)][1]
    L = st["length"]
    bottom = st["bottom"]
    prof = st["profile"]
    wr = st["wheel_r"]
    dark = (0.05, 0.05, 0.06)
    glass = (0.28, 0.44, 0.58)

    glPushMatrix()
    glTranslatef(x, 0.0, z)
    glRotatef(heading_deg, 0, 1, 0)

    # G'ildiraklar
    wx_off = max(p[2] for p in prof) - 0.09
    for sz in (-L * 0.31, L * 0.31):
        for sx in (-wx_off, wx_off):
            draw_wheel(sx, wr, sz, wr, 0.27, wheel_deg)

    # Pastki qora pol
    glPushMatrix(); glTranslatef(0, bottom - 0.045, 0); draw_box(wx_off * 2.02, 0.14, L * 0.98, dark); glPopMatrix()

    # Korpus: kesimlarni ulash
    rails = [_ring(zn * L, yt, wb, wt, bottom) for zn, yt, wb, wt in prof]
    for a, b in zip(rails, rails[1:]):
        for i in range(6):
            j = (i + 1) % 6
            _quad(a[i], a[j], b[j], b[i], paint)
    _cap(rails[0], paint)
    _cap(rails[-1], paint)

    # Oynalar: qiya old/orqa oynalar
    for (za, yta, wba, wta), (zb, ytb, wbb, wtb) in zip(prof, prof[1:]):
        dz = (zb - za) * L
        dy = ytb - yta
        slope_len = math.hypot(dz, dy)
        if slope_len < 0.05:
            continue
        if abs(dy) / slope_len > 0.42:
            za2, zb2 = za * L, zb * L
            off = 0.014
            hw_a, hw_b = wta * 0.84, wtb * 0.84
            _quad((-hw_a, yta + off, za2), (hw_a, yta + off, za2),
                  (hw_b, ytb + off, zb2), (-hw_b, ytb + off, zb2), glass)

    # Yon oynalar
    shoulder = prof[0][1] + 0.10
    cab = [p for p in prof if p[1] > shoulder + 0.18]
    if len(cab) >= 2:
        z1 = cab[0][0] * L + 0.05
        z2 = cab[-1][0] * L - 0.05
        ylo = shoulder + 0.12
        yhi = min(cab[0][1], cab[-1][1]) - 0.05
        if z2 - z1 > 0.15 and yhi - ylo > 0.08:
            hw = max(p[2] for p in cab) + 0.012
            for sx in (-1, 1):
                _quad((sx * hw, ylo, z1), (sx * hw, yhi, z1),
                      (sx * hw, yhi, z2), (sx * hw, ylo, z2), glass)

    # Chiroqlar, panjara, raqam
    fz = L * 0.5
    _, yt_f, wb_f, wt_f = prof[-1]
    _, yt_r, wb_r, wt_r = prof[0]
    ly = max(bottom + 0.14, yt_f - 0.12)
    ly2 = max(bottom + 0.14, yt_r - 0.12)
    for sx in (-1, 1):
        glPushMatrix(); glTranslatef(sx * wt_f * 0.60, ly, fz - 0.005); draw_box(0.27, 0.12, 0.07, (1.0, 0.94, 0.58)); glPopMatrix()
        glPushMatrix(); glTranslatef(sx * wt_r * 0.58, ly2, -fz + 0.005); draw_box(0.28, 0.13, 0.07, (0.92, 0.12, 0.10)); glPopMatrix()
    glPushMatrix(); glTranslatef(0, ly - 0.02, fz + 0.005); draw_box(wt_f * 0.72, 0.13, 0.05, dark); glPopMatrix()
    glPushMatrix(); glTranslatef(0, bottom + 0.12, fz + 0.01); draw_box(0.34, 0.09, 0.04, (0.90, 0.90, 0.86)); glPopMatrix()

    # Yon ko'zgular
    z_m = cab[-1][0] * L + 0.10 if cab else 0.2 * L
    if cab:
        for sx in (-1, 1):
            glPushMatrix(); glTranslatef(sx * (max(p[2] for p in cab) + 0.11), shoulder + 0.16, z_m)
            draw_box(0.12, 0.09, 0.17, paint)
            glPopMatrix()

    # Sport spoileri
    if st.get("spoiler"):
        sy = prof[1][1] + 0.26
        for sx in (-0.40, 0.40):
            glPushMatrix(); glTranslatef(sx, prof[1][1] + 0.12, -L * 0.44); draw_box(0.10, 0.28, 0.16, dark); glPopMatrix()
        glPushMatrix(); glTranslatef(0, sy, -L * 0.44); draw_box(wb_r * 1.7, 0.08, 0.40, paint); glPopMatrix()

    # Tom bog'lami (SUV)
    if st.get("rack"):
        glPushMatrix(); glTranslatef(0, prof[3][1] + 0.07, -0.02 * L); draw_box(max(p[3] for p in prof) * 1.25, 0.09, L * 0.48, dark); glPopMatrix()

    glPopMatrix()


def draw_rock(rock):
    x, z, r, shade = rock
    draw_shadow(x, z, r * 1.05)
    glPushMatrix()
    glTranslatef(x, r * 0.55, z)
    glScalef(r, r * 0.8, r)
    glColor3f(shade, shade * 0.98, shade * 0.92)
    gluSphere(quadric, 1.0, 12, 8)
    glPopMatrix()


def draw_billboard(tex, x, y, z, size, eye):
    yaw = math.degrees(math.atan2(eye[0] - x, eye[2] - z))
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(yaw, 0, 1, 0)
    glDisable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex)
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex3f(-size, -size, 0)
    glTexCoord2f(1, 0); glVertex3f(size, -size, 0)
    glTexCoord2f(1, 1); glVertex3f(size, size, 0)
    glTexCoord2f(0, 1); glVertex3f(-size, size, 0)
    glEnd()
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glPopMatrix()


def draw_beacon(x, z, number, is_next, t, eye):
    draw_shadow(x, z, 1.2)
    if is_next:
        draw_shadow(x, z, 2.2)
        glDisable(GL_LIGHTING)
        glColor4f(1.0, 0.78, 0.15, 0.30)
        glPushMatrix()
        glTranslatef(x, 0.03, z)
        glRotatef(-90, 1, 0, 0)
        gluDisk(quadric, 0.8, 2.1, 24, 1)
        glPopMatrix()
        # Yorqin ustun
        glPushMatrix()
        glTranslatef(x, 0.0, z)
        glColor4f(1.0, 0.80, 0.20, 0.34)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(quadric, 1.25, 1.25, 7.0, 18, 1)
        glPopMatrix()
        glEnable(GL_LIGHTING)
    else:
        glDisable(GL_LIGHTING)
        glColor4f(0.45, 0.62, 0.70, 0.26)
        glPushMatrix()
        glTranslatef(x, 0.0, z)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(quadric, 1.0, 1.0, 4.5, 14, 1)
        glPopMatrix()
        glEnable(GL_LIGHTING)
    tex = DIGIT_TEX.get(number)
    if tex is not None:
        draw_billboard(tex, x, 4.2 if is_next else 3.6, z, 0.72 if is_next else 0.52, eye)


def draw_pickup(index, x, z, is_next, t, eye):
    bob = math.sin(t * 3.0 + index) * 0.18
    draw_shadow(x, z, 0.75)
    glPushMatrix()
    glTranslatef(x, 1.15 + bob, z)
    glRotatef(t * 80.0 + index * 35.0, 0, 1, 0)
    glRotatef(35.0, 1, 0, 0)
    draw_box(0.95, 0.95, 0.95, (1.0, 0.76, 0.12) if is_next else (0.48, 0.58, 0.62))
    glPopMatrix()
    tex = DIGIT_TEX.get(index + 1)
    if tex is not None:
        draw_billboard(tex, x, 2.55 + bob, z, 0.62 if is_next else 0.5, eye)


def _flat_quad(x1, z1, x2, z2, y, color):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glVertex3f(x1, y, z1); glVertex3f(x1, y, z2)
    glVertex3f(x2, y, z2); glVertex3f(x2, y, z1)
    glEnd()


def draw_world(map_idx, map_def, cx, cz):
    ext = WORLD_HALF + 30.0
    glColor3f(*map_def["ground"])
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glVertex3f(-ext, 0, -ext); glVertex3f(ext, 0, -ext)
    glVertex3f(ext, 0, ext); glVertex3f(-ext, 0, ext)
    glEnd()

    glDisable(GL_LIGHTING)
    view = 115.0
    if map_idx == 2:
        asphalt = (0.10, 0.105, 0.12)
        kerb = (0.42, 0.43, 0.46)
        yellow = (0.95, 0.80, 0.20)
        roads = [-3 * ROAD_STEP, -2 * ROAD_STEP, -ROAD_STEP, 0.0, ROAD_STEP, 2 * ROAD_STEP, 3 * ROAD_STEP]
        # Gorizontal ko'chalar (z = const)
        for rr in roads:
            if abs(rr - cz) < view:
                _flat_quad(cx - view, rr - ROAD_HALF, cx + view, rr + ROAD_HALF, 0.02, asphalt)
                _flat_quad(cx - view, rr - ROAD_HALF - 0.6, cx + view, rr - ROAD_HALF, 0.03, kerb)
                _flat_quad(cx - view, rr + ROAD_HALF, cx + view, rr + ROAD_HALF + 0.6, 0.03, kerb)
                d = math.floor((cx - view) / 7.0) * 7.0
                while d < cx + view:
                    mid_x = d + 0.8
                    if not any(abs(mid_x - rx) < ROAD_HALF + 1.5 for rx in roads):
                        _flat_quad(d, rr - 0.13, d + 1.6, rr + 0.13, 0.035, yellow)
                    d += 7.0
        # Vertikal ko'chalar (x = const)
        for rr in roads:
            if abs(rr - cx) < view:
                _flat_quad(rr - ROAD_HALF, cz - view, rr + ROAD_HALF, cz + view, 0.025, asphalt)
                _flat_quad(rr - ROAD_HALF - 0.6, cz - view, rr - ROAD_HALF, cz + view, 0.03, kerb)
                _flat_quad(rr + ROAD_HALF, cz - view, rr + ROAD_HALF + 0.6, cz + view, 0.03, kerb)
                d = math.floor((cz - view) / 7.0) * 7.0
                while d < cz + view:
                    mid_z = d + 0.8
                    if not any(abs(mid_z - rz) < ROAD_HALF + 1.5 for rz in roads):
                        _flat_quad(rr - 0.13, d, rr + 0.13, d + 1.6, 0.035, yellow)
                    d += 7.0
    elif map_idx == 1:
        glColor3f(*map_def["line"])
        glBegin(GL_LINES)
        g = math.floor((cx - view) / 4.0) * 4.0
        while g < cx + view:
            glVertex3f(g, 0.02, cz - view); glVertex3f(g, 0.02, cz + view)
            g += 4.0
        g = math.floor((cz - view) / 4.0) * 4.0
        while g < cz + view:
            glVertex3f(cx - view, 0.02, g); glVertex3f(cx + view, 0.02, g)
            g += 4.0
        glEnd()
    else:
        glColor3f(*map_def["line"])
        glBegin(GL_LINES)
        g = math.floor((cx - view) / 5.0) * 5.0
        while g < cx + view:
            glVertex3f(g, 0.025, cz - view); glVertex3f(g, 0.025, cz + view)
            g += 5.0
        g = math.floor((cz - view) / 5.0) * 5.0
        while g < cz + view:
            glVertex3f(cx - view, 0.025, g); glVertex3f(cx + view, 0.025, g)
            g += 5.0
        glEnd()
    glEnable(GL_LIGHTING)

    # Chegara devorlari
    h, t = 0.9, 0.8
    edge = WORLD_HALF + t / 2.0
    wc = map_def["wall"]
    span = WORLD_HALF * 2 + t * 2
    glPushMatrix(); glTranslatef(0, h / 2, -edge); draw_box(span, h, t, wc); glPopMatrix()
    glPushMatrix(); glTranslatef(0, h / 2, edge); draw_box(span, h, t, wc); glPopMatrix()
    glPushMatrix(); glTranslatef(-edge, h / 2, 0); draw_box(t, h, span, wc); glPopMatrix()
    glPushMatrix(); glTranslatef(edge, h / 2, 0); draw_box(t, h, span, wc); glPopMatrix()


# --- 2D chizish ---

def draw_2d_quad(tex, x, y, w, h):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, SCREEN_W, SCREEN_H, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_FOG)
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex)
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex2f(x, y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 0); glVertex2f(x, y + h)
    glEnd()
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_FOG)
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()


def text(surf, s, x, y, font, color=(255, 255, 255), center=False):
    img = font.render(s, True, color)
    rect = img.get_rect(center=(x, y)) if center else img.get_rect(topleft=(x, y))
    surf.blit(img, rect)
    return rect


def bar(surf, x, y, w, h, frac, color, bg=(60, 65, 75)):
    pygame.draw.rect(surf, bg, (x, y, w, h), border_radius=h // 2)
    fw = int(w * clamp(frac, 0.0, 1.0))
    if fw > 2:
        pygame.draw.rect(surf, color, (x, y, fw, h), border_radius=h // 2)


# --- Daraja yasash ---

# --- Xarita dekoratsiyalari ---

def make_props(map_idx, rocks, targets, boxes, parks):
    rnd = random.Random(1000 + map_idx * 77)
    props = []

    def clear_spot(x, z, m, min_prop_gap=1.2):
        if dist2(x, z, 0.0, 0.0) < 5.0 + m:
            return False
        if any(dist2(x, z, p["x"], p["z"]) < p["m"] + m + min_prop_gap for p in props):
            return False
        if any(abs(x - b["x"]) < b["w"] / 2.0 + m + 0.6 and abs(z - b["z"]) < b["d"] / 2.0 + m + 0.6 for b in boxes):
            return False
        return True

    if map_idx == 2:
        # Ko'cha chiroqlari (ko'chalar bo'ylab)
        for k in range(-3, 4):
            rr = k * ROAD_STEP
            along = -176.0 + (k % 3) * 3.0
            while along <= 176.0:
                idx = 0
                for (lx, lz, rot) in (
                    (along, rr + ROAD_HALF + 0.9, 90.0),
                    (along + 14.0, rr - ROAD_HALF - 0.9, -90.0),
                    (rr + ROAD_HALF + 0.9, along, 180.0),
                    (rr - ROAD_HALF - 0.9, along + 14.0, 0.0),
                ):
                    props.append({"kind": "lamp", "x": lx, "z": lz, "m": 0.6, "s": 1.0,
                                  "rot": rot, "cr": 0.22})
                along += 28.0
        # Skameykalar
        for _ in range(55):
            k = rnd.randint(-3, 3)
            rr = k * ROAD_STEP
            along = rnd.uniform(-WORLD_HALF + 8, WORLD_HALF - 8)
            if rnd.random() < 0.5:
                x = along
                z = rr + (ROAD_HALF + 2.2) * rnd.choice((-1, 1))
                rot = 0.0
            else:
                x = rr + (ROAD_HALF + 2.2) * rnd.choice((-1, 1))
                z = along
                rot = 90.0
            if not clear_spot(x, z, 0.9, 0.8):
                continue
            props.append({"kind": "bench", "x": x, "z": z, "m": 0.9, "s": 1.0, "rot": rot, "cr": 0.55})
        # Bog'lardagi daraxtlar
        for (px, pz) in parks:
            for _ in range(6):
                x = px + rnd.uniform(-16, 16)
                z = pz + rnd.uniform(-16, 16)
                if not clear_spot(x, z, 1.0, 0.8):
                    continue
                props.append({"kind": "tree", "x": x, "z": z, "m": 1.0, "s": rnd.uniform(0.9, 1.3),
                              "rot": rnd.uniform(0, 360), "cr": 0.38})
        return props

    if map_idx == 0:
        kinds = [("tree", 170), ("bush", 100)]
    else:
        kinds = [("cactus", 120), ("drybush", 80), ("dune", 50)]
    radii = {"tree": 1.0, "bush": 0.7, "cactus": 0.8, "drybush": 0.6, "dune": 3.0}
    collide = {"tree": 0.38, "cactus": 0.35}
    for kind, count in kinds:
        placed = 0
        tries = 0
        while placed < count and tries < 20000:
            tries += 1
            x = rnd.uniform(-WORLD_HALF + 2.5, WORLD_HALF - 2.5)
            z = rnd.uniform(-WORLD_HALF + 2.5, WORLD_HALF - 2.5)
            m = radii[kind]
            if kind == "dune":
                if abs(x) < WORLD_HALF - 6 and abs(z) < WORLD_HALF - 6:
                    continue
            elif abs(x) < 5.0 or abs(z) < 5.0:
                continue
            if not clear_spot(x, z, m, 1.2):
                continue
            if any(dist2(x, z, ox, oz) < r + m for ox, oz, r, _ in rocks):
                continue
            if any(dist2(x, z, ox, oz) < 3.0 + m for ox, oz in targets):
                continue
            props.append({"kind": kind, "x": x, "z": z, "m": m, "s": rnd.uniform(0.85, 1.3),
                          "rot": rnd.uniform(0, 360), "cr": collide.get(kind, 0.0)})
            placed += 1
    return props


def make_buildings():
    rnd = random.Random(777)
    cols = [(0.32, 0.34, 0.40), (0.40, 0.36, 0.32), (0.26, 0.30, 0.36), (0.38, 0.38, 0.42),
            (0.30, 0.33, 0.30), (0.36, 0.32, 0.36)]
    blocks = [-150.0, -90.0, -30.0, 30.0, 90.0, 150.0]
    builds = []
    parks = []
    for bx in blocks:
        for bz in blocks:
            if abs(bx) < 30 and abs(bz) < 30:
                continue  # markaz bo'sh
            if rnd.random() < 0.14:
                parks.append((bx, bz))
                continue
            for sx in (-11.0, 11.0):
                for sz in (-11.0, 11.0):
                    if rnd.random() < 0.12:
                        continue
                    w = rnd.uniform(12.5, 19.0)
                    d = rnd.uniform(12.5, 19.0)
                    h = rnd.uniform(8.0, 30.0)
                    x = bx + sx + rnd.uniform(-1.2, 1.2)
                    z = bz + sz + rnd.uniform(-1.2, 1.2)
                    # Derazalar
                    windows = []
                    cols_n = max(1, int((w - 1.5) / 1.6))
                    rows_n = max(1, int((h - 2.0) / 1.9))
                    for cc in range(cols_n):
                        for rr in range(rows_n):
                            if rnd.random() < 0.82:
                                windows.append((cc, rr, rnd.random() < 0.55))
                    # Qaysi tomonlarga deraza chizamiz: ko'cha tomonga qaragan 2 tomon
                    builds.append({"x": x, "z": z, "w": w, "d": d, "h": h, "col": rnd.choice(cols),
                                   "windows": windows, "cols": cols_n, "rows": rows_n})
    return builds, parks


def draw_building(b):
    x, z, w, d, h = b["x"], b["z"], b["w"], b["d"], b["h"]
    glPushMatrix(); glTranslatef(x, h / 2.0, z); draw_box(w, h, d, b["col"]); glPopMatrix()
    glPushMatrix(); glTranslatef(x, h + 0.15, z); draw_box(w + 0.3, 0.3, d + 0.3, (0.20, 0.21, 0.25)); glPopMatrix()

    glDisable(GL_LIGHTING)
    cols_n, rows_n = b["cols"], b["rows"]
    span_w, span_d = w, d
    mu_w = (span_w - cols_n * 1.6) / 2.0 + 0.4
    mu_d = (span_d - cols_n * 1.6) / 2.0 + 0.4
    margin_v = 1.3
    lit_col = (1.0, 0.86, 0.48)
    dark_col = (0.10, 0.13, 0.18)
    glBegin(GL_QUADS)
    for (cc, rr, lit) in b["windows"]:
        glColor3f(*(lit_col if lit else dark_col))
        u0 = -span_w / 2.0 + mu_w + cc * 1.6
        u1 = u0 + 1.0
        v0 = margin_v + rr * 1.9
        v1 = v0 + 1.15
        # Old (+z) va orqa (-z)
        for zf in (z + d / 2.0 + 0.03, z - d / 2.0 - 0.03):
            glVertex3f(x + u0, v0, zf); glVertex3f(x + u1, v0, zf)
            glVertex3f(x + u1, v1, zf); glVertex3f(x + u0, v1, zf)
        # O'ng (+x) va chap (-x)
        u0d = -span_d / 2.0 + mu_d + cc * 1.6
        u1d = u0d + 1.0
        for xf in (x + w / 2.0 + 0.03, x - w / 2.0 - 0.03):
            glVertex3f(xf, v0, z + u0d); glVertex3f(xf, v0, z + u1d)
            glVertex3f(xf, v1, z + u1d); glVertex3f(xf, v1, z + u0d)
    glEnd()
    glEnable(GL_LIGHTING)


def _cyl_y(x, y, z, r, h, color):
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(-90, 1, 0, 0)
    glColor3f(*color)
    gluCylinder(quadric, r, r, h, 10, 1)
    glPopMatrix()


def draw_prop(p, t):
    kind, x, z, s = p["kind"], p["x"], p["z"], p["s"]
    if kind == "tree":
        draw_shadow(x, z, 1.25 * s)
        glPushMatrix(); glTranslatef(x, 0, z); glScalef(s, s, s)
        _cyl_y(0, 0, 0, 0.18, 1.5, (0.34, 0.23, 0.13))
        for (cy, cr, col) in ((1.9, 0.95, (0.16, 0.42, 0.16)), (2.45, 0.8, (0.20, 0.50, 0.20)), (2.9, 0.6, (0.26, 0.58, 0.24))):
            glPushMatrix(); glTranslatef(0, cy, 0)
            glColor3f(*col); gluSphere(quadric, cr, 12, 9)
            glPopMatrix()
        glPopMatrix()
    elif kind == "bush":
        draw_shadow(x, z, 0.6 * s)
        glPushMatrix(); glTranslatef(x, 0.35 * s, z); glScalef(s, 0.75 * s, s)
        glColor3f(0.20, 0.48, 0.20); gluSphere(quadric, 0.55, 10, 7)
        glPopMatrix()
    elif kind == "dune":
        glPushMatrix(); glTranslatef(x, 0.0, z); glScalef(1.0, 0.22, 1.0)
        glColor3f(0.80, 0.64, 0.38); gluSphere(quadric, 5.0 * s, 16, 8)
        glPopMatrix()
    elif kind == "cactus":
        draw_shadow(x, z, 0.55 * s)
        glPushMatrix(); glTranslatef(x, 0, z); glScalef(s, s, s)
        green = (0.16, 0.46, 0.20)
        darkg = (0.12, 0.36, 0.16)
        _cyl_y(0, 0, 0, 0.22, 1.9, green)
        _cyl_y(-0.48, 1.0, 0, 0.14, 0.5, darkg)
        _cyl_y(-0.48, 0.95, 0, 0.13, 0.85, green)
        _cyl_y(0.44, 0.75, 0, 0.13, 0.45, darkg)
        _cyl_y(0.44, 0.70, 0, 0.12, 0.7, green)
        glPopMatrix()
    elif kind == "drybush":
        draw_shadow(x, z, 0.5 * s)
        glPushMatrix(); glTranslatef(x, 0.3 * s, z); glScalef(s, 0.7 * s, s)
        glColor3f(0.55, 0.46, 0.28); gluSphere(quadric, 0.5, 10, 7)
        glPopMatrix()
    elif kind == "lamp":
        draw_shadow(x, z, 0.5 * s)
        glPushMatrix(); glTranslatef(x, 0, z); glRotatef(p["rot"], 0, 1, 0); glScalef(s, s, s)
        _cyl_y(0, 0, 0, 0.09, 4.6, (0.24, 0.25, 0.28))
        glPushMatrix(); glTranslatef(0.55, 4.55, 0); draw_box(1.15, 0.10, 0.16, (0.24, 0.25, 0.28)); glPopMatrix()
        glDisable(GL_LIGHTING)
        glPushMatrix(); glTranslatef(1.05, 4.40, 0)
        glColor3f(1.0, 0.95, 0.70)
        gluSphere(quadric, 0.20 + 0.02 * math.sin(t * 4 + x), 10, 8)
        glPopMatrix()
        glEnable(GL_LIGHTING)
        glPopMatrix()
    elif kind == "bench":
        draw_shadow(x, z, 0.6 * s)
        glPushMatrix(); glTranslatef(x, 0, z); glRotatef(p["rot"], 0, 1, 0); glScalef(s, s, s)
        glPushMatrix(); glTranslatef(0, 0.45, 0); draw_box(1.4, 0.1, 0.5, (0.45, 0.30, 0.16)); glPopMatrix()
        glPushMatrix(); glTranslatef(0, 0.72, -0.22); draw_box(1.4, 0.42, 0.08, (0.45, 0.30, 0.16)); glPopMatrix()
        for sx in (-0.55, 0.55):
            glPushMatrix(); glTranslatef(sx, 0.22, 0); draw_box(0.1, 0.45, 0.45, (0.16, 0.17, 0.19)); glPopMatrix()
        glPopMatrix()


def near_road(x, z, margin):
    for k in range(-3, 4):
        rr = k * ROAD_STEP
        if abs(x - rr) < ROAD_HALF + margin or abs(z - rr) < ROAD_HALF + margin:
            return True
    return False


def inside_box(b, x, z, margin):
    return abs(x - b["x"]) < b["w"] / 2.0 + margin and abs(z - b["z"]) < b["d"] / 2.0 + margin


def make_rocks(map_idx, map_def, avoid_pts=None, boxes=None):
    rocks = []
    avoid_pts = avoid_pts or []
    boxes = boxes or []
    attempts = 0
    total = map_def["rocks"]
    while len(rocks) < total and attempts < 80000:
        attempts += 1
        r = random.uniform(1.0, 1.9)
        x = random.uniform(-WORLD_HALF + 4.0, WORLD_HALF - 4.0)
        z = random.uniform(-WORLD_HALF + 4.0, WORLD_HALF - 4.0)
        if dist2(x, z, 0.0, 0.0) < 6.5 + r:
            continue
        if map_idx == 2:
            if near_road(x, z, 1.0 + r):
                continue
            if any(inside_box(b, x, z, r + 0.8) for b in boxes):
                continue
        if any(dist2(x, z, ox, oz) < r + orr + 2.6 for ox, oz, orr, _ in rocks):
            continue
        if any(dist2(x, z, ax, az) < r + 2.6 for ax, az in avoid_pts):
            continue
        rocks.append((x, z, r, random.uniform(map_def["rock_lo"], map_def["rock_hi"])))
    return rocks


def make_targets(count, rocks, map_idx, boxes, avoid_pts=None):
    pts = []
    avoid_pts = avoid_pts or []
    boxes = boxes or []
    attempts = 0
    while len(pts) < count and attempts < 40000:
        attempts += 1
        x = random.uniform(-WORLD_HALF + 6.0, WORLD_HALF - 6.0)
        z = random.uniform(-WORLD_HALF + 6.0, WORLD_HALF - 6.0)
        if dist2(x, z, 0.0, 0.0) < 22.0:
            continue
        if any(dist2(x, z, b["x"], b["z"]) < 1 and inside_box(b, x, z, 3.0) for b in boxes):
            continue
        if any(inside_box(b, x, z, 2.6) for b in boxes):
            continue
        if any(dist2(x, z, ox, oz) < orr + 2.6 for ox, oz, orr, _ in rocks):
            continue
        if any(dist2(x, z, ox, oz) < 24.0 for ox, oz in pts):
            continue
        if any(dist2(x, z, ax, az) < 18.0 for ax, az in avoid_pts):
            continue
        pts.append((x, z))
    while len(pts) < count:
        pts.append((random.uniform(-40, 40), random.uniform(-40, 40)))
    return pts


def make_race_route(map_idx, buildings):
    rnd = random.Random()
    if map_idx == 2:
        # Shahar: darvozalar chorrahalarda, marshrut faqat ko'chalar bo'ylab
        coords = [-180.0, -120.0, -60.0, 0.0, 60.0, 120.0, 180.0]
        cur = [0.0, 0.0]
        route = []
        for i in range(10):
            if i % 2 == 0:
                opts = [c for c in coords if 55.0 <= abs(c - cur[0]) <= 190.0]
                if not opts:
                    opts = [c for c in coords if c != cur[0]]
                cur = [rnd.choice(opts), cur[1]]
            else:
                opts = [c for c in coords if 55.0 <= abs(c - cur[1]) <= 190.0]
                if not opts:
                    opts = [c for c in coords if c != cur[1]]
                cur = [cur[0], rnd.choice(opts)]
            route.append((cur[0], cur[1]))
        return route
    route = []
    px, pz = 0.0, 0.0
    tries = 0
    while len(route) < 10 and tries < 40000:
        tries += 1
        ang = rnd.uniform(0.0, math.tau)
        dd = rnd.uniform(30.0, 58.0)
        nx = clamp(px + math.sin(ang) * dd, -WORLD_HALF + 14.0, WORLD_HALF - 14.0)
        nz = clamp(pz + math.cos(ang) * dd, -WORLD_HALF + 14.0, WORLD_HALF - 14.0)
        if dist2(nx, nz, 0.0, 0.0) < 18.0:
            continue
        if any(dist2(nx, nz, ox, oz) < 26.0 for ox, oz in route):
            continue
        if len(route) > 0 and dist2(nx, nz, route[-1][0], route[-1][1]) < 28.0:
            continue
        route.append((nx, nz))
        px, pz = nx, nz
    while len(route) < 10:
        route.append((rnd.uniform(-70, 70), rnd.uniform(-70, 70)))
    return route


def make_opponents(save):
    rnd = random.Random()
    player_vmax = car_physics_stats(CARS[save["car"]], car_tuning(save, save["car"]))["vmax"]
    grid = [(-2.8, 0.0), (2.8, 0.0), (-5.8, 0.0), (5.8, 0.0), (-2.8, -3.6), (2.8, -3.6)]
    ops = []
    for (ox, oz) in grid:
        idx = rnd.randrange(len(CARS))
        while idx == save["car"]:
            idx = rnd.randrange(len(CARS))
        defn = CARS[idx]
        tun = {"engine": 0, "tires": 0, "nitro": 0, "paint": rnd.randrange(len(PAINTS))}
        st = car_physics_stats(defn, tun)
        vmax = player_vmax * rnd.uniform(0.82, 1.02)
        ops.append({
            "car_def": defn, "tun": tun,
            "x": ox, "z": oz, "angle": 0.0, "speed": 0.0,
            "next": 0, "finished": False, "finish_time": 0.0,
            "vmax": vmax, "accel": vmax * 1.15, "turn": 2.7,
            "wheel": 0.0,
        })
    return ops


def start_mission(save, mission_idx):
    mission = MISSIONS[mission_idx]
    mid = mission["id"]
    map_idx = 2 if mid == "city" else save["map"]
    map_def = MAPS[map_idx]
    car = CARS[save["car"]]
    tun = car_tuning(save, save["car"])

    buildings, parks = (make_buildings() if map_idx == 2 else ([], []))

    if mid == "race":
        targets = make_race_route(map_idx, buildings)
        rocks = make_rocks(map_idx, map_def, avoid_pts=targets, boxes=buildings)
    elif mid == "collect":
        targets = make_targets(10, [], map_idx, buildings)
        rocks = make_rocks(map_idx, map_def, avoid_pts=targets, boxes=buildings)
        targets = make_targets(10, rocks, map_idx, buildings)
    else:
        targets = []
        rocks = make_rocks(map_idx, map_def, avoid_pts=[], boxes=buildings)

    props = make_props(map_idx, rocks, targets, buildings, parks)

    opponents = make_opponents(save) if mid == "race" else []
    countdown = 3.2 if mid == "race" else 0.0
    free_mode = mid in ("city", "free")

    return {
        "mission_idx": mission_idx,
        "mission": mission,
        "map": map_def,
        "map_idx": map_idx,
        "car_def": car,
        "tun": tun,
        "stats": car_physics_stats(car, tun),
        "rocks": rocks,
        "props": props,
        "buildings": buildings,
        "targets": targets,
        "opponents": opponents,
        "countdown": countdown,
        "go_timer": 0.0,
        "rank": 1,
        "final_rank": 1,
        "next": 0,
        "lives": 999 if free_mode else 3,
        "time": 0.0,
        "time_limit": 0.0,
        "state": "playing",
        "hit_timer": 0.0,
        "t": 0.0,
        "nitro": 1.0,
        "nitro_empty": False,
        "nitro_on": False,
        "bump_cd": 0.0,
        "sport": bool(save.get("sport", False)),
        "lsx": 0.0,
        "lsz": 0.0,
        "drift": 0.0,
        "wheel_deg": 0.0,
        "coins_earned": 0,
        "dist": 0.0,
        "top_kmh": 0.0,
        "stats_done": False,
        "car": {"x": 0.0, "z": 0.0, "angle": 0.0, "speed": 0.0},
    }


def race_progress(g, px, pz, nxt, finished, ftime):
    if finished:
        return (1, -ftime)
    if nxt < len(g["targets"]):
        tx, tz = g["targets"][nxt]
        return (0, -(nxt * 1000.0 - dist2(px, pz, tx, tz)))
    return (0, 0.0)


def race_rank(g):
    mine = race_progress(g, g["car"]["x"], g["car"]["z"], g["next"], g["next"] >= len(g["targets"]), g.get("finish_time", 0.0))
    better = 0
    for o in g["opponents"]:
        if race_progress(g, o["x"], o["z"], o["next"], o["finished"], o["finish_time"]) > mine:
            better += 1
    return better + 1


def update_opponent(o, g, dt):
    targets = g["targets"]
    if o["finished"] or not targets:
        o["speed"] = max(0.0, o["speed"] - 6.0 * dt)
    else:
        tx, tz = targets[o["next"]]
        dx, dz = tx - o["x"], tz - o["z"]
        d = math.hypot(dx, dz)
        desired = math.atan2(dx, dz)
        diff = (desired - o["angle"] + math.pi) % math.tau - math.pi
        max_turn = o["turn"] * dt
        o["angle"] += clamp(diff, -max_turn, max_turn)
        target_v = o["vmax"] * (1.0 - min(0.60, abs(diff) * 0.55))
        if o["speed"] < target_v:
            o["speed"] = min(target_v, o["speed"] + o["accel"] * dt)
        else:
            o["speed"] = max(target_v, o["speed"] - 14.0 * dt)
        if d < 3.4:
            o["next"] += 1
            if o["next"] >= len(targets):
                o["finished"] = True
                o["finish_time"] = g["time"]
    o["x"] += math.sin(o["angle"]) * o["speed"] * dt
    o["z"] += math.cos(o["angle"]) * o["speed"] * dt
    lim = WORLD_HALF - 1.5
    o["x"] = clamp(o["x"], -lim, lim)
    o["z"] = clamp(o["z"], -lim, lim)
    o["wheel"] += math.degrees(o["speed"] * dt / 0.38)


def update_play(g, dt, held, save):
    if g["state"] != "playing":
        return
    car = g["car"]
    st = g["stats"]
    mid = g["mission"]["id"]

    g["t"] += dt
    if g["hit_timer"] > 0:
        g["hit_timer"] = max(0.0, g["hit_timer"] - dt)

    # Start sanoq: 3-2-1
    if g["bump_cd"] > 0:
        g["bump_cd"] = max(0.0, g["bump_cd"] - dt)
    if g["countdown"] > 0:
        prev = g["countdown"]
        g["countdown"] = max(0.0, g["countdown"] - dt)
        if int(math.ceil(prev)) != int(math.ceil(g["countdown"])) and g["countdown"] > 0.0:
            play_sound("beep")
        if prev > 0.0 and g["countdown"] <= 0.0:
            g["go_timer"] = 1.0
            play_sound("go")
        return
    if g["go_timer"] > 0:
        g["go_timer"] = max(0.0, g["go_timer"] - dt)

    g["time"] += dt

    up = (K_w in held) or (K_UP in held)
    down = (K_s in held) or (K_DOWN in held)
    left = (K_a in held) or (K_LEFT in held)
    right = (K_d in held) or (K_RIGHT in held)
    nitro_key = (K_LSHIFT in held) or (K_RSHIFT in held)
    brake = K_SPACE in held

    nitro_active = False
    if nitro_key and g["nitro"] > 0.02 and not g["nitro_empty"] and abs(car["speed"]) > 1.0:
        nitro_active = True
        if not g.get("nitro_on"):
            play_sound("nitro")
        g["nitro"] = max(0.0, g["nitro"] - dt / st["nitro_cap"])
        if g["nitro"] <= 0.001:
            g["nitro_empty"] = True
    else:
        g["nitro"] = min(1.0, g["nitro"] + dt * 0.22)
        if g["nitro"] > 0.25:
            g["nitro_empty"] = False
    g["nitro_on"] = nitro_active

    vmax = st["vmax"] * (1.32 if nitro_active else 1.0)
    accel = st["accel_speed"] * (1.7 if nitro_active else 1.0)
    rev_max = st["vmax"] * 0.42

    speed = car["speed"]
    if up and not brake:
        speed += accel * dt
    if down and not brake:
        if speed > 0:
            speed -= 24.0 * dt
        else:
            speed -= accel * 0.7 * dt
    if brake:
        # Space - tormoz
        if speed > 0:
            speed = max(0.0, speed - 44.0 * dt)
        elif speed < 0:
            speed = min(0.0, speed + 44.0 * dt)
    if not up and not down and not brake:
        if speed > 0:
            speed = max(0.0, speed - 9.0 * dt)
        elif speed < 0:
            speed = min(0.0, speed + 9.0 * dt)
    speed = clamp(speed, -rev_max, vmax)
    car["speed"] = speed

    steer = (1 if left else 0) - (1 if right else 0)
    sport = bool(g.get("sport", False))
    if steer != 0 and abs(speed) > 0.4:
        direction = 1.0 if speed > 0 else -1.0
        factor = min(1.0, abs(speed) / (st["vmax"] * 0.35))
        car["angle"] += steer * st["turn"] * (1.72 if sport else 1.0) * factor * direction * dt

    fwd_x, fwd_z = math.sin(car["angle"]), math.cos(car["angle"])

    # Sport rejim: drift (mashina yon tomonga sirg'anadi)
    cs, sn = math.cos(car["angle"]), math.sin(car["angle"])
    if sport:
        if steer != 0 and abs(speed) > 5.0:
            sgn = 1.0 if speed >= 0 else -1.0
            k_drift = 0.62 * min(1.0, abs(speed) / (st["vmax"] * 0.45))
            tgt_x = -steer * cs * abs(speed) * k_drift * sgn
            tgt_z = steer * sn * abs(speed) * k_drift * sgn
            k = min(1.0, dt * 4.5)
        else:
            tgt_x = tgt_z = 0.0
            k = min(1.0, dt * (1.7 if abs(speed) > 5.0 else 3.5))
        g["lsx"] += (tgt_x - g["lsx"]) * k
        g["lsz"] += (tgt_z - g["lsz"]) * k
    else:
        g["lsx"] = 0.0
        g["lsz"] = 0.0

    slide = math.hypot(g["lsx"], g["lsz"])
    g["drift"] = slide
    if slide > 0.05:
        speed *= max(0.2, 1.0 - 0.5 * dt * min(1.0, slide / 5.0))
        car["speed"] = speed

    car["x"] += (fwd_x * speed + g["lsx"]) * dt
    car["z"] += (fwd_z * speed + g["lsz"]) * dt

    stl = STYLES[g["car_def"]["style"]]
    g["wheel_deg"] += math.degrees(speed * dt / stl["wheel_r"])

    kmh = abs(speed) * 14.4
    if kmh > g["top_kmh"]:
        g["top_kmh"] = kmh
    g["dist"] += abs(speed) * dt

    lim = WORLD_HALF - 1.3
    if car["x"] < -lim:
        car["x"] = -lim
        car["speed"] *= -0.3
    if car["x"] > lim:
        car["x"] = lim
        car["speed"] *= -0.3
    if car["z"] < -lim:
        car["z"] = -lim
        car["speed"] *= -0.3
    if car["z"] > lim:
        car["z"] = lim
        car["speed"] *= -0.3

    # Binolar bilan to'qnashuv (shahar)
    for b in g["buildings"]:
        hw = b["w"] / 2.0 + 1.05
        hd = b["d"] / 2.0 + 1.05
        dx = car["x"] - b["x"]
        dz = car["z"] - b["z"]
        if abs(dx) < hw and abs(dz) < hd:
            px = hw - abs(dx)
            pz = hd - abs(dz)
            if px < pz:
                car["x"] += px if dx > 0 else -px
            else:
                car["z"] += pz if dz > 0 else -pz
            if abs(car["speed"]) > 6.0 and g["bump_cd"] <= 0.0:
                play_sound("crash", 0.85)
                g["bump_cd"] = 0.45
            car["speed"] *= -0.25

    # Tosh bilan to'qnashuv
    for rx, rz, rr, _ in g["rocks"]:
        if abs(rx - car["x"]) > 4.0 or abs(rz - car["z"]) > 4.0:
            continue
        d = dist2(car["x"], car["z"], rx, rz)
        min_d = rr + 1.0
        if d < min_d and d > 0.001:
            nx, nz = (car["x"] - rx) / d, (car["z"] - rz) / d
            push = min_d - d
            car["x"] += nx * push
            car["z"] += nz * push
            if abs(car["speed"]) > 6.0 and g["bump_cd"] <= 0.0:
                play_sound("crash", 0.9)
                g["bump_cd"] = 0.45
            car["speed"] *= -0.35
            if g["hit_timer"] <= 0 and mid not in ("free", "city"):
                g["hit_timer"] = 1.2
                g["lives"] -= 1
                if g["lives"] <= 0:
                    finish_play(g, "lost", save)

    # Dekoratsiya to'siqlari: daraxt, kaktus, chiroq ustuni, skameyka
    for p in g["props"]:
        if p["cr"] <= 0:
            continue
        if abs(p["x"] - car["x"]) > 3.0 or abs(p["z"] - car["z"]) > 3.0:
            continue
        d = dist2(car["x"], car["z"], p["x"], p["z"])
        min_d = p["cr"] + 0.95
        if d < min_d and d > 0.001:
            nx, nz = (car["x"] - p["x"]) / d, (car["z"] - p["z"]) / d
            push = min_d - d
            car["x"] += nx * push
            car["z"] += nz * push
            if abs(car["speed"]) > 6.0 and g["bump_cd"] <= 0.0:
                play_sound("crash", 0.7)
                g["bump_cd"] = 0.45
            car["speed"] *= -0.3

    # Raqib mashinalar
    if g["opponents"]:
        for o in g["opponents"]:
            update_opponent(o, g, dt)
        for o in g["opponents"]:
            d = dist2(car["x"], car["z"], o["x"], o["z"])
            if d < 2.7 and d > 0.001:
                nx, nz = (car["x"] - o["x"]) / d, (car["z"] - o["z"]) / d
                push = (2.7 - d) / 2.0
                car["x"] += nx * push
                car["z"] += nz * push
                o["x"] -= nx * push
                o["z"] -= nz * push
                if g["bump_cd"] <= 0.0:
                    play_sound("crash", 0.6)
                    g["bump_cd"] = 0.4
                car["speed"] *= 0.7
                o["speed"] *= 0.7
        g["rank"] = race_rank(g)

    # Nishonlarni tekshirish
    if g["state"] == "playing" and len(g["targets"]) > 0 and g["next"] < len(g["targets"]):
        px, pz = g["targets"][g["next"]]
        radius = 2.3 if mid == "collect" else 3.4
        if dist2(car["x"], car["z"], px, pz) < radius:
            g["next"] += 1
            play_sound("pickup" if mid == "collect" else "gate")
            if g["next"] >= len(g["targets"]):
                finish_play(g, "won", save)


def commit_run_stats(g, save):
    if g.get("stats_done"):
        return
    g["stats_done"] = True
    save["top_speed"] = max(int(save.get("top_speed", 0)), int(round(g.get("top_kmh", 0.0))))
    save["distance"] = round(float(save.get("distance", 0.0)) + g.get("dist", 0.0), 1)
    write_save(save)


def finish_play(g, state, save):
    if g["state"] != "playing":
        return
    g["state"] = state
    g["nitro_on"] = False
    g["drift"] = 0.0
    g["lsx"] = 0.0
    g["lsz"] = 0.0
    play_sound("win" if state == "won" else "lose")
    mid = g["mission"]["id"]
    if state == "won":
        if mid == "race":
            g["rank"] = race_rank(g)
            g["final_rank"] = g["rank"]
            pos = max(1, min(len(RACE_REWARD), g["rank"]))
            reward = RACE_REWARD[pos - 1]
            if pos == 1:
                save["wins"] = int(save.get("wins", 0)) + 1
            best = save["best"].get("race")
            if best is None or g["time"] < best:
                save["best"]["race"] = round(g["time"], 2)
            bpos = save["best"].get("race_pos")
            if bpos is None or pos < int(bpos):
                save["best"]["race_pos"] = pos
        else:
            reward = REWARD.get(mid, 0) + (5 if g["lives"] == 3 else 0)
            best = save["best"].get(mid)
            if best is None or g["time"] < best:
                save["best"][mid] = round(g["time"], 2)
        g["coins_earned"] = reward
        save["coins"] += reward
        save["missions_done"] = int(save.get("missions_done", 0)) + 1
    commit_run_stats(g, save)
    write_save(save)


# --- HUD ---

def build_hud_surface(g, save, t):
    surf = pygame.Surface((SCREEN_W, 64), pygame.SRCALPHA)
    pygame.draw.rect(surf, (0, 0, 0, 130), surf.get_rect())
    mid = g["mission"]["id"]
    text(surf, g["mission"]["name"], 16, 8, FONT_SMALL, (255, 220, 100))
    if mid == "collect":
        nxt = str(g["next"] + 1) if g["next"] < len(g["targets"]) else "-"
        sub = f"Keyingi son: {nxt}   Yig'ildi: {g['next']}/10"
        col = (255, 255, 255)
    elif mid == "race":
        sub = f"Darvoza: {g['next']}/{len(g['targets'])}   O'rin: {g['rank']}/{1 + len(g['opponents'])}   Vaqt: {g['time']:.1f} s"
        col = (140, 230, 255)
    elif mid == "city":
        sub = "Katta shaharda erkin sayr. Maqsad yo'q."
        col = (220, 230, 220)
    else:
        sub = "Erkin sayr"
        col = (220, 230, 220)
    text(surf, sub, 16, 34, FONT_TINY, col)

    if mid in ("free", "city"):
        hs = FONT_HEART.render("\u221e", True, (150, 230, 170))
        surf.blit(hs, (400, 16))
    else:
        hearts = ("\u2665 " * max(0, g["lives"])).strip()
        hs = FONT_HEART.render(hearts, True, (235, 70, 70))
        surf.blit(hs, (400, 18))

    tc = FONT_SMALL.render(f"Tangalar: {save['coins']}", True, (255, 225, 120))
    surf.blit(tc, (SCREEN_W - tc.get_width() - 170, 20))
    return surf


def build_minimap_surface(g):
    size = 150
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(surf, (0, 0, 0, 140), (0, 0, size, size), border_radius=8)
    pygame.draw.rect(surf, (255, 255, 255, 70), (0, 0, size, size), 2, border_radius=8)
    s = (size - 10) / (WORLD_HALF * 2.0)
    c = size / 2.0

    def to_px(x, z):
        return int(c + x * s), int(c + z * s)

    for b in g["buildings"]:
        px, py = to_px(b["x"], b["z"])
        bw, bd = max(1, int(b["w"] * s)), max(1, int(b["d"] * s))
        pygame.draw.rect(surf, (70, 76, 90, 200), (px - bw // 2, py - bd // 2, bw, bd))

    for rx, rz, rr, _ in g["rocks"]:
        px, py = to_px(rx, rz)
        pygame.draw.circle(surf, (150, 150, 150, 200), (px, py), 1)

    for i, (tx, tz) in enumerate(g["targets"]):
        if i < g["next"]:
            continue
        px, py = to_px(tx, tz)
        if i == g["next"]:
            pygame.draw.circle(surf, (255, 215, 70, 255), (px, py), 4)
        else:
            pygame.draw.circle(surf, (150, 185, 195, 190), (px, py), 2)

    # Keyingi nishonga yo'naltiruvchi chiziq
    car = g["car"]
    if g["next"] < len(g["targets"]):
        tx, tz = g["targets"][g["next"]]
        a = to_px(car["x"], car["z"])
        b2 = to_px(tx, tz)
        pygame.draw.line(surf, (255, 215, 70, 130), a, b2, 1)

    # Raqib mashinalar
    for o in g["opponents"]:
        px, py = to_px(o["x"], o["z"])
        pygame.draw.circle(surf, (255, 110, 80, 255), (px, py), 3)

    px, py = to_px(car["x"], car["z"])
    a = car["angle"]
    fx, fz = math.sin(a), math.cos(a)
    pts = [
        (c + (car["x"] + fx * 2.4) * s, c + (car["z"] + fz * 2.4) * s),
        (c + (car["x"] - fz * 1.5 - fx * 1.5) * s, c + (car["z"] + fx * 1.5 - fz * 1.5) * s),
        (c + (car["x"] + fz * 1.5 - fx * 1.5) * s, c + (car["z"] - fx * 1.5 - fz * 1.5) * s),
    ]
    pygame.draw.polygon(surf, (120, 255, 140), pts)
    pygame.draw.circle(surf, (255, 255, 255), pts[0], 2)
    return surf


def build_speedo_surface(g):
    surf = pygame.Surface((210, 110), pygame.SRCALPHA)
    pygame.draw.rect(surf, (0, 0, 0, 125), (0, 0, 210, 110), border_radius=10)
    text(surf, f"Masofa: {g['dist'] / 1000.0:.2f} km", 12, 8, FONT_TINY, (190, 205, 215))
    kmh = int(abs(g["car"]["speed"]) * 14.4)
    sp = FONT_SPEED.render(str(kmh), True, (255, 255, 255))
    surf.blit(sp, sp.get_rect(midright=(150, 48)))
    text(surf, "km/soat", 156, 38, FONT_TINY, (200, 210, 220))
    text(surf, "NITRO", 12, 68, FONT_TINY, (140, 220, 255))
    text(surf, "SPORT", 146, 68, FONT_TINY, (255, 170, 60) if g.get("sport") else (105, 115, 125))
    bar(surf, 12, 88, 186, 10, g["nitro"], (80, 200, 255), (45, 55, 65))
    return surf


def build_overlay_surface(g, save):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 175))
    mid = g["mission"]["id"]
    if g["state"] == "won":
        if mid == "race":
            pos = g.get("final_rank", 1)
            title_txt = "G'ALABA!" if pos == 1 else "MARRA!"
            title = FONT_BIG.render(title_txt, True, (255, 220, 90))
            extra = f"{pos}-o'rin / {1 + len(g['opponents'])}     Vaqt: {g['time']:.1f} s     Mukofot: +{g['coins_earned']} tanga"
        else:
            title = FONT_BIG.render("G'ALABA!", True, (255, 220, 90))
            extra = f"Vaqt: {g['time']:.1f} s     Mukofot: +{g['coins_earned']} tanga"
            if save["best"].get(mid) is not None:
                extra += f"     Eng yaxshi: {save['best'][mid]:.1f} s"
    else:
        title = FONT_BIG.render("YUTQAZDINGIZ", True, (235, 90, 80))
        extra = f"Bajarildi: {g['next']}/{len(g['targets'])}"
    sub = FONT_MED.render(extra, True, (255, 255, 255))
    line = FONT_MED.render("R - qayta o'ynash     Esc - menyu", True, (200, 255, 200))
    surf.blit(title, title.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 - 70)))
    surf.blit(sub, sub.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 + 5)))
    surf.blit(line, line.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 + 70)))
    return surf


FONT_COUNT = make_font(140)


def build_countdown_surface(label):
    surf = pygame.Surface((520, 260), pygame.SRCALPHA)
    col = (255, 220, 80) if label != "GO!" else (140, 255, 140)
    big = FONT_COUNT.render(label, True, col)
    dark = FONT_COUNT.render(label, True, (10, 10, 10))
    rect = big.get_rect(center=(260, 130))
    for ox, oy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        surf.blit(dark, rect.move(ox, oy))
    surf.blit(big, rect)
    return surf


# --- Menyu ekranlari ---

def menu_garage_3d(car, tun, t, car_x_offset=0.0):
    glViewport(0, 0, WIN_W, WIN_H)
    glClearColor(0.07, 0.09, 0.13, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glDisable(GL_FOG)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45.0, WIN_W / float(WIN_H), 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glLightfv(GL_LIGHT0, GL_POSITION, (0.5, 1.0, 0.6, 0.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.35, 0.35, 0.40, 1.0))
    gluLookAt(car_x_offset * 0.3, 2.6, 7.6, car_x_offset, 0.85, 0.0, 0.0, 1.0, 0.0)

    # Pol
    glColor3f(0.13, 0.14, 0.17)
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glVertex3f(-20, 0, -20); glVertex3f(20, 0, -20)
    glVertex3f(20, 0, 20); glVertex3f(-20, 0, 20)
    glEnd()
    # Aylanuvchi platforma
    glColor3f(0.20, 0.22, 0.27)
    glPushMatrix()
    glTranslatef(car_x_offset, 0.02, 0)
    glRotatef(-90, 1, 0, 0)
    gluDisk(quadric, 0.0, 3.2, 40, 1)
    glPopMatrix()
    glColor3f(0.35, 0.55, 0.42)
    glPushMatrix()
    glTranslatef(car_x_offset, 0.03, 0)
    glRotatef(-90, 1, 0, 0)
    gluDisk(quadric, 2.7, 3.2, 40, 1)
    glPopMatrix()

    draw_shadow(car_x_offset, 0, 2.1)
    draw_vehicle_at(car_x_offset, 0.0, t * 38.0, car, tun, 0.0)


def build_main_menu(save, sel, car):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    text(surf, "TANJIRO'S CARS", SCREEN_W // 2, 78, FONT_BIG, (255, 240, 170), center=True)
    t = FONT_SMALL.render("3D haydash o'yini", True, (190, 210, 220))
    surf.blit(t, t.get_rect(center=(SCREEN_W // 2, 122)))

    panel = pygame.Surface((380, 390), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 150), (0, 0, 380, 390), border_radius=14)
    pygame.draw.rect(panel, (255, 255, 255, 45), (0, 0, 380, 390), 2, border_radius=14)
    surf.blit(panel, (40, 190))
    items = ["O'ynash", f"Mashinalar ({len(CARS)})", "Tuning", "Xarita", "Statistika", "Chiqish"]
    for i, it in enumerate(items):
        y = 220 + i * 58
        if i == sel:
            pygame.draw.rect(surf, (60, 130, 90, 210), (58, y - 6, 344, 46), border_radius=10)
            text(surf, "> " + it, 76, y, FONT_MED, (255, 255, 255))
        else:
            text(surf, it, 76, y, FONT_MED, (190, 200, 205))

    info = FONT_SMALL.render(f"Mashina: {car['name']}    Tangalar: {save['coins']}", True, (230, 235, 240))
    inf = pygame.Surface((info.get_width() + 24, info.get_height() + 12), pygame.SRCALPHA)
    pygame.draw.rect(inf, (0, 0, 0, 140), inf.get_rect(), border_radius=8)
    surf.blit(inf, (40, SCREEN_H - 70))
    surf.blit(info, (52, SCREEN_H - 64))
    hint = FONT_SMALL.render("W/S tanlash  Enter kirish  T sport  M ovoz", True, (210, 220, 225))
    surf.blit(hint, (SCREEN_W - hint.get_width() - 30, SCREEN_H - 62))
    return surf


def build_missions_menu(sel, save):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 120))
    surf.blit(ov, (0, 0))
    text(surf, "Vazifani tanlang", SCREEN_W // 2, 75, FONT_TITLE, (255, 240, 170), center=True)
    for i, m in enumerate(MISSIONS):
        y = 160 + i * 108
        bg = (60, 130, 90, 220) if i == sel else (0, 0, 0, 150)
        box = pygame.Rect(80, y, SCREEN_W - 160, 88)
        bgs = pygame.Surface((box.w, box.h), pygame.SRCALPHA)
        pygame.draw.rect(bgs, bg, bgs.get_rect(), border_radius=12)
        surf.blit(bgs, (box.x, box.y))
        col = (255, 255, 255) if i == sel else (215, 222, 226)
        text(surf, m["name"], box.x + 24, box.y + 12, FONT_MED, (255, 235, 160) if i == sel else col)
        text(surf, m["desc"], box.x + 24, box.y + 50, FONT_TINY, (215, 225, 230))
        best = save["best"].get(m["id"])
        if best is not None:
            text(surf, f"Eng yaxshi: {best:.1f} s", box.x + box.w - 210, box.y + 30, FONT_SMALL, (150, 230, 170))
    hint = FONT_SMALL.render("W/S - tanlash    Enter - boshlash    Esc - orqaga", True, (220, 230, 235))
    surf.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 40)))
    return surf


def stat_bar(surf, x, y, label, frac, color):
    text(surf, label, x, y, FONT_TINY, (225, 230, 235))
    bar(surf, x + 125, y + 6, 200, 10, frac, color)


def build_cars_menu(car, sel, tun, save):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    panel = pygame.Surface((370, 520), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 165), panel.get_rect(), border_radius=14)
    pygame.draw.rect(panel, (255, 255, 255, 45), panel.get_rect(), 2, border_radius=14)
    surf.blit(panel, (SCREEN_W - 400, 100))

    px, py = SCREEN_W - 382, 118
    text(surf, f"{sel + 1} / {len(CARS)}", px, py, FONT_SMALL, (170, 190, 200))
    name_img = FONT_MED.render(car["name"], True, (255, 240, 170))
    surf.blit(name_img, name_img.get_rect(midright=(SCREEN_W - 50, py + 10)))

    style_names = {"sedan": "Sedan", "sport": "Sport", "suv": "SUV", "pickup": "Pickup", "van": "Van", "coupe": "Coupe"}
    text(surf, f"Turi: {style_names[car['style']]}", px, py + 52, FONT_SMALL, (210, 220, 225))
    paint_idx = tun.get("paint")
    if paint_idx is None:
        paint_idx = car["paint"]
    text(surf, f"Rang: {PAINTS[int(paint_idx) % len(PAINTS)][0]}", px, py + 80, FONT_SMALL, (210, 220, 225))

    ps = car_physics_stats(car, tun)
    stat_bar(surf, px, py + 130, "Tezlik", car["top"] / 335.0, (255, 190, 80))
    stat_bar(surf, px, py + 165, "Tezlanish", car["accel"] / 10.0, (255, 120, 90))
    stat_bar(surf, px, py + 200, "Boshqarish", car["handling"] / 10.0, (120, 210, 255))
    stat_bar(surf, px, py + 235, "Nitro", ps["nitro_cap"] / 3.3, (150, 255, 190))
    text(surf, f"{car['top']} km/soat", px + 125, py + 270, FONT_TINY, (200, 210, 215))

    text(surf, "A/D - mashina tanlash", px, py + 310, FONT_SMALL, (220, 230, 235))
    text(surf, "Enter - tanlash", px, py + 340, FONT_SMALL, (220, 230, 235))
    text(surf, "Esc - orqaga", px, py + 370, FONT_SMALL, (220, 230, 235))

    coins = FONT_SMALL.render(f"Tangalar: {save['coins']}", True, (255, 225, 120))
    surf.blit(coins, (24, 24))
    return surf


def build_tuning_menu(car, tun, save, sel):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    panel = pygame.Surface((440, 470), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 170), panel.get_rect(), border_radius=14)
    pygame.draw.rect(panel, (255, 255, 255, 45), panel.get_rect(), 2, border_radius=14)
    surf.blit(panel, (24, 110))

    text(surf, "TUNING", 44, 126, FONT_MED, (255, 240, 170))
    text(surf, car["name"], 200, 130, FONT_SMALL, (200, 215, 220))
    text(surf, f"Tangalar: {save['coins']}", 44, 164, FONT_SMALL, (255, 225, 120))

    for i, (key, label) in enumerate(TUNE_ROWS):
        y = 214 + i * 74
        active = i == sel
        if active:
            hl = pygame.Surface((404, 60), pygame.SRCALPHA)
            pygame.draw.rect(hl, (60, 130, 90, 200), hl.get_rect(), border_radius=10)
            surf.blit(hl, (42, y - 8))
        col = (255, 255, 255) if active else (205, 215, 220)
        text(surf, "> " + label if active else "   " + label, 54, y, FONT_MED, col)
        if key == "paint":
            p_idx = tun.get("paint")
            if p_idx is None:
                p_idx = car["paint"]
            p_name, p_col = PAINTS[int(p_idx) % len(PAINTS)]
            sw = (int(p_col[0] * 255), int(p_col[1] * 255), int(p_col[2] * 255))
            pygame.draw.rect(surf, sw, (250, y + 6, 30, 30), border_radius=6)
            pygame.draw.rect(surf, (255, 255, 255), (250, y + 6, 30, 30), 2, border_radius=6)
            text(surf, p_name, 292, y + 8, FONT_SMALL, col)
            text(surf, "A/D - o'zgartirish", 380 - 60, y + 34, FONT_TINY, (180, 195, 200))
        else:
            lvl = tun[key]
            for k in range(3):
                cx = 270 + k * 34
                filled = k < lvl
                pygame.draw.circle(surf, (255, 200, 80) if filled else (70, 80, 92), (cx, y + 20), 11)
                pygame.draw.circle(surf, (255, 255, 255), (cx, y + 20), 11, 1)
            if lvl < 3:
                cost = UPGRADE_COSTS[key][lvl]
                ok = save["coins"] >= cost
                text(surf, f"{cost} tanga", 375, y + 8, FONT_TINY, (150, 240, 170) if ok else (235, 130, 120))
            else:
                text(surf, "MAX", 385, y + 8, FONT_TINY, (255, 220, 120))
            text(surf, "Enter - yaxshilash", 300, y + 34, FONT_TINY, (180, 195, 200))

    hint = FONT_SMALL.render("W/S - qator    A/D - rang    Enter - olish    Esc - orqaga", True, (225, 232, 236))
    hb = pygame.Surface((hint.get_width() + 24, hint.get_height() + 12), pygame.SRCALPHA)
    pygame.draw.rect(hb, (0, 0, 0, 150), hb.get_rect(), border_radius=8)
    surf.blit(hb, (24, SCREEN_H - 62))
    surf.blit(hint, (36, SCREEN_H - 56))
    return surf


def build_maps_menu(sel, save):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 130))
    surf.blit(ov, (0, 0))
    text(surf, "Xaritani tanlang", SCREEN_W // 2, 75, FONT_TITLE, (255, 240, 170), center=True)
    for i, m in enumerate(MAPS):
        y = 170 + i * 120
        active = i == sel
        box = pygame.Rect(120, y, SCREEN_W - 240, 96)
        bgs = pygame.Surface((box.w, box.h), pygame.SRCALPHA)
        pygame.draw.rect(bgs, (60, 130, 90, 220) if active else (0, 0, 0, 155), bgs.get_rect(), border_radius=12)
        surf.blit(bgs, (box.x, box.y))
        sw_col = tuple(int(c * 255) for c in m["ground"])
        pygame.draw.rect(surf, sw_col, (box.x + 22, box.y + 22, 52, 52), border_radius=10)
        pygame.draw.rect(surf, (255, 255, 255), (box.x + 22, box.y + 22, 52, 52), 2, border_radius=10)
        text(surf, m["name"], box.x + 96, box.y + 18, FONT_MED, (255, 235, 160) if active else (235, 240, 243))
        info = f"Toshlar: {m['rocks']}    Yorug'lik: {'tungi' if m['ambient'] < 0.3 else 'kunduzgi'}"
        text(surf, info, box.x + 96, box.y + 56, FONT_TINY, (210, 222, 228))
        if i == save["map"]:
            text(surf, "tanlangan", box.x + box.w - 130, box.y + 36, FONT_SMALL, (150, 230, 170))
    hint = FONT_SMALL.render("W/S - tanlash    Enter - tanlash    Esc - orqaga", True, (220, 230, 235))
    surf.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 50)))
    return surf


def build_stats_menu(save):
    surf = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 135))
    surf.blit(ov, (0, 0))
    text(surf, "STATISTIKA", SCREEN_W // 2, 70, FONT_TITLE, (255, 240, 170), center=True)
    panel = pygame.Surface((680, 480), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 170), panel.get_rect(), border_radius=14)
    pygame.draw.rect(panel, (255, 255, 255, 45), panel.get_rect(), 2, border_radius=14)
    surf.blit(panel, (160, 125))

    rows = [
        f"Tangalar: {save['coins']}",
        f"Poyga g'alabalari (1-o'rin): {int(save.get('wins', 0))}",
        f"Eng yuqori tezlik: {int(save.get('top_speed', 0))} km/soat",
        f"Bosib o'tilgan masofa: {float(save.get('distance', 0.0)) / 1000.0:.2f} km",
        f"Bajarilgan vazifalar: {int(save.get('missions_done', 0))}",
        f"Mashina: {CARS[save['car']]['name']}",
        f"Xarita: {MAPS[save['map']]['name']}",
    ]
    best = save.get("best", {})
    if best.get("race") is not None:
        extra = f"  ({best.get('race_pos')}-o'rin)" if best.get("race_pos") else ""
        rows.append(f"Poyga rekordi: {best['race']:.1f} s{extra}")
    if best.get("collect") is not None:
        rows.append(f"Sonlar rekordi: {best['collect']:.1f} s")

    y = 150
    for i, r in enumerate(rows):
        col = (255, 225, 130) if i == 0 else (232, 238, 242)
        font = FONT_MED if len(r) <= 32 else FONT_SMALL
        text(surf, r, 200, y, font, col)
        y += 46
    hint = FONT_SMALL.render("Esc - orqaga", True, (220, 230, 235))
    surf.blit(hint, hint.get_rect(center=(SCREEN_W // 2, SCREEN_H - 45)))
    return surf


def main():
    init_sounds()
    build_digit_textures()
    save = load_save()

    state = {
        "mode": "menu",
        "screen": "main",
        "sel_main": 0,
        "sel_miss": 0,
        "sel_cars": save["car"],
        "sel_tune": 0,
        "sel_maps": save["map"],
        "t": 0.0,
        "g": None,
        "hud_tex": None,
        "map_tex": None,
        "speedo_tex": None,
        "overlay_tex": None,
        "count_tex": None,
        "count_label": None,
    }
    held = set()

    def clear_textures():
        ids = [state["hud_tex"], state["map_tex"], state["speedo_tex"], state["overlay_tex"], state["count_tex"]]
        ids = [i for i in ids if i is not None]
        if ids:
            glDeleteTextures(ids)
        state["hud_tex"] = None
        state["map_tex"] = None
        state["speedo_tex"] = None
        state["overlay_tex"] = None
        state["count_tex"] = None
        state["count_label"] = None

    def quit_game():
        write_save(save)
        pygame.quit()
        sys.exit(0)

    def handle_menu_key(key):
        scr = state["screen"]
        if scr == "main":
            if key in (K_w, K_UP):
                state["sel_main"] = (state["sel_main"] - 1) % 6
            elif key in (K_s, K_DOWN):
                state["sel_main"] = (state["sel_main"] + 1) % 6
            elif key in (K_RETURN, K_SPACE, K_KP_ENTER):
                sel = state["sel_main"]
                if sel == 0:
                    state["screen"] = "missions"
                elif sel == 1:
                    state["sel_cars"] = save["car"]
                    state["screen"] = "cars"
                elif sel == 2:
                    state["sel_tune"] = 0
                    state["screen"] = "tuning"
                elif sel == 3:
                    state["sel_maps"] = save["map"]
                    state["screen"] = "maps"
                elif sel == 4:
                    state["screen"] = "stats"
                else:
                    quit_game()
        elif scr == "stats":
            if key in (K_ESCAPE, K_RETURN, K_SPACE):
                state["screen"] = "main"
        elif scr == "missions":
            if key in (K_w, K_UP):
                state["sel_miss"] = (state["sel_miss"] - 1) % len(MISSIONS)
            elif key in (K_s, K_DOWN):
                state["sel_miss"] = (state["sel_miss"] + 1) % len(MISSIONS)
            elif key in (K_RETURN, K_SPACE, K_KP_ENTER):
                clear_textures()
                state["g"] = start_mission(save, state["sel_miss"])
                state["mode"] = "play"
            elif key == K_ESCAPE:
                state["screen"] = "main"
        elif scr == "cars":
            if key in (K_a, K_LEFT):
                state["sel_cars"] = (state["sel_cars"] - 1) % len(CARS)
            elif key in (K_d, K_RIGHT):
                state["sel_cars"] = (state["sel_cars"] + 1) % len(CARS)
            elif key in (K_RETURN, K_SPACE, K_KP_ENTER):
                save["car"] = state["sel_cars"]
                write_save(save)
                state["screen"] = "main"
            elif key == K_ESCAPE:
                state["screen"] = "main"
        elif scr == "tuning":
            if key in (K_w, K_UP):
                state["sel_tune"] = (state["sel_tune"] - 1) % len(TUNE_ROWS)
            elif key in (K_s, K_DOWN):
                state["sel_tune"] = (state["sel_tune"] + 1) % len(TUNE_ROWS)
            elif key in (K_a, K_LEFT, K_d, K_RIGHT):
                delta = -1 if key in (K_a, K_LEFT) else 1
                if TUNE_ROWS[state["sel_tune"]][0] == "paint":
                    tun = car_tuning(save, save["car"])
                    p = tun.get("paint")
                    if p is None:
                        p = CARS[save["car"]]["paint"]
                    tun["paint"] = (int(p) + delta) % len(PAINTS)
                    set_car_tuning(save, save["car"], tun)
                    write_save(save)
            elif key in (K_RETURN, K_SPACE, K_KP_ENTER):
                row_key = TUNE_ROWS[state["sel_tune"]][0]
                if row_key != "paint":
                    tun = car_tuning(save, save["car"])
                    lvl = tun[row_key]
                    if lvl < 3:
                        cost = UPGRADE_COSTS[row_key][lvl]
                        if save["coins"] >= cost:
                            save["coins"] -= cost
                            tun[row_key] = lvl + 1
                            set_car_tuning(save, save["car"], tun)
                            write_save(save)
                            play_sound("buy")
            elif key == K_ESCAPE:
                state["screen"] = "main"
        elif scr == "maps":
            if key in (K_w, K_UP):
                state["sel_maps"] = (state["sel_maps"] - 1) % len(MAPS)
            elif key in (K_s, K_DOWN):
                state["sel_maps"] = (state["sel_maps"] + 1) % len(MAPS)
            elif key in (K_RETURN, K_SPACE, K_KP_ENTER):
                save["map"] = state["sel_maps"]
                write_save(save)
                state["screen"] = "main"
            elif key == K_ESCAPE:
                state["screen"] = "main"

    while True:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        state["t"] += dt

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                quit_game()
            elif ev.type == pygame.KEYDOWN:
                held.add(ev.key)
                if state["mode"] == "play":
                    if ev.key == K_ESCAPE:
                        if state["g"] is not None:
                            commit_run_stats(state["g"], save)
                        clear_textures()
                        silence_audio()
                        state["mode"] = "menu"
                        state["screen"] = "main"
                        state["g"] = None
                    elif ev.key == K_r:
                        if state["g"] is not None:
                            commit_run_stats(state["g"], save)
                        clear_textures()
                        g_old = state["g"]
                        state["g"] = start_mission(save, g_old["mission_idx"])
                    elif ev.key == K_m:
                        toggle_mute()
                    elif ev.key == K_t:
                        gg = state["g"]
                        if gg is not None:
                            gg["sport"] = not bool(gg.get("sport", False))
                            gg["lsx"] = 0.0
                            gg["lsz"] = 0.0
                            save["sport"] = gg["sport"]
                            write_save(save)
                            play_sound("select" if gg["sport"] else "back")
                    elif ev.key == K_F1:
                        pass
                else:
                    if ev.key == K_m:
                        toggle_mute()
                    elif ev.key in (K_w, K_s, K_UP, K_DOWN, K_a, K_d, K_LEFT, K_RIGHT):
                        play_sound("move")
                    elif ev.key in (K_RETURN, K_SPACE, K_KP_ENTER):
                        play_sound("select")
                    elif ev.key == K_ESCAPE:
                        play_sound("back")
                    handle_menu_key(ev.key)
            elif ev.type == pygame.KEYUP:
                held.discard(ev.key)
            elif ev.type == pygame.WINDOWFOCUSLOST:
                held.clear()

        if state["mode"] == "play" and state["g"] is not None:
            g = state["g"]
            update_play(g, dt, held, save)
            update_audio(g)

            car = g["car"]
            fwd_x, fwd_z = math.sin(car["angle"]), math.cos(car["angle"])
            spd = abs(car["speed"])
            cam_dist = 8.0 + spd * 0.14
            cam_h = 4.3 + spd * 0.045
            eye = (car["x"] - fwd_x * cam_dist, cam_h, car["z"] - fwd_z * cam_dist)
            target = (car["x"] + fwd_x * 2.5, 1.1, car["z"] + fwd_z * 2.5)

            glViewport(0, 0, WIN_W, WIN_H)
            sky = g["map"]["sky"]
            glClearColor(sky[0], sky[1], sky[2], 1.0)
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

            # Tuman
            fog = g["map"]["fog"]
            glEnable(GL_FOG)
            glFogi(GL_FOG_MODE, GL_LINEAR)
            glFogf(GL_FOG_START, 50.0)
            glFogf(GL_FOG_END, 195.0)
            glFogfv(GL_FOG_COLOR, (fog[0], fog[1], fog[2], 1.0))

            amb = g["map"]["ambient"]
            glLightfv(GL_LIGHT0, GL_AMBIENT, (amb, amb, amb, 1.0))

            glMatrixMode(GL_PROJECTION)
            glLoadIdentity()
            gluPerspective(58.0 + min(14.0, spd * 0.6) + (4.0 if spd > 0 and g["nitro"] < 0.999 else 0.0), WIN_W / float(WIN_H), 0.1, 420.0)
            glMatrixMode(GL_MODELVIEW)
            glLoadIdentity()
            glLightfv(GL_LIGHT0, GL_POSITION, (0.35, 1.0, 0.25, 0.0))
            gluLookAt(eye[0], eye[1], eye[2], target[0], target[1], target[2], 0.0, 1.0, 0.0)

            cxp, czp = car["x"], car["z"]
            draw_world(g["map_idx"], g["map"], cxp, czp)
            for b in g["buildings"]:
                if abs(b["x"] - cxp) < 120 and abs(b["z"] - czp) < 120:
                    draw_building(b)
            for p in g["props"]:
                if abs(p["x"] - cxp) < 85 and abs(p["z"] - czp) < 85:
                    draw_prop(p, g["t"])
            for rock in g["rocks"]:
                if abs(rock[0] - cxp) < 85 and abs(rock[1] - czp) < 85:
                    draw_rock(rock)

            mid = g["mission"]["id"]
            for i, (px, pz) in enumerate(g["targets"]):
                if i < g["next"]:
                    continue
                is_next = i == g["next"]
                if mid == "collect":
                    draw_pickup(i, px, pz, is_next, g["t"], eye)
                else:
                    draw_beacon(px, pz, i + 1, is_next, g["t"], eye)

            # Raqib mashinalar (faqat yaqinlari)
            for o in g["opponents"]:
                if abs(o["x"] - cxp) < 130 and abs(o["z"] - czp) < 130:
                    draw_vehicle_at(o["x"], o["z"], math.degrees(o["angle"]), o["car_def"], o["tun"], o["wheel"])

            # Mashina (to'qnashuvda miltillash)
            if g["hit_timer"] > 0 and int(g["hit_timer"] * 12) % 2 == 0:
                glDisable(GL_LIGHTING)
                glColor4f(1, 1, 1, 1)
            draw_vehicle_at(car["x"], car["z"], math.degrees(car["angle"]), g["car_def"], g["tun"], g["wheel_deg"])
            if g["hit_timer"] > 0 and int(g["hit_timer"] * 12) % 2 == 0:
                glEnable(GL_LIGHTING)

            # HUD
            hud_tex = surface_to_tex(build_hud_surface(g, save, state["t"]))
            if state["hud_tex"] is not None:
                glDeleteTextures([state["hud_tex"]])
            state["hud_tex"] = hud_tex
            draw_2d_quad(hud_tex, 0, 0, SCREEN_W, 64)

            map_tex = surface_to_tex(build_minimap_surface(g))
            if state["map_tex"] is not None:
                glDeleteTextures([state["map_tex"]])
            state["map_tex"] = map_tex
            draw_2d_quad(map_tex, SCREEN_W - 165, 74, 150, 150)

            speedo_tex = surface_to_tex(build_speedo_surface(g))
            if state["speedo_tex"] is not None:
                glDeleteTextures([state["speedo_tex"]])
            state["speedo_tex"] = speedo_tex
            draw_2d_quad(speedo_tex, SCREEN_W - 226, SCREEN_H - 124, 210, 110)

            # Start sanoq: 3, 2, 1, GO!
            count_label = None
            if g["countdown"] > 0.0:
                count_label = str(int(math.ceil(g["countdown"])))
            elif g["go_timer"] > 0.0:
                count_label = "GO!"
            if count_label is not None:
                if state["count_label"] != count_label:
                    if state["count_tex"] is not None:
                        glDeleteTextures([state["count_tex"]])
                    state["count_tex"] = surface_to_tex(build_countdown_surface(count_label))
                    state["count_label"] = count_label
                draw_2d_quad(state["count_tex"], SCREEN_W // 2 - 260, SCREEN_H // 2 - 180, 520, 260)

            if g["state"] in ("won", "lost"):
                if state["overlay_tex"] is None:
                    state["overlay_tex"] = surface_to_tex(build_overlay_surface(g, save))
                draw_2d_quad(state["overlay_tex"], 0, 0, SCREEN_W, SCREEN_H)

            pygame.display.flip()
        else:
            scr = state["screen"]
            car_idx = save["car"]
            if scr == "cars":
                car_idx = state["sel_cars"]
            car = CARS[car_idx]
            tun = car_tuning(save, car_idx)

            if scr == "missions" or scr == "maps":
                # 3D bo'lmasin, oddiy xarita/topshiriq ekrani
                glViewport(0, 0, WIN_W, WIN_H)
                glClearColor(0.07, 0.09, 0.13, 1.0)
                glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
                surf = build_missions_menu(state["sel_miss"], save) if scr == "missions" else build_maps_menu(state["sel_maps"], save)
            else:
                offset = 0.0
                if scr == "cars":
                    offset = -1.7
                elif scr == "tuning":
                    offset = 1.7
                menu_garage_3d(car, tun, state["t"], offset)
                if scr == "main":
                    surf = build_main_menu(save, state["sel_main"], car)
                elif scr == "cars":
                    surf = build_cars_menu(car, state["sel_cars"], tun, save)
                elif scr == "stats":
                    surf = build_stats_menu(save)
                else:
                    surf = build_tuning_menu(car, tun, save, state["sel_tune"])

            tex = surface_to_tex(surf)
            draw_2d_quad(tex, 0, 0, SCREEN_W, SCREEN_H)
            glDeleteTextures([tex])
            pygame.display.flip()


if __name__ == "__main__":
    main()
