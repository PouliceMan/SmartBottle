// 물병 연동 앱 공용 타입

/** 한 번 마신 기록 (앱이 "오늘 마신 양"이 늘어난 것을 보고 만든다) */
export interface DrinkEvent {
  /** 마신 시각 (epoch ms) */
  t: number;
  /** 마신 양 (mL) */
  ml: number;
}

/** 물병 연결 계층. 실제 BLE 와 시뮬레이터가 같은 모양을 쓴다. */
export interface BottleLink {
  /** 연결 상태 변화 */
  onConnection(cb: (connected: boolean) => void): () => void;
  /** 물병이 알려 주는 "오늘 마신 양(mL)" (펌웨어 Intake today 특성, notify) */
  onIntake(cb: (todayMl: number) => void): () => void;
  /** 물병이 알려 주는 "마지막으로 마신 뒤 경과(초)" (목말람 확장 특성). 시계 동기화 없이 정확한 값을 얻는다. */
  onSinceLast?(cb: (sec: number) => void): () => void;
  /** 앱에서 정한 하루 목표(mL)를 물병에 쓴다 */
  setGoal?(ml: number): void;
  /** 스누즈(방해금지) 상태를 물병에 알림 → 물병 LED 알림을 끈다. 아직 펌웨어에 해당 특성은 없음. */
  setSnooze?(active: boolean): void;
  start(): void;
  stop(): void;
}
