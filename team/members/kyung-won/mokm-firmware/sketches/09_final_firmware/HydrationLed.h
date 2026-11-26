#pragma once
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
// =====================================================================
//  HydrationLed : WS2812B 24구 링으로 "마신 지 얼마나 됐나" 를 색으로 표현
//
//  progress = 경과시간 / 알림시간  (0 = 방금 마심, 1 = 알림 시점, 1.5+ = 많이 지남)
//   - 평상시   : progress 에 따라 옅은 파랑 → ... → 주황(1.0) → 빨강(1.5) 으로 서서히 변함
//   - 알림     : 같은 색으로 '숨쉬기'(밝기 천천히 오르내림). 오래되면 조금 빨라짐
//   - 알림 피로 방지 : 알림이 calmAfterMs 이상 계속되면 1분에 몇 번만 숨쉬기
//   - 마심     : 파란 물결이 링을 두 바퀴 도는 축하 애니메이션
//   - 빈 병    : 흰빛 점 두 개가 천천히 회전 (리필 요청)
//   - 들고 있음 : 꺼짐 (공중에서는 보이지 않으니 전력 절약)
//
//  밝기는 setBrightness() 대신 직접 스케일 (Adafruit 권장: setBrightness 는 setup 에서 1회만)
//  시뮬레이터(web)의 LED 링과 같은 색 계산 로직입니다.
// =====================================================================
struct RGB8 { uint8_t r, g, b; };

enum class LedPalette : uint8_t { SKY_AMBER_RED = 0, HUE_SWEEP = 1, VIA_VIOLET = 2 };
enum class LedStyle   : uint8_t { HALO = 0, ARC = 1 };
enum class LedMode    : uint8_t { NORMAL, LIFTED, EMPTY, OFF };

class HydrationLed {
public:
  LedPalette palette   = LedPalette::SKY_AMBER_RED;
  LedStyle   style     = LedStyle::HALO;
  uint8_t    baseLevel = 70;     // 평상시 밝기 (0~255, 감마 적용 전 '체감' 밝기)
  uint8_t    peakLevel = 200;    // 알림 숨쉬기 최대 밝기
  uint32_t   calmAfterMs = 5UL * 60UL * 1000UL;   // 알림이 이만큼 지속되면 '조용한 알림'으로
  bool       calmMode  = true;

  void begin(Adafruit_NeoPixel *s) { _s = s; }
  void celebrate(uint32_t now) { _celebrateStart = now; _celebrating = true; }

  // 팔레트 색 (progress 0 ~ 1.5)
  static RGB8 paletteColor(LedPalette p, float x) {
    x = constrain(x, 0.0f, 1.5f);
    switch (p) {
      case LedPalette::HUE_SWEEP: {                 // 색상환: 파랑 → 초록 → 노랑 → 주황 → 빨강
        float hue = 200.0f * (1.0f - min(1.0f, x / 1.25f));
        return hsv(hue, 0.85f + 0.15f * min(1.0f, x), 1.0f);
      }
      case LedPalette::VIA_VIOLET: {                // 보라를 거쳐 빨강 (초록 없이)
        static const float st[] = {0.0f, 0.5f, 0.85f, 1.0f, 1.5f};
        static const RGB8  c[]  = {{60, 170, 255}, {140, 110, 255}, {230, 60, 200}, {255, 40, 90}, {255, 0, 0}};
        return lerpStops(st, c, 5, x);
      }
      default: {                                    // 옅은 파랑 → 흰빛 → 호박색 → 주황(알림) → 빨강
        static const float st[] = {0.0f, 0.4f, 0.7f, 1.0f, 1.5f};
        static const RGB8  c[]  = {{40, 160, 255}, {120, 200, 255}, {255, 190, 80}, {255, 100, 0}, {255, 0, 0}};
        return lerpStops(st, c, 5, x);
      }
    }
  }

  void render(float progress, bool reminder, LedMode mode, uint32_t now) {
    if (!_s) return;
    const uint16_t n = _s->numPixels();

    if (reminder) { if (_remindStart == 0) _remindStart = now ? now : 1; }
    else _remindStart = 0;

    if (mode == LedMode::OFF || mode == LedMode::LIFTED) { fillAll(0, 0, 0); show(); return; }

    if (_celebrating) {                              // 마심 축하: 파란 물결 2바퀴 (1.2초)
      uint32_t t = now - _celebrateStart;
      if (t > 1200) _celebrating = false;
      else {
        float head = (t / 600.0f) * n;
        for (uint16_t i = 0; i < n; i++) {
          float d = fmodf(head - i + n * 4, (float)n);   // 머리에서 뒤로 떨어진 거리
          float a = d < 7 ? (1.0f - d / 7.0f) : 0.0f;
          float fade = 1.0f - t / 1200.0f * 0.5f;
          setScaled(i, {60, 180, 255}, levelToScale(peakLevel) * a * fade + levelToScale(baseLevel) * 0.3f);
        }
        show(); return;
      }
    }

    if (mode == LedMode::EMPTY) {                    // 빈 병: 마주보는 두 점 회전
      float head = fmodf(now / 2000.0f * n, (float)n);
      for (uint16_t i = 0; i < n; i++) {
        float d1 = fabsf(i - head), d2 = fabsf(i - fmodf(head + n / 2.0f, (float)n));
        d1 = min(d1, n - d1); d2 = min(d2, n - d2);
        float a = max(0.0f, 1.0f - min(d1, d2) / 2.5f);
        setScaled(i, {180, 220, 255}, levelToScale(baseLevel + 40) * a);
      }
      show(); return;
    }

    RGB8 c = paletteColor(palette, progress);
    float level = baseLevel;
    if (reminder) {
      float period = progress > 1.5f ? 1600.0f : 2800.0f;
      uint32_t t = now - _remindStart;
      bool calm = calmMode && t > calmAfterMs;
      if (calm) t = (t - calmAfterMs) % 60000UL;    // 조용한 알림: 60초마다 3번만 숨쉬기
      float wave = 0.5f - 0.5f * cosf(2 * PI * (t % (uint32_t)period) / period);
      if (calm && t > 3 * period) wave = 0;
      level = baseLevel + (peakLevel - baseLevel) * wave;
    }
    float scale = levelToScale(level);

    if (style == LedStyle::ARC && !reminder) {       // 남은 시간만큼만 호(arc)로 표시
      float remain = constrain(1.0f - progress, 0.0f, 1.0f) * n;
      for (uint16_t i = 0; i < n; i++) {
        float a = constrain(remain - i, 0.0f, 1.0f);
        setScaled(i, c, scale * a);
      }
    } else {
      for (uint16_t i = 0; i < n; i++) setScaled(i, c, scale);
    }
    show();
  }

  // 마지막 프레임 기준 추정 전류(mA). WS2812B 대략: 대기 ~0.9mA/개 + 채널당 최대 ~12mA
  float estimateCurrentmA() const { return _estmA; }

  static float levelToScale(float level) {          // 감마 2.2 : 사람 눈의 밝기 감각 보정
    level = constrain(level, 0.0f, 255.0f);
    return powf(level / 255.0f, 2.2f);
  }

private:
  static RGB8 lerpStops(const float *st, const RGB8 *c, int n, float x) {
    for (int i = 0; i < n - 1; i++) {
      if (x <= st[i + 1]) {
        float t = (x - st[i]) / (st[i + 1] - st[i]);
        return {(uint8_t)(c[i].r + (c[i + 1].r - c[i].r) * t),
                (uint8_t)(c[i].g + (c[i + 1].g - c[i].g) * t),
                (uint8_t)(c[i].b + (c[i + 1].b - c[i].b) * t)};
      }
    }
    return c[n - 1];
  }

  static RGB8 hsv(float h, float s, float v) {
    float c = v * s, hp = h / 60.0f, x = c * (1 - fabsf(fmodf(hp, 2) - 1)), r = 0, g = 0, b = 0;
    if (hp < 1) { r = c; g = x; } else if (hp < 2) { r = x; g = c; } else if (hp < 3) { g = c; b = x; }
    else if (hp < 4) { g = x; b = c; } else if (hp < 5) { r = x; b = c; } else { r = c; b = x; }
    float m = v - c;
    return {(uint8_t)((r + m) * 255), (uint8_t)((g + m) * 255), (uint8_t)((b + m) * 255)};
  }

  void setScaled(uint16_t i, RGB8 c, float scale) {
    scale = constrain(scale, 0.0f, 1.0f);
    uint8_t r = (uint8_t)roundf(c.r * scale), g = (uint8_t)roundf(c.g * scale), b = (uint8_t)roundf(c.b * scale);
    _s->setPixelColor(i, r, g, b);
    _sum += r + g + b;
  }
  void fillAll(uint8_t r, uint8_t g, uint8_t b) {
    for (uint16_t i = 0; i < _s->numPixels(); i++) _s->setPixelColor(i, r, g, b);
    _sum += (uint32_t)(r + g + b) * _s->numPixels();
  }
  void show() {
    _s->show();
    _estmA = 0.9f * _s->numPixels() + _sum / 255.0f * 12.0f;
    _sum = 0;
  }

  Adafruit_NeoPixel *_s = nullptr;
  bool _celebrating = false;
  uint32_t _celebrateStart = 0, _remindStart = 0, _sum = 0;
  float _estmA = 0;
};
