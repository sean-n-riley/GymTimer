#include <Arduino.h>
#include <LovyanGFX.hpp>
#include <Preferences.h>
#include <WiFi.h>
#include <esp_sntp.h>
#include <time.h>
#include <vector>
#include "fonts.h"
#if __has_include("secrets.h")
#include "secrets.h"
#endif
#ifndef WIFI_SSID
#define WIFI_SSID ""
#define WIFI_PASSWORD ""
#endif

constexpr int PIN_BATTERY = 34;
constexpr int PIN_AUDIO = 26;
constexpr int PIN_AUDIO_EN = 4;
constexpr const char *TZ_INFO = "CET-1CEST,M3.5.0,M10.5.0/3";
constexpr uint8_t BRIGHT_FULL = 255;
constexpr uint8_t BRIGHT_CLOCK = 80;

class LGFX : public lgfx::LGFX_Device {
  lgfx::Panel_ST7796 panel;
  lgfx::Bus_SPI bus;
  lgfx::Light_PWM light;
  lgfx::Touch_XPT2046 touch;

 public:
  LGFX() {
    {
      auto c = bus.config();
      c.spi_host = SPI2_HOST;
      c.spi_mode = 0;
      c.freq_write = 40000000;
      c.freq_read = 16000000;
      c.spi_3wire = false;
      c.use_lock = true;
      c.dma_channel = SPI_DMA_CH_AUTO;
      c.pin_sclk = 14;
      c.pin_mosi = 13;
      c.pin_miso = 12;
      c.pin_dc = 2;
      bus.config(c);
      panel.setBus(&bus);
    }
    {
      auto c = panel.config();
      c.pin_cs = 15;
      c.pin_rst = -1;
      c.pin_busy = -1;
      c.panel_width = 320;
      c.panel_height = 480;
      c.readable = false;
      c.invert = false;
      c.rgb_order = false;
      c.bus_shared = true;
      panel.config(c);
    }
    {
      auto c = light.config();
      c.pin_bl = 27;
      c.invert = false;
      c.freq = 12000;
      c.pwm_channel = 7;
      light.config(c);
      panel.setLight(&light);
    }
    {
      auto c = touch.config();
      c.x_min = 300;
      c.x_max = 3900;
      c.y_min = 400;
      c.y_max = 3900;
      c.pin_int = 36;
      c.bus_shared = true;
      c.spi_host = SPI2_HOST;
      c.freq = 2500000;
      c.pin_sclk = 14;
      c.pin_mosi = 13;
      c.pin_miso = 12;
      c.pin_cs = 33;
      touch.config(c);
      panel.setTouch(&touch);
    }
    setPanel(&panel);
  }
};

LGFX lcd;
Preferences prefs;

constexpr uint32_t C_BG = 0x000000, C_FG = 0xf2f2f2, C_DIM = 0x8a8a8a, C_COG = 0x808080, C_WORK = 0x2ecc40,
                   C_REST = 0xffb300, C_PLAY = 0x22b14c, C_BTN = 0x2a2a2a, C_STOP = 0xd9342b,
                   C_STOP_M = 0x8c3a34, C_PAUSE_M = 0x9a7a30, C_PLAY_M = 0x3d7f50, C_LED = 0xff2414,
                   C_GREEN = 0x39ff14, C_CYAN = 0x00e5ff, C_AMBER = 0xffb300, C_OFF = 0x555555;

// ---------- seven-segment digits, same geometry as the mock ----------

struct P {
  float x, y;
};

namespace seg {
constexpr float H = 120, W = 56, T = 12, G = 2, GAP = 8, SEP = 24, h = T / 2;
constexpr float L = h, R = W - h, TOP = h, MID = H / 2, BOT = H - h;
const char *DIGITS[] = {"abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg"};

int hor(P *o, float x1, float x2, float y) {
  o[0] = {x1, y}; o[1] = {x1 + h, y - h}; o[2] = {x2 - h, y - h};
  o[3] = {x2, y}; o[4] = {x2 - h, y + h}; o[5] = {x1 + h, y + h};
  return 6;
}
int ver(P *o, float x, float y1, float y2) {
  o[0] = {x, y1}; o[1] = {x + h, y1 + h}; o[2] = {x + h, y2 - h};
  o[3] = {x, y2}; o[4] = {x - h, y2 - h}; o[5] = {x - h, y1 + h};
  return 6;
}
int dia(P *o, float x1, float y1, float x2, float y2) {
  float len = hypotf(x2 - x1, y2 - y1), nx = -(y2 - y1) / len * T * 0.35f, ny = (x2 - x1) / len * T * 0.35f;
  o[0] = {x1 + nx, y1 + ny}; o[1] = {x2 + nx, y2 + ny}; o[2] = {x2 - nx, y2 - ny}; o[3] = {x1 - nx, y1 - ny};
  return 4;
}
int shape(P *o, char k) {
  switch (k) {
    case 'a': return hor(o, L + G, R - G, TOP);
    case 'g': return hor(o, L + G, R - G, MID);
    case 'd': return hor(o, L + G, R - G, BOT);
    case 'f': return ver(o, L, TOP + G, MID - G);
    case 'b': return ver(o, R, TOP + G, MID - G);
    case 'e': return ver(o, L, MID + G, BOT - G);
    case 'c': return ver(o, R, MID + G, BOT - G);
  }
  return 0;
}

// Walks the text; poly(pts, n) gets polygons, rect(x, y, w, h) gets dots, both in font units.
template <typename FP, typename FR>
float walk(const char *text, FP poly, FR rect) {
  float x = 0;
  P pts[6];
  for (const char *p = text; *p; p++) {
    char ch = *p;
    if (ch == ' ') {
      x += (W + GAP) / 2;
    } else if (ch == '/') {
      int n = dia(pts, x + 4, BOT, x + 26, TOP);
      poly(pts, n);
      x += 30 + GAP;
    } else if (ch == ':' || ch == '.') {
      float cx = x + (SEP - T) / 2;
      if (ch == ':') {
        rect(cx, H * 0.3f - h, T, T);
        rect(cx, H * 0.7f - h, T, T);
      } else {
        rect(cx, H - T, T, T);
      }
      x += SEP + GAP;
    } else {
      if (ch >= '0' && ch <= '9') {
        for (const char *k = DIGITS[ch - '0']; *k; k++) {
          int n = shape(pts, *k);
          for (int i = 0; i < n; i++) pts[i].x += x;
          poly(pts, n);
        }
      }
      x += W + GAP;
    }
  }
  return x;
}

void bounds(const char *text, float &minX, float &maxX) {
  minX = 1e9f;
  maxX = -1e9f;
  float end = walk(
      text,
      [&](P *p, int n) {
        for (int i = 0; i < n; i++) {
          minX = fminf(minX, p[i].x);
          maxX = fmaxf(maxX, p[i].x);
        }
      },
      [&](float x, float, float w, float) {
        minX = fminf(minX, x);
        maxX = fmaxf(maxX, x + w);
      });
  if (minX > maxX) {
    minX = 0;
    maxX = fmaxf(1, end - GAP);
  }
}

int width(const char *text, int height) {
  float a, b;
  bounds(text, a, b);
  return lroundf((b - a) * height / H);
}

// Draws text with its top-left corner at (px, py). Returns the drawn width.
int draw(lgfx::LovyanGFX &g, const char *text, int px, int py, int height, uint32_t color) {
  float minX, maxX;
  bounds(text, minX, maxX);
  float s = height / H;
  auto X = [&](float x) { return (int32_t)lroundf(px + (x - minX) * s); };
  auto Y = [&](float y) { return (int32_t)lroundf(py + y * s); };
  walk(
      text,
      [&](P *p, int n) {
        for (int i = 1; i + 1 < n; i++)
          g.fillTriangle(X(p[0].x), Y(p[0].y), X(p[i].x), Y(p[i].y), X(p[i + 1].x), Y(p[i + 1].y), color);
      },
      [&](float x, float y, float w, float hh) {
        int x0 = X(x), y0 = Y(y);
        g.fillRect(x0, y0, max(1, (int)X(x + w) - x0), max(1, (int)Y(y + hh) - y0), color);
      });
  return lroundf((maxX - minX) * s);
}
}  // namespace seg

// ---------- text helpers ----------

void text(lgfx::LovyanGFX &g, const lgfx::GFXfont &f, const char *s, int x, int y, uint32_t color,
          lgfx::textdatum_t datum = lgfx::baseline_left) {
  g.setFont(&f);
  g.setTextColor(color);
  g.setTextDatum(datum);
  g.drawString(s, x, y);
}

int textWidth(const lgfx::GFXfont &f, const char *s) {
  lcd.setFont(&f);
  return lcd.textWidth(s);
}

// Off-screen strip with a 4-colour palette, pushed to the panel when it goes out of scope.
struct Strip {
  LGFX_Sprite s;
  int x, y;
  Strip(int x_, int y_, int w, int h, uint32_t c1, uint32_t c2 = 0, uint32_t c3 = 0) : s(&lcd), x(x_), y(y_) {
    s.setColorDepth(lgfx::palette_2bit);
    s.createSprite(w, h);
    s.setPaletteColor(0, C_BG);
    s.setPaletteColor(1, c1);
    s.setPaletteColor(2, c2);
    s.setPaletteColor(3, c3);
    s.fillScreen((uint32_t)0);
  }
  ~Strip() {
    s.pushSprite(x, y);
    s.deleteSprite();
  }
};

// ---------- timer state ----------

struct Cfg {
  uint16_t duration, interval, rest;
};
struct Field {
  const char *label;
  uint16_t Cfg::*key;
  int step, min, max;
};
const Field FIELDS[] = {
    {"Duration", &Cfg::duration, 60, 60, 999 * 60},
    {"Interval", &Cfg::interval, 5, 5, 99 * 60},
    {"Rest", &Cfg::rest, 5, 0, 99 * 60},
};
constexpr int NFIELDS = 3, MEMORIES = 3;
constexpr uint32_t SHORT_MS = 200, LONG_MS = SHORT_MS * 3;

enum Mode { CLOCK, MENU, EDIT, READY, RUN, DONE };
Mode mode = CLOCK;
Cfg cfg = {30 * 60, 60, 20};
int step = 0;
int slot = -1;
bool chosen = false;
bool hasMem[MEMORIES] = {}, hasLast = false;
Cfg mem[MEMORIES], lastTimer;

struct Run {
  bool active = false, paused = false;
  Cfg cfg;
  float t = 0;
} run;
uint32_t doneAt = 0;
int battery = 100;

int rounds(const Cfg &c) { return (c.duration + c.interval + c.rest - 1) / (c.interval + c.rest); }

struct Phase {
  bool work;
  float left;
  int round, rounds;
};
Phase phase() {
  const Cfg &c = run.cfg;
  float cyc = c.interval + c.rest;
  int k = floorf(run.t / cyc);
  float r = run.t - k * cyc;
  bool work = r < c.interval;
  float left = fminf(work ? c.interval - r : cyc - r, c.duration - run.t);
  return {work, left, k + 1, rounds(c)};
}

void mmss(char *out, float s, int digits = 0) {
  int v = max(0, (int)ceilf(s - 1e-6f));
  char b[12];
  snprintf(b, sizeof b, "%d:%02d", v / 60, v % 60);
  int pad = digits ? digits + 3 - (int)strlen(b) : 0, i = 0;
  for (; i < pad; i++) out[i] = '0';
  strcpy(out + i, b);
}

void saveMemories() {
  for (int i = 0; i < MEMORIES; i++) {
    char k[4] = {'m', char('0' + i), 0};
    if (hasMem[i]) prefs.putBytes(k, &mem[i], sizeof(Cfg));
    else prefs.remove(k);
  }
}
void saveLast() { prefs.putBytes("last", &lastTimer, sizeof(Cfg)); }
void loadMemories() {
  for (int i = 0; i < MEMORIES; i++) {
    char k[4] = {'m', char('0' + i), 0};
    hasMem[i] = prefs.isKey(k) && prefs.getBytes(k, &mem[i], sizeof(Cfg)) == sizeof(Cfg);
  }
  hasLast = prefs.isKey("last") && prefs.getBytes("last", &lastTimer, sizeof(Cfg)) == sizeof(Cfg);
}

// ---------- sound and flash ----------

uint32_t beepEnd = 0;
bool beeping = false;
void forceUpdate();

void beep(uint32_t ms) {
  digitalWrite(PIN_AUDIO_EN, LOW);
  ledcWriteTone(PIN_AUDIO, 2400);
  beepEnd = millis() + ms;
  lcd.startWrite();
  for (int i = 0; i < 6; i++) lcd.drawRect(i, i, 480 - 2 * i, 320 - 2 * i, C_FG);
  lcd.endWrite();
  beeping = true;
}

void serviceBeep() {
  if (!beeping || (int32_t)(millis() - beepEnd) < 0) return;
  ledcWriteTone(PIN_AUDIO, 0);
  digitalWrite(PIN_AUDIO_EN, HIGH);
  lcd.startWrite();
  for (int i = 0; i < 6; i++) lcd.drawRect(i, i, 480 - 2 * i, 320 - 2 * i, C_BG);
  lcd.endWrite();
  beeping = false;
  forceUpdate();
}

void checkBeeps(float prev, float cur) {
  const Cfg &c = run.cfg;
  if (!c.rest) return;
  float cyc = c.interval + c.rest, b = (floorf(prev / cyc) + 1) * cyc;
  if (b >= c.duration) return;
  const float at[] = {b - 2, b - 1, b};
  const uint32_t ms[] = {SHORT_MS, SHORT_MS, LONG_MS};
  for (int i = 0; i < 3; i++)
    if (prev < at[i] && at[i] <= cur) beep(ms[i]);
}

// ---------- battery ----------

float battVolts = 0;
int readBattery() {
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(PIN_BATTERY);
  float v = mv / 16.0f * 2 / 1000.0f;
  battVolts = battVolts ? battVolts * 0.8f + v * 0.2f : v;
  static const float V[] = {3.27, 3.61, 3.69, 3.71, 3.73, 3.75, 3.77, 3.79, 3.80, 3.82, 3.84,
                            3.85, 3.87, 3.91, 3.95, 3.98, 4.02, 4.08, 4.11, 4.15, 4.20};
  if (battVolts <= V[0]) return 0;
  for (int i = 1; i < 21; i++)
    if (battVolts < V[i]) return lroundf((i - 1 + (battVolts - V[i - 1]) / (V[i] - V[i - 1])) * 5);
  return 100;
}

// ---------- icons ----------

void cogIcon(int x, int y, int size) {
  float s = size / 24.0f, cx = x + 12 * s, cy = y + 12 * s;
  for (int i = 0; i < 8; i++) {
    float a = i * PI / 4, ca = cosf(a), sa = sinf(a), w = 1.9f * s, r0 = 5 * s, r1 = 9.9f * s;
    float px[4] = {r0, r1, r1, r0}, py[4] = {-w, -w, w, w};
    int X[4], Y[4];
    for (int k = 0; k < 4; k++) {
      X[k] = lroundf(cx + px[k] * ca - py[k] * sa);
      Y[k] = lroundf(cy + px[k] * sa + py[k] * ca);
    }
    lcd.fillTriangle(X[0], Y[0], X[1], Y[1], X[2], Y[2], C_COG);
    lcd.fillTriangle(X[0], Y[0], X[2], Y[2], X[3], Y[3], C_COG);
  }
  lcd.fillCircle(lroundf(cx), lroundf(cy), lroundf(7.4f * s), C_COG);
  lcd.fillCircle(lroundf(cx), lroundf(cy), lroundf(3.6f * s), C_BG);
}

void roundIcon(int x, int y, int size, uint32_t bg, char kind) {
  float s = size / 24.0f;
  auto X = [&](float v) { return (int32_t)lroundf(x + v * s); };
  auto Y = [&](float v) { return (int32_t)lroundf(y + v * s); };
  lcd.fillCircle(X(12), Y(12), lroundf(11 * s), bg);
  if (kind == 'p') {
    lcd.fillRect(X(8), Y(7), X(11) - X(8), Y(17) - Y(7), C_FG);
    lcd.fillRect(X(13), Y(7), X(16) - X(13), Y(17) - Y(7), C_FG);
  } else if (kind == 'r') {
    lcd.fillTriangle(X(9.5), Y(7), X(17), Y(12), X(9.5), Y(17), C_FG);
  } else {
    lcd.fillRect(X(7.5), Y(7.5), X(16.5) - X(7.5), Y(16.5) - Y(7.5), C_FG);
  }
}

// Font size in px from a generated font (yAdvance is ascent + descent = 1.1641 em for DejaVu).
float em(const lgfx::GFXfont &f) { return f.yAdvance / 1.1641f; }

void button(int x, int y, int w, int h, uint32_t bg, const char *label, const lgfx::GFXfont &f) {
  lcd.fillRoundRect(x, y, w, h, 6, bg);
  text(lcd, f, label, x + w / 2, y + h / 2 + lroundf(0.346f * em(f)), C_FG, lgfx::baseline_center);
}

// "30:00 · 1:00/0:20" with red digits and grey separators.
int summaryWidth(const Cfg &c, int segH, const lgfx::GFXfont &f) {
  char a[12], b[12], d[12];
  mmss(a, c.duration);
  mmss(b, c.interval);
  mmss(d, c.rest);
  return seg::width(a, segH) + seg::width(b, segH) + seg::width(d, segH) + textWidth(f, "   ") + textWidth(f, "/");
}
void summary(const Cfg &c, int x, int segTop, int segH, int textBase, const lgfx::GFXfont &f) {
  char a[12], b[12], d[12];
  mmss(a, c.duration);
  mmss(b, c.interval);
  mmss(d, c.rest);
  int cw = textWidth(f, " ");
  x += seg::draw(lcd, a, x, segTop, segH, C_LED);
  int dot = max(2, (int)lroundf(em(f) * 0.12f));
  lcd.fillRect(x + cw + cw / 2 - dot / 2, textBase - lroundf(em(f) * 0.36f), dot, dot, C_DIM);
  x += cw * 3;
  x += seg::draw(lcd, b, x, segTop, segH, C_LED);
  text(lcd, f, "/", x, textBase, C_DIM);
  x += textWidth(f, "/");
  seg::draw(lcd, d, x, segTop, segH, C_LED);
}

// ---------- screens ----------

enum Act : uint8_t { A_COG, A_MEM, A_LAST, A_NEW, A_ADJ, A_BACK, A_NEXT, A_EDIT, A_CLEAR, A_SAVE, A_PLAY, A_PAUSE, A_STOP };
struct Btn {
  int16_t x, y, w, h;
  Act act;
  int8_t arg;
};
std::vector<Btn> btns;

char kClock[16], kDate[24], kTop[16], kCount[16], kBatt[8], kPhase[16], kLeft[16], kRound[16];
void forceUpdate() { kClock[0] = kDate[0] = kTop[0] = kCount[0] = kBatt[0] = kPhase[0] = kLeft[0] = kRound[0] = 0; }

void drawValue() {
  char v[12];
  mmss(v, cfg.*FIELDS[step].key);
  Strip st(135, 112, 210, 70, C_LED);
  seg::draw(st.s, v, 105 - seg::width(v, 60) / 2, 8, 60, (uint32_t)1);
}

void update();

void render() {
  lcd.startWrite();
  lcd.fillScreen(C_BG);
  btns.clear();
  forceUpdate();

  if (mode == MENU) {
    for (int i = 0; i <= MEMORIES + 1; i++) {
      int y = 46 + i * 52;
      bool isMem = i < MEMORIES, has = isMem ? hasMem[i] : (i == MEMORIES ? hasLast : true);
      char label[16];
      if (isMem) snprintf(label, sizeof label, "Memory %d", i + 1);
      else strcpy(label, i == MEMORIES ? "Last timer" : "New timer");
      lcd.fillRoundRect(16, y, 392, 44, 6, C_BTN);
      text(lcd, Mono20, label, 32, y + 29, has ? C_FG : C_OFF);
      if (i <= MEMORIES) {
        if (has) {
          const Cfg &c = isMem ? mem[i] : lastTimer;
          summary(c, 392 - summaryWidth(c, 18, Mono16), y + 14, 18, y + 28, Mono16);
        } else {
          text(lcd, Mono16, "empty", 392, y + 28, C_DIM, lgfx::baseline_right);
        }
      }
      if (has) btns.push_back({16, (int16_t)y, 392, 44, isMem ? A_MEM : (i == MEMORIES ? A_LAST : A_NEW), (int8_t)i});
    }
  } else if (mode == EDIT) {
    const Field &f = FIELDS[step];
    char st[8];
    snprintf(st, sizeof st, "%d/%d", step + 1, NFIELDS);
    int wn = textWidth(Mono26, f.label), ws = textWidth(Mono20, st), x = 240 - (wn + 14 + ws) / 2;
    text(lcd, Mono26, f.label, x, 74, C_FG);
    text(lcd, Mono20, st, x + wn + 14, 72, C_FG);
    lcd.fillRoundRect(35, 106, 80, 80, 6, C_BTN);
    lcd.fillRect(62, 144, 26, 5, C_FG);
    lcd.fillRoundRect(365, 106, 80, 80, 6, C_BTN);
    lcd.fillRect(392, 144, 26, 5, C_FG);
    lcd.fillRect(402, 133, 6, 26, C_FG);
    button(10, 262, 96, 50, C_BTN, "Back", Mono20);
    button(310, 262, 96, 50, C_BTN, "Next", Mono20);
    btns.push_back({35, 106, 80, 80, A_ADJ, -1});
    btns.push_back({365, 106, 80, 80, A_ADJ, 1});
    btns.push_back({10, 262, 96, 50, A_BACK, 0});
    btns.push_back({310, 262, 96, 50, A_NEXT, 0});
  } else if (mode == READY) {
    const char *names[] = {"Duration", "Interval", "Rest", "Rounds"};
    char v[4][12];
    mmss(v[0], cfg.duration, 3);
    mmss(v[1], cfg.interval, 2);
    mmss(v[2], cfg.rest, 2);
    snprintf(v[3], sizeof v[3], "%d", rounds(cfg));
    for (int i = 0; i < 4; i++) {
      int top = 58 + i * 42;
      text(lcd, Mono24, names[i], 18, top + 22, C_FG);
      seg::draw(lcd, v[i], 226 - seg::width(v[i], 26), top + 1, 26, C_LED);
    }
    lcd.fillCircle(370, 134, 70, C_PLAY);
    float s = 70 / 24.0f;
    lcd.fillTriangle(341 + 5 * s, 99 + 3 * s, 341 + 21 * s, 99 + 12 * s, 341 + 5 * s, 99 + 21 * s, C_FG);
    btns.push_back({300, 64, 140, 140, A_PLAY, 0});
    button(10, 262, 71, 50, C_BTN, "Edit", Mono18);
    btns.push_back({10, 262, 71, 50, A_EDIT, 0});
    int gx = 95;
    if (slot >= 0) {
      button(89, 262, 82, 50, C_STOP, "Clear", Mono18);
      btns.push_back({89, 262, 82, 50, A_CLEAR, 0});
      gx = 186;
    }
    text(lcd, Mono16, "Save", gx + 83, 249, C_DIM, lgfx::baseline_center);
    lcd.drawFastHLine(gx, 257, 166, C_DIM);
    for (int i = 0; i < MEMORIES; i++) {
      char m[4];
      snprintf(m, sizeof m, "M%d", i + 1);
      button(gx + 58 * i, 262, 50, 50, slot == i ? C_PLAY : C_BTN, m, Mono18);
      btns.push_back({(int16_t)(gx + 58 * i), 262, 50, 50, A_SAVE, (int8_t)i});
    }
  } else if (mode == DONE) {
    text(lcd, MonoBold72, "Done", 240, 169, C_WORK, lgfx::baseline_center);
    summary(run.cfg, 240 - summaryWidth(run.cfg, 24, Mono22) / 2, 194, 24, 213, Mono22);
  }

  if (mode == RUN) {
    roundIcon(379, 267, 42, run.paused ? C_PLAY_M : C_PAUSE_M, run.paused ? 'r' : 'p');
    roundIcon(427, 267, 42, C_STOP_M, 's');
    btns.push_back({374, 262, 52, 52, A_PAUSE, 0});
    btns.push_back({422, 262, 52, 52, A_STOP, 0});
  } else {
    cogIcon(427, 267, 42);
    btns.push_back({422, 262, 52, 52, A_COG, 0});
  }
  if (mode == EDIT) drawValue();
  lcd.endWrite();
  update();
}

void go(Mode m) {
  mode = m;
  if (m == CLOCK) chosen = false;
  lcd.setBrightness(m == CLOCK ? BRIGHT_CLOCK : BRIGHT_FULL);
  render();
}

const char *DAYS[] = {"Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"};

void update() {
  time_t now = time(nullptr);
  struct tm tm;
  localtime_r(&now, &tm);
  char buf[24];
  lcd.startWrite();

  snprintf(buf, sizeof buf, "%s  %02d/%02d", DAYS[tm.tm_wday], tm.tm_mday, tm.tm_mon + 1);
  if (strcmp(buf, kDate)) {
    strcpy(kDate, buf);
    Strip st(142, 0, 196, 36, C_FG);
    text(st.s, Mono30, buf, 98, 29, (uint32_t)1, lgfx::baseline_center);
  }

  snprintf(buf, sizeof buf, "%d", battery);
  if (strcmp(buf, kBatt)) {
    strcpy(kBatt, buf);
    bool low = battery < 20, edge = mode == CLOCK;
    int sw = seg::width(buf, 16), total = 22 + 4 + sw + 4 + textWidth(Mono14, "%");
    int rx = edge ? 6 : 66, x0 = (edge ? 10 : 101 - total / 2) - rx;
    Strip st(rx, 10, 72, 16, low ? C_AMBER : C_CYAN);
    st.s.drawRoundRect(x0, 2, 19, 12, 2, (uint32_t)1);
    st.s.drawRoundRect(x0 + 1, 3, 17, 10, 1, (uint32_t)1);
    st.s.fillRect(x0 + 19, 6, 2, 4, (uint32_t)1);
    int fw = lroundf(13 * battery / 100.0f);
    if (fw) st.s.fillRect(x0 + 3, 5, fw, 6, (uint32_t)1);
    seg::draw(st.s, buf, x0 + 26, 0, 16, (uint32_t)1);
    text(st.s, Mono14, "%", x0 + 26 + sw + 4, 13, (uint32_t)1);
  }

  if (mode == CLOCK) {
    snprintf(buf, sizeof buf, "%02d:%02d.%02d", tm.tm_hour, tm.tm_min, tm.tm_sec);
    if (strcmp(buf, kClock)) {
      strcpy(kClock, buf);
      Strip st(0, 100, 480, 120, C_LED);
      seg::draw(st.s, buf, 240 - seg::width(buf, 120) / 2, 0, 120, (uint32_t)1);
    }
  } else {
    snprintf(buf, sizeof buf, "%02d:%02d", tm.tm_hour, tm.tm_min);
    if (strcmp(buf, kTop)) {
      strcpy(kTop, buf);
      Strip st(8, 6, 58, 26, C_LED);
      seg::draw(st.s, buf, 2, 2, 22, (uint32_t)1);
    }
    mmss(buf, run.active ? run.cfg.duration - run.t : (chosen ? cfg.duration : 0), 2);
    if (strcmp(buf, kCount)) {
      strcpy(kCount, buf);
      Strip st(392, 4, 82, 28, C_GREEN);
      seg::draw(st.s, buf, 78 - seg::width(buf, 24), 2, 24, (uint32_t)1);
    }
  }

  if (mode == RUN) {
    Phase p = phase();
    const char *label = run.paused ? "PAUSED" : (p.work ? "WORK" : "REST");
    if (strcmp(label, kPhase)) {
      strcpy(kPhase, label);
      Strip st(120, 46, 240, 36, run.paused ? C_FG : (p.work ? C_WORK : C_REST));
      text(st.s, Mono30, label, 120, 27, (uint32_t)1, lgfx::baseline_center);
    }
    char l[12];
    mmss(l, p.left);
    snprintf(buf, sizeof buf, "%c%s", p.work ? 'w' : 'r', l);
    if (strcmp(buf, kLeft)) {
      strcpy(kLeft, buf);
      Strip st(60, 90, 360, 130, p.work ? C_LED : C_GREEN);
      seg::draw(st.s, l, 180 - seg::width(l, 130) / 2, 0, 130, (uint32_t)1);
    }
    snprintf(buf, sizeof buf, "%d/%d", p.round, p.rounds);
    if (strcmp(buf, kRound)) {
      strcpy(kRound, buf);
      Strip st(60, 230, 360, 40, C_DIM, C_LED);
      int tw = textWidth(Mono30, "Round"), sw = seg::width(buf, 24), x = 180 - (tw + 14 + sw) / 2;
      text(st.s, Mono30, "Round", x, 30, (uint32_t)1);
      seg::draw(st.s, buf, x + tw + 14, 8, 24, (uint32_t)2);
    }
  }
  lcd.endWrite();
}

// ---------- actions ----------

void adjust(int dir) {
  const Field &f = FIELDS[step];
  int v = cfg.*f.key + dir * f.step;
  cfg.*f.key = constrain(v, f.min, f.max);
  lcd.startWrite();
  drawValue();
  lcd.endWrite();
  update();
}

void start() {
  if (slot < 0) {
    lastTimer = cfg;
    hasLast = true;
    saveLast();
  }
  run.active = true;
  run.paused = false;
  run.cfg = cfg;
  run.t = 0;
  go(RUN);
  if (cfg.rest) beep(LONG_MS);
}

void finish() {
  doneAt = millis();
  go(DONE);
}

void toClock() {
  run.active = false;
  go(CLOCK);
}

void act(const Btn &b) {
  switch (b.act) {
    case A_COG: go(mode == MENU ? CLOCK : MENU); break;
    case A_MEM: run.active = false; chosen = true; slot = b.arg; cfg = mem[slot]; go(READY); break;
    case A_LAST: run.active = false; chosen = true; slot = -1; cfg = lastTimer; go(READY); break;
    case A_NEW: run.active = false; chosen = true; slot = -1; step = 0; go(EDIT); break;
    case A_SAVE: slot = b.arg; mem[slot] = cfg; hasMem[slot] = true; saveMemories(); render(); break;
    case A_CLEAR: hasMem[slot] = false; saveMemories(); slot = -1; chosen = false; go(MENU); break;
    case A_PAUSE: run.paused = !run.paused; render(); break;
    case A_STOP: toClock(); break;
    case A_BACK: if (step > 0) { step--; render(); } else go(MENU); break;
    case A_NEXT: if (step < NFIELDS - 1) { step++; render(); } else go(READY); break;
    case A_EDIT: step = NFIELDS - 1; go(EDIT); break;
    case A_PLAY: start(); break;
    case A_ADJ: break;
  }
}

// ---------- touch ----------

int pressed = -1;
bool touching = false;
uint32_t repeatAt = 0;
int32_t lastX, lastY;

int hit(int x, int y) {
  for (size_t i = 0; i < btns.size(); i++) {
    const Btn &b = btns[i];
    if (x >= b.x && x < b.x + b.w && y >= b.y && y < b.y + b.h) return i;
  }
  return -1;
}

void serviceTouch() {
  int32_t x, y;
  bool down = lcd.getTouch(&x, &y);
  uint32_t now = millis();
  if (down) {
    lastX = x;
    lastY = y;
  }
  if (down && !touching) {
    touching = true;
    pressed = hit(x, y);
    if (pressed >= 0 && btns[pressed].act == A_ADJ) {
      adjust(btns[pressed].arg);
      repeatAt = now + 400;
    }
  } else if (down && touching) {
    if (pressed >= 0 && btns[pressed].act == A_ADJ && (int32_t)(now - repeatAt) >= 0) {
      adjust(btns[pressed].arg);
      repeatAt = now + 80;
    }
  } else if (!down && touching) {
    touching = false;
    int p = pressed;
    pressed = -1;
    if (p < 0) {
      if (mode == DONE) toClock();
    } else if (btns[p].act != A_ADJ && hit(lastX, lastY) == p) {
      Btn b = btns[p];
      act(b);
    }
  }
}

// ---------- clock sync ----------

bool wifiOn = false, synced = false;
uint32_t wifiStarted = 0, nextSync = 0;

void startSync() {
  if (!strlen(WIFI_SSID)) return;
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  configTzTime(TZ_INFO, "pool.ntp.org", "time.google.com");
  wifiOn = true;
  wifiStarted = millis();
}

void serviceSync() {
  uint32_t now = millis();
  if (wifiOn) {
    bool ok = sntp_get_sync_status() == SNTP_SYNC_STATUS_COMPLETED;
    if (ok || now - wifiStarted > 60000) {
      if (ok) synced = true;
      WiFi.disconnect(true);
      WiFi.mode(WIFI_OFF);
      wifiOn = false;
      nextSync = now + (ok ? 6 * 3600000UL : 1800000UL);
    }
  } else if (strlen(WIFI_SSID) && (int32_t)(now - nextSync) >= 0) {
    startSync();
  }
}

// ---------- main ----------

void calibrate(uint16_t *cal) {
  lcd.fillScreen(C_BG);
  text(lcd, Mono20, "Touch the arrow tips", 240, 150, C_FG, lgfx::baseline_center);
  lcd.calibrateTouch(cal, C_FG, C_BG, 24);
  prefs.putBytes("cal", cal, 16);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_AUDIO_EN, OUTPUT);
  digitalWrite(PIN_AUDIO_EN, HIGH);
  ledcAttach(PIN_AUDIO, 2400, 8);
  ledcWriteTone(PIN_AUDIO, 0);
  analogSetPinAttenuation(PIN_BATTERY, ADC_11db);

  setenv("TZ", TZ_INFO, 1);
  tzset();

  lcd.init();
  lcd.setRotation(1);
  lcd.setBrightness(BRIGHT_CLOCK);
  prefs.begin("gymtimer");
  loadMemories();

  uint16_t cal[8];
  int32_t tx, ty;
  bool haveCal = prefs.isKey("cal") && prefs.getBytes("cal", cal, 16) == 16;
  if (haveCal && !lcd.getTouch(&tx, &ty)) lcd.setTouchCalibrate(cal);
  else calibrate(cal);

  battery = readBattery();
  startSync();
  render();
  Serial.println("GymTimer ready");
}

void loop() {
  static uint32_t last = millis(), lastBatt = millis();
  uint32_t now = millis();
  float dt = fminf(1, (now - last) / 1000.0f);
  last = now;

  if (run.active && !run.paused && mode == RUN) {
    float prev = run.t;
    run.t = fminf(run.cfg.duration, run.t + dt);
    checkBeeps(prev, run.t);
    if (run.t >= run.cfg.duration) finish();
  }
  if (mode == DONE && now - doneAt > 5000) toClock();
  if (now - lastBatt > 10000) {
    lastBatt = now;
    battery = readBattery();
  }

  serviceTouch();
  serviceBeep();
  serviceSync();
  update();
  delay(10);
}
