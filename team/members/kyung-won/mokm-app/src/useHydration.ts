// 물병이 보낸 "오늘 마신 양" 변화를 마신 기록으로 바꾸고, 저장하고, 화면용 값을 계산한다.
import { useEffect, useMemo, useRef, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { BottleLink, DrinkEvent } from './types';

const EVENTS_KEY = 'mokm.events.v1';
const SETTINGS_KEY = 'mokm.settings.v1';

export interface Settings {
  /** 하루 목표 (mL) */
  goalMl: number;
  /** 이 시간(분) 동안 안 마시면 알림 화면을 띄움 */
  alertMin: number;
}
export const DEFAULT_SETTINGS: Settings = { goalMl: 2000, alertMin: 60 };
export const GOAL_RANGE = { min: 250, max: 6000, step: 250 }; // 펌웨어 목표 범위와 같음
export const ALERT_RANGE = { min: 1, max: 240 };

// 스누즈: 처음 누르면 30분, 누를 때마다 처음 누른 때부터 30분씩 더 (최대 3단계=90분). 끝나면 자동 해제.
const SNOOZE_KEY = 'mokm.snooze.v1';
export const SNOOZE_STEP_MIN = 30;
export const SNOOZE_MAX_LEVEL = 3;
interface Snooze {
  start: number;
  level: number;
}
const snoozeUntil = (z: Snooze) => z.start + z.level * SNOOZE_STEP_MIN * 60_000;

export function dayStart(t: number): number {
  const d = new Date(t);
  d.setHours(0, 0, 0, 0);
  return d.getTime();
}

export function useHydration(link: BottleLink) {
  const [events, setEvents] = useState<DrinkEvent[]>([]);
  const [settings, setSettingsState] = useState<Settings>(DEFAULT_SETTINGS);
  const [connected, setConnected] = useState(false);
  const [now, setNow] = useState(Date.now());
  // 알림 화면을 닫은 시각. 그 뒤로 다시 alertMin 이 지나야 또 울림.
  const [dismissedAt, setDismissedAt] = useState(0);
  const [snooze, setSnooze] = useState<Snooze | null>(null);
  // 물병이 직접 알려 준 "마지막으로 마신 시각" (있으면 앱이 센 기록보다 우선)
  const [deviceLast, setDeviceLast] = useState<number | null>(null);
  const startedAt = useRef(Date.now());
  const lastTotal = useRef<number | null>(null);
  const loaded = useRef(false);

  // 저장된 기록·설정 불러오기
  useEffect(() => {
    Promise.all([
      AsyncStorage.getItem(EVENTS_KEY),
      AsyncStorage.getItem(SETTINGS_KEY),
      AsyncStorage.getItem(SNOOZE_KEY),
    ])
      .then(([e, s, z]) => {
        if (e) setEvents(JSON.parse(e));
        if (s) setSettingsState({ ...DEFAULT_SETTINGS, ...JSON.parse(s) });
        if (z) setSnooze(JSON.parse(z));
      })
      .catch(() => {})
      .finally(() => (loaded.current = true));
  }, []);

  // 저장 (불러오기 전에는 덮어쓰지 않음)
  useEffect(() => {
    if (loaded.current) AsyncStorage.setItem(EVENTS_KEY, JSON.stringify(events)).catch(() => {});
  }, [events]);
  useEffect(() => {
    if (loaded.current) AsyncStorage.setItem(SETTINGS_KEY, JSON.stringify(settings)).catch(() => {});
  }, [settings]);

  useEffect(() => {
    if (loaded.current) AsyncStorage.setItem(SNOOZE_KEY, JSON.stringify(snooze)).catch(() => {});
  }, [snooze]);

  const snoozeActive = snooze !== null && now < snoozeUntil(snooze);

  // 스누즈 상태를 물병(LED)에 전달
  useEffect(() => {
    link.setSnooze?.(snoozeActive);
  }, [link, snoozeActive]);

  // 1초마다 "안 마신 시간" 갱신
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  // 앱에서 정한 목표를 물병에 알림 (연결되면 한 번 더 쓴다)
  useEffect(() => {
    link.setGoal?.(settings.goalMl);
  }, [link, settings.goalMl, connected]);

  // 물병 연결
  useEffect(() => {
    lastTotal.current = null;
    setDeviceLast(null);
    setConnected(false);
    const offS = link.onSinceLast?.((sec) => setDeviceLast(Date.now() - sec * 1000));
    const offC = link.onConnection(setConnected);
    const offI = link.onIntake((total) => {
      const prev = lastTotal.current;
      lastTotal.current = total;
      // 첫 값은 기준일 뿐, 늘어난 만큼만 마신 것으로 기록 (자정 초기화로 줄면 새로 시작)
      if (prev !== null && total > prev) {
        setEvents((e) => [...e, { t: Date.now(), ml: total - prev }]);
      }
    });
    link.start();
    return () => {
      offS?.();
      offC();
      offI();
      link.stop();
    };
  }, [link]);

  return useMemo(() => {
    const today0 = dayStart(now);
    const todayEvents = events.filter((e) => e.t >= today0);
    const todayMl = todayEvents.reduce((s, e) => s + e.ml, 0);
    const last = deviceLast ?? (events.length ? events[events.length - 1].t : null);
    // 기록이 없으면 앱을 켠 때부터 센다
    const sinceLastMs = now - (last ?? startedAt.current);
    const hourly = new Array(24).fill(0) as number[];
    todayEvents.forEach((e) => (hourly[new Date(e.t).getHours()] += e.ml));
    const alertMs = settings.alertMin * 60_000;
    // 스누즈 중에는 물을 안 마셔도 알림을 띄우지 않음
    const alerting = connected && !snoozeActive && sinceLastMs >= alertMs && now - dismissedAt >= alertMs;
    return {
      connected,
      now,
      settings,
      todayMl,
      hasEvents: last !== null,
      sinceLastMs,
      todayEvents,
      hourly,
      alerting,
      snoozeActive,
      snoozeLevel: snoozeActive ? snooze!.level : 0,
      snoozeUntil: snoozeActive ? snoozeUntil(snooze!) : null,
      pressSnooze: () =>
        setSnooze((z) => {
          const t = Date.now();
          if (z && t < snoozeUntil(z)) {
            return z.level >= SNOOZE_MAX_LEVEL ? z : { start: z.start, level: z.level + 1 };
          }
          return { start: t, level: 1 };
        }),
      resetSnooze: () => setSnooze(null),
      dismissAlert: () => setDismissedAt(Date.now()),
      setSettings: (p: Partial<Settings>) => setSettingsState((s) => ({ ...s, ...p })),
      clear: () => {
        setEvents([]);
        lastTotal.current = null;
        startedAt.current = Date.now();
      },
    };
  }, [events, connected, now, settings, dismissedAt, snooze, snoozeActive, deviceLast]);
}
