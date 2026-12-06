// =====================================================================
//  BleLink.h : 목말람 BLE (앱 연동) — 1단계
//
//  기기 이름: "mokm"   (앱/Bluefy 에서 이 이름으로 찾음)
//  UUID 는 본팀 firmware/ble_protocol.md 와 같은 뿌리(96b2xxxx-…)를 써서 호환되게 하고, 목말람 확장은 0x0010 번대.
//  모든 값은 little-endian.
//
//   서비스  96b20001-8bd5-4438-9a3d-ed0b961c7ccd
//   0002 오늘 마신 양   uint16 mL        read, notify   (본팀 규격과 같음)
//   0003 하루 목표      uint16 mL        read, write    (본팀 규격과 같음, 250~6000, NVS 저장)
//   0010 마신 뒤 경과   uint32 초        read, notify   (목말람 확장: 시계 동기화 없이 "마지막으로 마신 물"을 구함)
//
//  1단계는 전원이 켜져 있는 동안 계속 광고한다 (시험용). 배터리 절약용 "창 열기"는 나중 단계에서 추가.
// =====================================================================
#pragma once
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>

#define MOKM_SVC_UUID     "96b20001-8bd5-4438-9a3d-ed0b961c7ccd"
#define MOKM_INTAKE_UUID  "96b20002-8bd5-4438-9a3d-ed0b961c7ccd"
#define MOKM_GOAL_UUID    "96b20003-8bd5-4438-9a3d-ed0b961c7ccd"
#define MOKM_SINCE_UUID   "96b20010-8bd5-4438-9a3d-ed0b961c7ccd"

class BleLink {
 public:
  bool connected = false;

  // goalMl: 현재 목표(mL). onGoal: 앱이 목표를 바꿨을 때 호출 (저장은 호출한 쪽이 한다)
  void begin(uint16_t goalMl, void (*onGoal)(uint16_t)) {
    _onGoal = onGoal; _goalCur = goalMl;
    BLEDevice::init("mokm");
    _server = BLEDevice::createServer();
    _server->setCallbacks(new ServerCb(this));
    BLEService *svc = _server->createService(MOKM_SVC_UUID);

    _intake = svc->createCharacteristic(MOKM_INTAKE_UUID, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
    _goal   = svc->createCharacteristic(MOKM_GOAL_UUID,   BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_WRITE);
    _since  = svc->createCharacteristic(MOKM_SINCE_UUID,  BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
    _goal->setCallbacks(new GoalCb(this));

    setU16(_intake, 0);
    setU16(_goal, goalMl);
    setU32(_since, 0);

    svc->start();
    BLEAdvertising *adv = BLEDevice::getAdvertising();
    adv->addServiceUUID(MOKM_SVC_UUID);
    adv->setScanResponse(true);
    BLEDevice::startAdvertising();
    _ready = true;
  }

  // 매 루프 호출. 값이 바뀌었을 때만 알림을 보내고, 경과 시간은 10초마다 갱신한다.
  void update(uint32_t now, float todayMl, uint32_t sinceSec) {
    if (!_ready) return;
    uint16_t t = (uint16_t)(todayMl > 65000 ? 65000 : todayMl);
    if (t != _lastToday || _first) {
      _lastToday = t; setU16(_intake, t);
      if (connected) _intake->notify();
      Serial.printf("# BLE 오늘 %u mL 전송 (연결=%d, %lu ms)\n", t, connected, (unsigned long)now);
    }
    if (_first || now - _lastSinceMs >= 10000 || sinceSec + 2 < _lastSinceSec) {   // 마시면 경과가 줄어듦 → 즉시 갱신
      _lastSinceMs = now; _lastSinceSec = sinceSec;
      setU32(_since, sinceSec); if (connected) _since->notify();
      if (sinceSec < 5 || sinceSec % 60 < 10) Serial.printf("# BLE 경과 %lu s 전송 (연결=%d)\n", (unsigned long)sinceSec, connected);
    }
    _first = false;
  }

  void setGoal(uint16_t ml) { if (_ready) setU16(_goal, ml); }

 private:
  struct ServerCb : BLEServerCallbacks {
    BleLink *o; explicit ServerCb(BleLink *p) : o(p) {}
    void onConnect(BLEServer *) override { o->connected = true; Serial.println("# BLE 연결됨"); }
    void onDisconnect(BLEServer *) override {
      o->connected = false; Serial.println("# BLE 끊김 → 다시 광고");
      BLEDevice::startAdvertising();
    }
  };
  struct GoalCb : BLECharacteristicCallbacks {
    BleLink *o; explicit GoalCb(BleLink *p) : o(p) {}
    void onWrite(BLECharacteristic *c) override {
      String v = c->getValue();
      if (v.length() != 2) return;
      uint16_t ml = (uint8_t)v[0] | ((uint8_t)v[1] << 8);
      if (ml < 250 || ml > 6000) { o->setU16(c, o->_goalCur); return; }   // 범위 밖이면 무시하고 이전 값 유지
      o->_goalCur = ml;
      if (o->_onGoal) o->_onGoal(ml);
    }
  };

  static void setU16(BLECharacteristic *c, uint16_t v) { uint8_t b[2] = {(uint8_t)v, (uint8_t)(v >> 8)}; c->setValue(b, 2); }
  static void setU32(BLECharacteristic *c, uint32_t v) {
    uint8_t b[4] = {(uint8_t)v, (uint8_t)(v >> 8), (uint8_t)(v >> 16), (uint8_t)(v >> 24)}; c->setValue(b, 4);
  }

  BLEServer *_server = nullptr;
  BLECharacteristic *_intake = nullptr, *_goal = nullptr, *_since = nullptr;
  void (*_onGoal)(uint16_t) = nullptr;
  bool _ready = false, _first = true;
  uint16_t _lastToday = 0, _goalCur = 2000;
  uint32_t _lastSinceMs = 0, _lastSinceSec = 0;
};
