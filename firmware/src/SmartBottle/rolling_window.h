/**
 * @file rolling_window.h
 * @brief Fixed-size ring buffer with mean / standard deviation / median over the newest k samples.
 */
#pragma once
#include <Arduino.h>
#include <math.h>

template <typename T, uint8_t N>
class RollingWindow {
 public:
  void clear() { count_ = 0; head_ = 0; }
  void push(T v) {
    buf_[head_] = v;
    head_ = (head_ + 1) % N;
    if (count_ < N) count_++;
  }
  uint8_t count() const { return count_; }
  bool full() const { return count_ == N; }

  // i = 0 is the newest sample.
  T newest(uint8_t i = 0) const { return buf_[(head_ + N - 1 - i) % N]; }

  // Mean of the newest k samples (k clipped to count). Computed relative to the newest sample to keep
  // float precision with 24-bit raw HX711 counts.
  double mean(uint8_t k = N) const {
    k = clip(k);
    if (k == 0) return 0.0;
    const double ref = (double)newest(0);
    double s = 0.0;
    for (uint8_t i = 0; i < k; i++) s += (double)newest(i) - ref;
    return ref + s / k;
  }

  // Sample standard deviation (n - 1) of the newest k samples.
  double stddev(uint8_t k = N) const {
    k = clip(k);
    if (k < 2) return 0.0;
    const double m = mean(k);
    double s2 = 0.0;
    for (uint8_t i = 0; i < k; i++) {
      const double d = (double)newest(i) - m;
      s2 += d * d;
    }
    return sqrt(s2 / (k - 1));
  }

  // Median of the newest k samples (insertion sort on a copy; k <= N is small).
  T median(uint8_t k = N) const {
    k = clip(k);
    if (k == 0) return T();
    T tmp[N];
    for (uint8_t i = 0; i < k; i++) tmp[i] = newest(i);
    for (uint8_t i = 1; i < k; i++) {
      T v = tmp[i];
      int8_t j = i - 1;
      while (j >= 0 && tmp[j] > v) { tmp[j + 1] = tmp[j]; j--; }
      tmp[j + 1] = v;
    }
    if (k % 2) return tmp[k / 2];
    return (T)(((double)tmp[k / 2 - 1] + (double)tmp[k / 2]) / 2.0);
  }

 private:
  uint8_t clip(uint8_t k) const { return k > count_ ? count_ : k; }
  T buf_[N];
  uint8_t count_ = 0;
  uint8_t head_ = 0;
};
