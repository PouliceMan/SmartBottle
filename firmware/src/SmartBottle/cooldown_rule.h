/**
 * @file cooldown_rule.h
 * @brief Exit rule for the post-charge COOLDOWN state (O43). Pure logic, no Arduino dependency (host-tested).
 *
 * Every checkMs the caller offers one rest reading (or "no valid reading" while the base moves / the HX711
 * has no rest window). The state ends:
 *   STABLE  when two consecutive valid readings differ by less than stableG and at least minMs have passed;
 *   TIMEOUT when maxMs have passed, whatever the readings do.
 * A check without a valid reading breaks the pair, so the next two valid readings must agree again.
 * Unsigned millis() differences make it safe across the 49.7-day wrap.
 */
#pragma once
#include <stdint.h>
#include <math.h>

namespace Cooldown {

enum class Result : uint8_t { WAIT, STABLE, TIMEOUT };

class Rule {
 public:
  Rule(uint32_t minMs, uint32_t maxMs, uint32_t checkMs, float stableG)
      : minMs_(minMs), maxMs_(maxMs), checkMs_(checkMs), stableG_(stableG) {}

  void begin(uint32_t now) {
    startMs_ = lastCheckMs_ = now;
    hasPrev_ = false;
    lastDiffG_ = NAN;
  }

  bool checkDue(uint32_t now) const { return now - lastCheckMs_ >= checkMs_; }

  // Call every loop. 'valid' and 'grams' are used only when a check is due.
  Result update(uint32_t now, bool valid, float grams) {
    const uint32_t elapsed = now - startMs_;
    if (checkDue(now)) {
      lastCheckMs_ = now;
      if (valid) {
        if (hasPrev_) {
          lastDiffG_ = fabsf(grams - prevG_);
          if (lastDiffG_ < stableG_ && elapsed >= minMs_) return Result::STABLE;
        }
        prevG_ = grams;
        hasPrev_ = true;
      } else {
        hasPrev_ = false;
        lastDiffG_ = NAN;
      }
    }
    return (elapsed >= maxMs_) ? Result::TIMEOUT : Result::WAIT;
  }

  uint32_t elapsedMs(uint32_t now) const { return now - startMs_; }
  float lastDiffG() const { return lastDiffG_; }  // NAN until two valid readings in a row exist

 private:
  uint32_t minMs_, maxMs_, checkMs_;
  float stableG_;
  uint32_t startMs_ = 0, lastCheckMs_ = 0;
  bool hasPrev_ = false;
  float prevG_ = 0.0f;
  float lastDiffG_ = NAN;
};

}  // namespace Cooldown
