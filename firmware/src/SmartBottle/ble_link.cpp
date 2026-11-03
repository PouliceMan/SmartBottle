#include "ble_link.h"
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>

static BLEServer* server = nullptr;
static BLEService* service = nullptr;
static BLECharacteristic* chrIntake = nullptr;
static BLECharacteristic* chrGoal = nullptr;
static BLECharacteristic* chrTime = nullptr;
static BleLink* self = nullptr;

class GoalCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* c) override { if (self) self->postGoal(c->getData(), c->getLength()); }
};
class TimeCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* c) override { if (self) self->postTime(c->getData(), c->getLength()); }
};
static GoalCallbacks goalCb;
static TimeCallbacks timeCb;

// Little-endian helpers (GATT convention, and the C3's native byte order).
static uint16_t rdU16(const uint8_t* d) { return (uint16_t)(d[0] | (d[1] << 8)); }
static uint32_t rdU32(const uint8_t* d) {
  return (uint32_t)d[0] | ((uint32_t)d[1] << 8) | ((uint32_t)d[2] << 16) | ((uint32_t)d[3] << 24);
}
static void wrU16(uint8_t* d, uint16_t v) { d[0] = (uint8_t)v; d[1] = (uint8_t)(v >> 8); }
static void wrU32(uint8_t* d, uint32_t v) { wrU16(d, (uint16_t)v); wrU16(d + 2, (uint16_t)(v >> 16)); }

// ---------------------------------------------------------------------------
void BleLink::openWindow(uint32_t now) {
  windowOpen_ = true;
  windowStartMs_ = now;
  windowLenMs_ = BLE_WINDOW_MS;
}

bool BleLink::connected() const {
  return active_ && server != nullptr && server->getConnectedCount() > 0;
}

void BleLink::update(uint32_t now, bool externalPower) {
  if (!BLE_ENABLED) return;  // sim build: radio never started, active() stays false
  if (wasExternal_ && !externalPower) {  // charger removed: give a running sync time to finish
    windowOpen_ = true;
    windowStartMs_ = now;
    windowLenMs_ = BLE_LINGER_MS;
  }
  wasExternal_ = externalPower;
  if (windowOpen_ && now - windowStartMs_ >= windowLenMs_) windowOpen_ = false;

  const bool conn = connected();
  if (conn && !wasConnected_) { connectedSinceMs_ = now; Serial.println(F("[BLE] app connected")); }
  if (!conn && wasConnected_) Serial.println(F("[BLE] app disconnected"));
  wasConnected_ = conn;

  const bool connKeep = conn && (externalPower || now - connectedSinceMs_ < BLE_MAX_CONNECTED_MS);
  const bool want = externalPower || windowOpen_ || connKeep;
  if (want && !active_) {
    if (failed_ && now - failMs_ < BLE_RETRY_MS) return;  // init failed recently: do not retry every loop
    start(now);
  } else if (!want && active_) {
    stop();
  }
}

void BleLink::start(uint32_t now) {
  self = this;
  if (!BLEDevice::init(BLE_DEVICE_NAME)) {
    Serial.println(F("[BLE] init failed, retry later"));
    failed_ = true;
    failMs_ = now;
    return;
  }
  failed_ = false;
  server = BLEDevice::createServer();
  server->advertiseOnDisconnect(true);
  service = server->createService(BLE_UUID_SERVICE);
  chrIntake = service->createCharacteristic(BLE_UUID_INTAKE,
                                            BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  chrGoal = service->createCharacteristic(BLE_UUID_GOAL,
                                          BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_WRITE);
  chrTime = service->createCharacteristic(BLE_UUID_TIME,
                                          BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_WRITE);
  chrGoal->setCallbacks(&goalCb);
  chrTime->setCallbacks(&timeCb);
  active_ = true;
  pushValues(false);
  service->start();

  BLEAdvertising* adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(BLE_UUID_SERVICE);
  adv->setScanResponse(true);
  BLEDevice::startAdvertising();
  wasConnected_ = false;
  lastNotifiedIntake_ = intakeMl_;
  Serial.printf("[BLE] on, advertising as \"%s\" (free heap %u B)\n", BLE_DEVICE_NAME, (unsigned)ESP.getFreeHeap());
}

void BleLink::stop() {
  // deinit(false) stops the host and the controller and deletes the server, but the library leaves the
  // service and characteristic objects alive (BLEServer has no destructor). The characteristics are deleted
  // here; ~BLEService is private, so the service object (estimated ~0.5 kB with its maps) leaks once per
  // window. The free-heap log lines let the bench measure it (firmware/STATUS.md open task).
  BLEDevice::deinit(false);
  delete chrIntake;
  delete chrGoal;
  delete chrTime;
  chrIntake = chrGoal = chrTime = nullptr;
  service = nullptr;
  server = nullptr;
  active_ = false;
  wasConnected_ = false;
  Serial.printf("[BLE] off (free heap %u B)\n", (unsigned)ESP.getFreeHeap());
}

void BleLink::pushValues(bool notifyIntake) {
  if (!active_) return;
  uint8_t b[6];
  wrU16(b, intakeMl_);
  chrIntake->setValue(b, 2);
  if (notifyIntake) chrIntake->notify();
  wrU16(b, goalMl_);
  chrGoal->setValue(b, 2);
  wrU32(b, epochS_);
  wrU16(b + 4, (uint16_t)tzMin_);
  chrTime->setValue(b, 6);
}

void BleLink::setIntake(uint16_t ml) {
  intakeMl_ = ml;
  if (!active_) return;
  const bool changed = ml != lastNotifiedIntake_;
  lastNotifiedIntake_ = ml;
  pushValues(changed && connected());
}

void BleLink::setGoal(uint16_t ml) {
  goalMl_ = ml;
  pushValues(false);
}

void BleLink::setTime(uint32_t epochS, int16_t tzMin) {
  epochS_ = epochS;
  tzMin_ = tzMin;
  pushValues(false);
}

// ---------------------------------------------------------------------------
void BleLink::postGoal(const uint8_t* d, size_t n) {
  if (n != 2) return;  // malformed: ignored; the stored value is re-published by the next setGoal()
  portENTER_CRITICAL(&mux_);
  pendGoal_ = rdU16(d);
  goalPending_ = true;
  portEXIT_CRITICAL(&mux_);
}

void BleLink::postTime(const uint8_t* d, size_t n) {
  if (n != 4 && n != 6) return;
  portENTER_CRITICAL(&mux_);
  pendTime_.epochS = rdU32(d);
  pendTime_.hasTz = (n == 6);
  pendTime_.tzMin = (n == 6) ? (int16_t)rdU16(d + 4) : 0;
  timePending_ = true;
  portEXIT_CRITICAL(&mux_);
}

bool BleLink::takeGoal(uint16_t& ml) {
  bool got = false;
  portENTER_CRITICAL(&mux_);
  if (goalPending_) { ml = pendGoal_; goalPending_ = false; got = true; }
  portEXIT_CRITICAL(&mux_);
  return got;
}

bool BleLink::takeTime(TimeSync& t) {
  bool got = false;
  portENTER_CRITICAL(&mux_);
  if (timePending_) { t = pendTime_; timePending_ = false; got = true; }
  portEXIT_CRITICAL(&mux_);
  return got;
}
