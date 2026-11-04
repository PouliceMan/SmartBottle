// Host test for src/SmartBottle/cooldown_rule.h (no Arduino needed).
// Build + run:  g++ -std=c++17 -Wall -Wextra -I../../src/SmartBottle test_cooldown_rule.cpp -o t && ./t
#include <cstdio>
#include <cstdlib>
#include "cooldown_rule.h"

using Cooldown::Result;
using Cooldown::Rule;

static int failures = 0;
#define CHECK(cond)                                                     \
  do {                                                                  \
    if (!(cond)) { std::printf("FAIL line %d: %s\n", __LINE__, #cond); failures++; } \
  } while (0)

// Same values as config.h (CHARGE_COOLDOWN_MIN_MS / MAX_MS, COOLDOWN_CHECK_MS, COOLDOWN_STABLE_G).
static Rule make() { return Rule(120000, 1200000, 60000, 0.5f); }

// Drive the rule with 1 ms steps from t0 to t1 using a reading function g(t); returns the first non-WAIT
// result and its time, or WAIT if none.
template <typename F>
static Result run(Rule& r, uint32_t t0, uint32_t t1, F g, bool valid, uint32_t* at) {
  for (uint32_t t = t0; t != t1; t += 1000) {  // 1 s loop period is enough for 60 s checks
    const Result res = r.update(t, valid, g(t));
    if (res != Result::WAIT) { *at = t; return res; }
  }
  return Result::WAIT;
}

int main() {
  uint32_t at = 0;

  {  // 1. Already stable: exits at the minimum (checks at 60 s and 120 s)
    Rule r = make(); r.begin(0);
    CHECK(run(r, 0, 2000000, [](uint32_t) { return 500.0f; }, true, &at) == Result::STABLE);
    CHECK(at == 120000);
  }
  {  // 2. Exponential thermal drift 8 g * exp(-t/600 s): stable once 60 s steps differ < 0.5 g
    Rule r = make(); r.begin(0);
    auto g = [](uint32_t t) { return 500.0f + 8.0f * expf(-(float)t / 600000.0f); };
    CHECK(run(r, 0, 2000000, g, true, &at) == Result::STABLE);
    // diff at check t = g(t-60) - g(t) = 8*e^(-(t-60)/600)*(1-e^(-0.1)) < 0.5
    //   ->  t - 60 > 600*ln(8*0.0952/0.5) = 252 s  ->  t > 312 s  ->  first check at 360 s
    CHECK(at == 360000);
    std::printf("drift case exits at %u s, last diff %.3f g\n", at / 1000, r.lastDiffG());
  }
  {  // 3. Never valid (base moving / HX711 missing): timeout at 20 min
    Rule r = make(); r.begin(0);
    CHECK(run(r, 0, 2000000, [](uint32_t) { return 0.0f; }, false, &at) == Result::TIMEOUT);
    CHECK(at == 1200000);
  }
  {  // 4. Steady large drift (1 g/min): timeout
    Rule r = make(); r.begin(0);
    CHECK(run(r, 0, 2000000, [](uint32_t t) { return t / 60000.0f; }, true, &at) == Result::TIMEOUT);
  }
  {  // 5. Invalid check breaks the pair: valid at 60 s, invalid at 120 s, valid 180 s, 240 s -> STABLE at 240 s
    Rule r = make(); r.begin(0);
    Result res = Result::WAIT;
    for (uint32_t t = 0; t <= 300000 && res == Result::WAIT; t += 1000) {
      const bool valid = !(t >= 110000 && t <= 130000);
      res = r.update(t, valid, 500.0f);
      at = t;
    }
    CHECK(res == Result::STABLE);
    CHECK(at == 240000);
  }
  {  // 6. millis() wrap during the cool-down
    Rule r = make();
    const uint32_t t0 = 0xFFFFFFFFu - 30000u;
    r.begin(t0);
    CHECK(run(r, t0, t0 + 2000000u, [](uint32_t) { return 42.0f; }, true, &at) == Result::STABLE);
    CHECK(at - t0 == 120000u);
  }
  {  // 7. Restart (charger plugged in again during COOLDOWN): begin() resets the timers and the pair
    Rule r = make(); r.begin(0);
    r.update(60000, true, 500.0f);
    r.begin(90000);
    CHECK(r.update(150000, true, 500.0f) == Result::WAIT);   // first check after restart: only stores
    CHECK(r.update(210000, true, 500.2f) == Result::STABLE); // 120 s after restart, diff 0.2 g
  }

  std::printf(failures ? "%d FAILURE(S)\n" : "all cooldown_rule tests passed\n", failures);
  return failures ? EXIT_FAILURE : EXIT_SUCCESS;
}
