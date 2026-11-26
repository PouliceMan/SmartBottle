#pragma once
#include <Arduino.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
// =====================================================================
//  WaterDropUI : 0.96" OLED(128x64, SSD1306) 화면
//
//   ┌────────┬───────────────────┐
//   │   /\   │ LAST SIP          │
//   │  /  \  │ 42:17      (큰 글씨)│
//   │ |~~~~| │ NEXT 17m / DRINK! │
//   │ |████| │ TODAY 650ml       │
//   │  \__/  │ [██████░░░░░░]    │
//   └────────┴───────────────────┘
//   - 물방울 수위 = 남은 시간 비율. 시간이 지날수록 물이 줄고 '증발' 입자가 올라감
//   - 알림 시간이 되면 물방울 테두리가 깜빡이고 DRINK! 가 반전 표시
//   - 마시면 물이 차오르는 애니메이션 + 튀는 물방울 + "+150ml"
//   - OLED 번인 방지를 위해 1분마다 전체를 1px 씩 이동 (pixel shift)
//  시뮬레이터(web)의 OLED 미리보기와 같은 그리기 로직입니다.
// =====================================================================
struct UiModel {
  uint32_t elapsedSec = 0;   // 마지막 섭취 후 경과(초)
  uint32_t remindSec  = 3600;
  uint16_t todayMl    = 0;
  uint16_t goalMl     = 2000;
  bool lifted   = false;
  bool empty    = false;
  bool reminder = false;
  bool snoozed  = false;
  uint32_t snoozeLeftSec = 0;
};

class WaterDropUI {
public:
  void begin(Adafruit_SSD1306 *d) { _d = d; }

  // 마셨을 때 호출: 현재 수위 → 가득 으로 차오르는 애니메이션
  void onDrank(uint16_t ml, uint32_t now) {
    _animFrom = _shownLevel; _animStart = now; _anim = true;
    _lastMl = ml; _toastUntil = now + 2500;
    for (uint8_t i = 0; i < NP; i++) {                       // 튀는 물방울
      _p[i].alive = true;
      _p[i].kind = 1;
      _p[i].x = CX + random(-8, 9);
      _p[i].y = BOTTOM - 4;
      _p[i].vx = random(-30, 31) / 10.0f;
      _p[i].vy = -random(35, 70) / 10.0f;
      _p[i].life = 900;
      _p[i].born = now;
    }
  }

  void draw(const UiModel &m, uint32_t now) {
    if (!_d) return;
    float dt = _lastFrame ? (now - _lastFrame) / 1000.0f : 0.05f;
    _lastFrame = now;
    _d->clearDisplay();
    _d->setTextColor(SSD1306_WHITE);

    uint32_t minute = now / 60000UL;                  // 번인 방지 pixel shift
    _ox = (int)(minute % 3) - 1;
    _oy = (int)((minute / 3) % 2);

    // ---- 수위 계산 ----
    float target = 1.0f - (float)m.elapsedSec / (float)(m.remindSec ? m.remindSec : 1);
    target = constrain(target, 0.0f, 1.0f);
    if (_anim) {
      float t = (now - _animStart) / 1200.0f;
      if (t >= 1) { _anim = false; _shownLevel = target; }
      else { float e = 1 - (1 - t) * (1 - t) * (1 - t); _shownLevel = _animFrom + (1.0f - _animFrom) * e; }
    } else {
      _shownLevel = target;
    }

    // ---- 물방울 ----
    bool blinkOff = m.reminder && ((now / 400) % 2 == 0);
    _phase += dt * (m.reminder ? 0.0f : 3.2f);
    drawDrop(_shownLevel, !blinkOff, m.reminder);
    updateParticles(now, dt, m);

    // ---- 오른쪽 정보 ----
    const int X = 50 + _ox;
    _d->setTextSize(1);
    _d->setCursor(X, 1 + _oy);
    _d->print(m.lifted ? "IN HAND" : "LAST SIP");

    uint32_t s = m.elapsedSec;
    char buf[20];
    _d->setTextSize(2);
    _d->setCursor(X, 13 + _oy);
    if (s < 3600) { snprintf(buf, sizeof(buf), "%02lu:%02lu", (unsigned long)(s / 60), (unsigned long)(s % 60)); _d->print(buf); }
    else {
      snprintf(buf, sizeof(buf), "%lu:%02lu", (unsigned long)(s / 3600), (unsigned long)((s / 60) % 60)); _d->print(buf);
      _d->setTextSize(1); _d->print(" h");
    }

    _d->setTextSize(1);
    int sy = 35 + _oy;
    if (now < _toastUntil) {
      snprintf(buf, sizeof(buf), "+%uml", _lastMl);
      _d->setCursor(X, sy); _d->print(buf); _d->print(" :)");
    } else if (m.empty) {
      invertedLabel(X, sy, "REFILL ME", (now / 700) % 2);
    } else if (m.reminder) {
      invertedLabel(X, sy, "DRINK NOW!", (now / 500) % 2);
    } else if (m.snoozed) {
      snprintf(buf, sizeof(buf), "SNOOZE %lum", (unsigned long)((m.snoozeLeftSec + 59) / 60));
      _d->setCursor(X, sy); _d->print(buf);
    } else {
      uint32_t left = m.remindSec > s ? m.remindSec - s : 0;
      snprintf(buf, sizeof(buf), "NEXT %lum", (unsigned long)((left + 59) / 60));
      _d->setCursor(X, sy); _d->print(buf);
    }

    snprintf(buf, sizeof(buf), "TODAY %u", m.todayMl);
    _d->setCursor(X, 47 + _oy); _d->print(buf); _d->print("ml");
    int bw = 126 - X;
    _d->drawRect(X, 58 + _oy, bw, 5, SSD1306_WHITE);
    int fw = (int)((bw - 2) * min(1.0f, (float)m.todayMl / (float)(m.goalMl ? m.goalMl : 1)));
    if (fw > 0) _d->fillRect(X + 1, 59 + _oy, fw, 3, SSD1306_WHITE);

    _d->display();
  }

private:
  // 물방울 모양: 꼭짓점(CX,TIP) + 원(CX,CY,R) 의 접선으로 이루어진 도형
  static constexpr int CX = 23, TIP = 3, CY = 43, R = 18, BOTTOM = CY + R;
  static constexpr uint8_t NP = 6;

  float halfWidth(float y) const {
    const float d = CY - TIP;
    const float L2 = d * d - R * R;            // 접선 길이^2
    const float yT = TIP + L2 / d;             // 접점 높이
    if (y < TIP || y > BOTTOM) return -1;
    if (y < yT) return (y - TIP) * (R / sqrtf(L2));
    float dy = y - CY;
    return sqrtf(max(0.0f, (float)(R * R) - dy * dy));
  }

  void drawDrop(float level, bool outline, bool still) {
    const int top = TIP, bot = BOTTOM;
    float surface = bot - level * (bot - top - 2);
    int prevL = CX, prevR = CX;
    for (int y = top; y <= bot; y++) {
      float hw = halfWidth(y);
      int xl = (int)roundf(CX - hw), xr = (int)roundf(CX + hw);
      if (outline) {                                  // 윤곽선 (행 사이를 선으로 이어 빈틈 없앰)
        _d->drawLine(prevL + _ox, y - 1 + _oy, xl + _ox, y + _oy, SSD1306_WHITE);
        _d->drawLine(prevR + _ox, y - 1 + _oy, xr + _ox, y + _oy, SSD1306_WHITE);
      }
      prevL = xl; prevR = xr;
      for (int x = xl + 2; x <= xr - 2; x++) {        // 물 채우기 (테두리와 1px 간격)
        float wave = still ? 0 : 1.3f * sinf(x * 0.45f + _phase);
        if (y >= surface + wave && y < bot - 1) _d->drawPixel(x + _ox, y + _oy, SSD1306_WHITE);
      }
    }
    if (outline) _d->drawLine(prevL + _ox, bot + _oy, prevR + _ox, bot + _oy, SSD1306_WHITE);
    _surfaceY = surface;
  }

  void updateParticles(uint32_t now, float dt, const UiModel &m) {
    // 평상시: 가끔 수면에서 '증발' 입자가 올라감 (시간이 지날수록 자주)
    if (!_anim && !m.reminder && !m.lifted && now - _lastSpawn > (uint32_t)(2600 - 1800 * min(1.0f, 1 - _shownLevel))) {
      _lastSpawn = now;
      for (uint8_t i = 0; i < NP; i++) if (!_p[i].alive) {
        float hw = halfWidth(_surfaceY);
        if (hw < 4) break;
        _p[i] = {true, 0, CX + (float)random((int)-hw + 3, (int)hw - 2), _surfaceY - 2, 0, -9.0f, 1400, now};
        break;
      }
    }
    for (uint8_t i = 0; i < NP; i++) {
      Particle &p = _p[i];
      if (!p.alive) continue;
      if (now - p.born > p.life) { p.alive = false; continue; }
      if (p.kind == 0) { p.y += p.vy * dt; p.x += sinf((now - p.born) * 0.01f) * 0.15f; }   // 증발: 천천히 위로 흔들
      else { p.vy += 18.0f * dt; p.x += p.vx * dt * 8; p.y += p.vy * dt * 8; }                       // 튀는 물: 포물선
      if ((now / 120 + i) % 5 != 0) _d->drawPixel((int)p.x + _ox, (int)p.y + _oy, SSD1306_WHITE);
    }
  }

  void invertedLabel(int x, int y, const char *s, bool on) {
    int w = strlen(s) * 6 + 3;
    if (on) { _d->fillRect(x - 2, y - 2, w, 11, SSD1306_WHITE); _d->setTextColor(SSD1306_BLACK); }
    _d->setCursor(x, y); _d->print(s);
    _d->setTextColor(SSD1306_WHITE);
  }

  struct Particle { bool alive; uint8_t kind; float x, y, vx, vy; uint32_t life, born; };  // kind 0=증발, 1=튀는 물
  Particle _p[NP] = {};
  Adafruit_SSD1306 *_d = nullptr;
  float _shownLevel = 1, _animFrom = 1, _phase = 0, _surfaceY = TIP;
  bool _anim = false;
  uint32_t _animStart = 0, _toastUntil = 0, _lastFrame = 0, _lastSpawn = 0;
  uint16_t _lastMl = 0;
  int _ox = 0, _oy = 0;
};
