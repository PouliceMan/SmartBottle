// 시뮬레이터: 실제 물병 없이 앱을 시험하기 위한 가짜 물병.
// 1분마다 한 모금(40~120 mL)을 마신 것처럼 "오늘 마신 양"을 올린다.
// setPaused(true) 로 마시기를 멈추면 "안 마신 시간 알림"을 시험할 수 있다.
import { BottleLink } from './types';

export const SIP_INTERVAL_MS = 60_000;

export interface MockBottle extends BottleLink {
  setPaused(paused: boolean): void;
}

export function createMockBottle(startMl = 0): MockBottle {
  let total = startMl;
  let paused = false;
  let timer: ReturnType<typeof setInterval> | undefined;
  const connListeners = new Set<(c: boolean) => void>();
  const intakeListeners = new Set<(ml: number) => void>();

  return {
    onConnection(cb) {
      connListeners.add(cb);
      return () => connListeners.delete(cb);
    },
    onIntake(cb) {
      intakeListeners.add(cb);
      return () => intakeListeners.delete(cb);
    },
    setPaused(p) {
      paused = p;
    },
    start() {
      connListeners.forEach((cb) => cb(true));
      intakeListeners.forEach((cb) => cb(total));
      timer = setInterval(() => {
        if (paused) return;
        total += 40 + Math.round(Math.random() * 80);
        intakeListeners.forEach((cb) => cb(total));
      }, SIP_INTERVAL_MS);
    },
    stop() {
      if (timer) clearInterval(timer);
      connListeners.forEach((cb) => cb(false));
    },
  };
}
