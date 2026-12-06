// 웹 블루투스(Web Bluetooth)로 목말람 물병에 연결한다. iPhone 에서는 Bluefy 브라우저에서만 동작한다.
// 펌웨어 쪽 규격은 sketches/09_final_firmware/BleLink.h 와 같다 (모든 값 little-endian).
import { BottleLink } from './types';

const SVC = '96b20001-8bd5-4438-9a3d-ed0b961c7ccd';
const INTAKE = '96b20002-8bd5-4438-9a3d-ed0b961c7ccd'; // uint16 mL, read+notify
const GOAL = '96b20003-8bd5-4438-9a3d-ed0b961c7ccd'; // uint16 mL, read+write
const SINCE = '96b20010-8bd5-4438-9a3d-ed0b961c7ccd'; // uint32 초, read+notify

export function webBluetoothAvailable(): boolean {
  return typeof navigator !== 'undefined' && !!(navigator as any).bluetooth;
}

/** 사용자 터치(버튼) 안에서 호출해야 한다. 기기를 고르는 창이 뜬다. 취소하면 예외. */
export async function pickBottle(): Promise<BottleLink> {
  const nav = navigator as any;
  const device = await nav.bluetooth.requestDevice({ filters: [{ services: [SVC] }] });

  const connListeners = new Set<(c: boolean) => void>();
  const intakeListeners = new Set<(ml: number) => void>();
  const sinceListeners = new Set<(sec: number) => void>();
  let goalChar: any = null;
  let pendingGoal: number | null = null;

  const u16 = (dv: DataView) => dv.getUint16(0, true);
  const u32 = (dv: DataView) => dv.getUint32(0, true);
  const writeGoal = (ml: number) => {
    const b = new Uint8Array([ml & 255, (ml >> 8) & 255]);
    return goalChar.writeValue(b).catch(() => {});
  };

  device.addEventListener('gattserverdisconnected', () => connListeners.forEach((cb) => cb(false)));

  return {
    onConnection(cb) {
      connListeners.add(cb);
      return () => connListeners.delete(cb);
    },
    onIntake(cb) {
      intakeListeners.add(cb);
      return () => intakeListeners.delete(cb);
    },
    onSinceLast(cb) {
      sinceListeners.add(cb);
      return () => sinceListeners.delete(cb);
    },
    setGoal(ml) {
      if (goalChar) writeGoal(ml);
      else pendingGoal = ml; // 아직 연결 중이면 연결 뒤에 쓴다
    },
    start() {
      (async () => {
        const server = await device.gatt.connect();
        const svc = await server.getPrimaryService(SVC);
        const intake = await svc.getCharacteristic(INTAKE);
        const since = await svc.getCharacteristic(SINCE);
        goalChar = await svc.getCharacteristic(GOAL);

        intake.addEventListener('characteristicvaluechanged', (e: any) =>
          intakeListeners.forEach((cb) => cb(u16(e.target.value)))
        );
        since.addEventListener('characteristicvaluechanged', (e: any) =>
          sinceListeners.forEach((cb) => cb(u32(e.target.value)))
        );
        await intake.startNotifications();
        await since.startNotifications();

        connListeners.forEach((cb) => cb(true));
        intakeListeners.forEach(async (cb) => cb(u16(await intake.readValue())));
        sinceListeners.forEach(async (cb) => cb(u32(await since.readValue())));
        if (pendingGoal !== null) writeGoal(pendingGoal);
      })().catch((e) => {
        console.error('[mokm BLE] 연결 실패:', e?.name, e?.message ?? e); // 원인을 콘솔에서 볼 수 있게
        connListeners.forEach((cb) => cb(false));
      });
    },
    stop() {
      try {
        device.gatt?.disconnect();
      } catch {}
    },
  };
}
