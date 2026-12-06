import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFonts } from 'expo-font';
import { StatusBar } from 'expo-status-bar';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Pressable, SafeAreaView, ScrollView, StyleSheet, View } from 'react-native';
import { APP_FONTS, Text } from './src/AppText';
import { createMockBottle } from './src/mockBottle';
import { ALERT_RANGE, GOAL_RANGE, SNOOZE_MAX_LEVEL, SNOOZE_STEP_MIN, useHydration } from './src/useHydration';
import { Tutorial, TutorialResult } from './src/Tutorial';
import { BottleLink } from './src/types';
import { pickBottle, webBluetoothAvailable } from './src/webBle';
import { WaterDrop } from './src/WaterDrop';

const TUTORIAL_KEY = 'mokm.tutorialSeen.v1';

const BLUE = '#2f9be8';
const RED = '#e5484d';
const ORANGE = '#f5a524';
const PURPLE = '#6c5ce7';

function fmtSince(ms: number): string {
  const sec = Math.floor(ms / 1000);
  const m = Math.floor(sec / 60);
  if (m < 1) return `${sec}s`;
  if (m < 60) return `${m}m ${String(sec % 60).padStart(2, '0')}s`;
  return `${Math.floor(m / 60)}h ${m % 60}m`;
}

function fmtRemain(ms: number): string {
  const sec = Math.max(0, Math.ceil(ms / 1000));
  const m = Math.floor(sec / 60);
  return `${m}:${String(sec % 60).padStart(2, '0')}`;
}

function fmtTime(t: number): string {
  const d = new Date(t);
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}

function Stepper(props: { value: string; onMinus: () => void; onPlus: () => void }) {
  return (
    <View style={s.stepper}>
      <Pressable style={s.stepBtn} onPress={props.onMinus}>
        <Text style={s.stepText}>−</Text>
      </Pressable>
      <Text style={s.stepValue}>{props.value}</Text>
      <Pressable style={s.stepBtn} onPress={props.onPlus}>
        <Text style={s.stepText}>＋</Text>
      </Pressable>
    </View>
  );
}

export default function App() {
  // 지금은 시뮬레이터 물병(1분마다 한 모금). 실제 BLE 연결이 생기면 이 한 줄만 바꾸면 된다.
  const mock = useMemo(() => createMockBottle(), []);
  const [link, setLink] = useState<BottleLink>(mock);
  const isReal = link !== mock;
  const [bleError, setBleError] = useState('');
  const h = useHydration(link);

  // 실제 물병에 연결 (웹 블루투스: 사용자 터치 안에서 호출해야 함)
  const connectBottle = async () => {
    setBleError('');
    try {
      setLink(await pickBottle());
    } catch (e: any) {
      if (e?.name !== 'NotFoundError') setBleError(e?.message ?? 'Connection failed'); // NotFoundError = 사용자가 선택 창을 닫음
    }
  };
  const useSimulator = () => setLink(mock);
  const [tab, setTab] = useState<'home' | 'report'>('home');
  const [showSettings, setShowSettings] = useState(false);
  const [paused, setPaused] = useState(false);
  const [fontsLoaded] = useFonts(APP_FONTS);
  // 튜토리얼: 처음 실행하면 자동으로, "사용방법" 버튼으로 언제든 다시 본다. null = 아직 확인 중
  const [showTutorial, setShowTutorial] = useState<boolean | null>(null);
  useEffect(() => {
    AsyncStorage.getItem(TUTORIAL_KEY)
      .then((v) => setShowTutorial(v !== '1'))
      .catch(() => setShowTutorial(false));
  }, []);
  const finishTutorial = useCallback((r: TutorialResult) => {
    setShowTutorial(false);
    AsyncStorage.setItem(TUTORIAL_KEY, '1').catch(() => {});
    if (r === 'settings') setShowSettings(true);
  }, []);

  const sinceMin = h.sinceLastMs / 60000;
  const ratio = sinceMin / h.settings.alertMin;
  const sinceColor = ratio >= 1 ? RED : ratio >= 0.5 ? ORANGE : BLUE;
  const pct = Math.min(1, h.todayMl / h.settings.goalMl);
  const maxHour = Math.max(1, ...h.hourly);

  const togglePause = () => {
    mock.setPaused(!paused);
    setPaused(!paused);
  };

  if (!fontsLoaded || showTutorial === null) return null;

  // ───────── 튜토리얼 ─────────
  if (showTutorial) {
    return (
      <SafeAreaView style={{ flex: 1, backgroundColor: '#0f1d24' }}>
        <StatusBar style="light" />
        <Tutorial onDone={finishTutorial} />
      </SafeAreaView>
    );
  }

  const title = (
    <Text numberOfLines={1} style={s.title}>
      mok-m-alarm
    </Text>
  );

  // ───────── 설정 화면 ─────────
  if (showSettings) {
    return (
      <SafeAreaView style={s.root}>
        <StatusBar style="dark" />
        <View style={s.header}>
          <Pressable onPress={() => setShowSettings(false)}>
            <Text style={s.back}>‹ Home</Text>
          </Pressable>
          <Text style={s.settingsTitle}>Set Today's Goal</Text>
        </View>
        <ScrollView contentContainerStyle={s.body}>
          <View style={s.card}>
            <Text style={s.label}>Daily water goal</Text>
            <Stepper
              value={`${h.settings.goalMl} mL`}
              onMinus={() => h.setSettings({ goalMl: Math.max(GOAL_RANGE.min, h.settings.goalMl - GOAL_RANGE.step) })}
              onPlus={() => h.setSettings({ goalMl: Math.min(GOAL_RANGE.max, h.settings.goalMl + GOAL_RANGE.step) })}
            />
            <Text style={s.sub}>
              {GOAL_RANGE.min}–{GOAL_RANGE.max} mL, in steps of {GOAL_RANGE.step} mL
            </Text>
          </View>

          <View style={s.card}>
            <Text style={s.label}>Remind me if I haven't had water for</Text>
            <Stepper
              value={`${h.settings.alertMin} min`}
              onMinus={() =>
                h.setSettings({
                  alertMin: Math.max(ALERT_RANGE.min, h.settings.alertMin - (h.settings.alertMin > 10 ? 5 : 1)),
                })
              }
              onPlus={() =>
                h.setSettings({
                  alertMin: Math.min(ALERT_RANGE.max, h.settings.alertMin + (h.settings.alertMin >= 10 ? 5 : 1)),
                })
              }
            />
            <Text style={s.sub}>
              {ALERT_RANGE.min}–{ALERT_RANGE.max} min. To test, lower it to 1–2 min and tap "Pause drinking" on Home.
            </Text>
          </View>
        </ScrollView>
      </SafeAreaView>
    );
  }

  // ───────── 홈 / 레포트 ─────────
  return (
    <SafeAreaView style={s.root}>
      <StatusBar style="dark" />
      <View style={s.header}>
        <View style={s.headerRow}>
          {title}
          {tab === 'home' && (
            <Pressable onPress={() => setShowTutorial(true)} hitSlop={10} style={s.howto}>
              <Text style={s.howtoText}>How to use</Text>
            </Pressable>
          )}
        </View>
      </View>

      <ScrollView contentContainerStyle={s.body}>
        {/* 제목만 위에 고정하고, 아래 버튼·연결 상태는 스크롤하면 같이 올라간다 */}
        <View style={s.topBlock}>
        {tab === 'home' && (
          <Pressable style={s.gear} onPress={() => setShowSettings(true)}>
            <Text style={s.gearText}>Set Today's Goal</Text>
          </Pressable>
        )}
        <Text style={[s.conn, { color: h.connected ? '#2ba84a' : '#999' }]}>
          {h.connected
            ? isReal ? '● Bottle connected (Bluetooth)' : '● Connected (simulator: a sip every minute)'
            : isReal ? '○ Bottle connecting or disconnected' : '○ Not connected'}
        </Text>
        {tab === 'home' && (
          <View style={s.connRow}>
            {isReal ? (
              <Pressable onPress={useSimulator} hitSlop={8}>
                <Text style={s.connLink}>Back to simulator</Text>
              </Pressable>
            ) : webBluetoothAvailable() ? (
              <Pressable onPress={connectBottle} hitSlop={8}>
                <Text style={s.connLink}>Connect bottle (Bluetooth)</Text>
              </Pressable>
            ) : (
              <Text style={s.connHint}>This browser doesn't support Bluetooth (on iPhone, open this page in the Bluefy app)</Text>
            )}
            {!!bleError && <Text style={s.connErr}>{bleError}</Text>}
          </View>
        )}
        </View>

        {tab === 'home' && (
          <>
            <View style={[s.card, s.hero]}>
              <Text style={s.label}>Last drink</Text>
              <Text style={[s.huge, { color: h.snoozeActive ? '#8a94a6' : sinceColor }]}>{fmtSince(h.sinceLastMs)}</Text>
              <Text style={s.sub}>
                {h.hasEvents ? 'Since your last drink' : 'No drinks recorded yet (since the app opened)'} ·{' '}
                {h.snoozeActive ? 'Snoozed' : `Reminder after ${h.settings.alertMin} min`}
              </Text>
              <WaterDrop
                pct={pct}
                label={`${h.todayMl} mL`}
                sub={`Goal ${h.settings.goalMl} mL · ${Math.round(pct * 100)}%`}
              />
            </View>

            <Pressable style={[s.card, s.snooze, h.snoozeActive && s.snoozeOn]} onPress={h.pressSnooze}>
              <Text style={[s.label, h.snoozeActive && { color: '#fff' }]}>Snooze (Do not disturb)</Text>
              {h.snoozeActive ? (
                <>
                  <Text style={s.snoozeBig}>
                    {fmtRemain(h.snoozeUntil! - h.now)} <Text style={s.snoozeUnit}>left</Text>
                  </Text>
                  <Text style={s.snoozeSub}>
                    Step {h.snoozeLevel}/{SNOOZE_MAX_LEVEL} · ends at {fmtTime(h.snoozeUntil!)}
                    {h.snoozeLevel < SNOOZE_MAX_LEVEL
                      ? ` · tap for +${SNOOZE_STEP_MIN} min`
                      : ' · maximum'}
                  </Text>
                </>
              ) : (
                <Text style={s.snoozeOff}>Tap to silence alerts for {SNOOZE_STEP_MIN} min</Text>
              )}
            </Pressable>

            {!isReal && (
              <Pressable style={[s.card, s.simCard]} onPress={togglePause}>
                <Text style={s.label}>Simulator</Text>
                <Text style={s.simText}>{paused ? '▶ Resume drinking' : '⏸ Pause drinking (test alert)'}</Text>
                <Text style={s.sub}>{paused ? 'Not drinking right now' : 'Sipping once a minute'}</Text>
              </Pressable>
            )}
            {h.snoozeActive && (
              <Pressable onPress={h.resetSnooze} style={s.clear}>
                <Text style={s.clearText}>Cancel snooze (for testing)</Text>
              </Pressable>
            )}
          </>
        )}

        {tab === 'report' && (
          <View style={s.card}>
            <Text style={s.label}>Today's drinking report</Text>
            <View style={s.chart}>
              {h.hourly.map((ml, hr) => (
                <View key={hr} style={s.col}>
                  <View style={[s.bar, { height: 4 + (ml / maxHour) * 96 }]} />
                  <Text style={s.tick}>{hr % 6 === 0 ? hr : ''}</Text>
                </View>
              ))}
            </View>
            <Text style={s.sub}>Water by hour (0–23)</Text>

            <Text style={[s.label, { marginTop: 20 }]}>Drinks today: {h.todayEvents.length}</Text>
            {h.todayEvents.length === 0 && <Text style={s.sub}>None yet</Text>}
            {[...h.todayEvents].reverse().map((e, i) => (
              <View key={i} style={s.row}>
                <Text style={s.rowTime}>{fmtTime(e.t)}</Text>
                <Text style={s.rowMl}>{e.ml} mL</Text>
              </View>
            ))}
            <Pressable onPress={h.clear} style={s.clear}>
              <Text style={s.clearText}>Clear records</Text>
            </Pressable>
          </View>
        )}
      </ScrollView>

      <View style={s.tabs}>
        {(['home', 'report'] as const).map((t) => (
          <Pressable key={t} style={s.tab} onPress={() => setTab(t)}>
            <Text style={[s.tabText, tab === t && { color: BLUE, fontWeight: '700' }]}>
              {t === 'home' ? 'Home' : 'Report'}
            </Text>
          </Pressable>
        ))}
      </View>

      {h.alerting && (
        <View style={s.alertWrap}>
          <Text style={s.alertEmoji}>💧</Text>
          <Text style={s.alertTitle}>Time to drink water!</Text>
          <Text style={s.alertSub}>
            You haven't had water for {fmtSince(h.sinceLastMs)}{'\n'}(setting: {h.settings.alertMin} min)
          </Text>
          <Pressable style={s.alertBtn} onPress={h.dismissAlert}>
            <Text style={s.alertBtnText}>Got it</Text>
          </Pressable>
        </View>
      )}
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  root: { flex: 1, backgroundColor: '#f4f8fb' },
  header: { paddingHorizontal: 20, paddingTop: 40, paddingBottom: 8 },
  headerRow: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  howto: { marginTop: 6 },
  howtoText: { fontSize: 12, color: '#9aa5b1', fontWeight: '500' },
  title: { fontSize: 26, fontWeight: '800', color: BLUE, flexShrink: 1 },
  gear: { backgroundColor: '#e4f1fc', paddingVertical: 16, borderRadius: 14, alignItems: 'center', marginTop: 12 },
  gearText: { color: BLUE, fontWeight: '800', fontSize: 18 },
  back: { color: BLUE, fontSize: 16, fontWeight: '600' },
  settingsTitle: { fontSize: 28, fontWeight: '800', color: '#16324a', marginTop: 10 },
  topBlock: { paddingHorizontal: 4 },
  conn: { marginTop: 4, fontSize: 13 },
  connRow: { marginTop: 6, gap: 4 },
  connLink: { fontSize: 14, color: BLUE, fontWeight: '600' },
  connHint: { fontSize: 12, color: '#9aa5b1' },
  connErr: { fontSize: 12, color: RED },
  body: { padding: 16, gap: 14 },
  card: { backgroundColor: '#fff', borderRadius: 18, padding: 20 },
  hero: { alignItems: 'center', paddingVertical: 24 },
  huge: { fontSize: 64, fontWeight: '800', color: '#16324a', marginTop: 4 },
  snooze: { backgroundColor: '#f0edff' },
  snoozeOn: { backgroundColor: PURPLE },
  snoozeOff: { fontSize: 17, fontWeight: '700', color: PURPLE, marginTop: 6 },
  snoozeBig: { fontSize: 36, fontWeight: '800', color: '#fff', marginTop: 6 },
  snoozeUnit: { fontSize: 16, fontWeight: '500', color: '#e3deff' },
  snoozeSub: { fontSize: 13, color: '#e3deff', marginTop: 4 },
  simCard: { backgroundColor: '#eef6fd' },
  simText: { fontSize: 18, fontWeight: '700', color: BLUE, marginTop: 6 },
  label: { fontSize: 14, color: '#5b7388', fontWeight: '600' },
  sub: { marginTop: 6, fontSize: 13, color: '#7a8d9e' },
  chart: { flexDirection: 'row', alignItems: 'flex-end', height: 120, marginTop: 14 },
  col: { flex: 1, alignItems: 'center', justifyContent: 'flex-end' },
  bar: { width: '70%', backgroundColor: BLUE, borderRadius: 3 },
  tick: { fontSize: 10, color: '#7a8d9e', height: 14, marginTop: 2 },
  row: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 8, borderBottomWidth: StyleSheet.hairlineWidth, borderColor: '#dfe7ee' },
  rowTime: { fontSize: 15, color: '#16324a' },
  rowMl: { fontSize: 15, fontWeight: '600', color: BLUE },
  clear: { marginTop: 8, alignSelf: 'flex-end' },
  clearText: { color: RED, fontSize: 13 },
  stepper: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 12 },
  stepBtn: { width: 52, height: 52, borderRadius: 26, backgroundColor: '#e4f1fc', alignItems: 'center', justifyContent: 'center' },
  stepText: { fontSize: 26, color: BLUE, fontWeight: '700' },
  stepValue: { fontSize: 32, fontWeight: '800', color: '#16324a' },
  tabs: { flexDirection: 'row', backgroundColor: '#fff', borderTopWidth: StyleSheet.hairlineWidth, borderColor: '#dfe7ee' },
  tab: { flex: 1, alignItems: 'center', paddingVertical: 16 },
  tabText: { fontSize: 15, color: '#7a8d9e' },
  alertWrap: {
    position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
    backgroundColor: '#1f7fd0', alignItems: 'center', justifyContent: 'center', padding: 32,
  },
  alertEmoji: { fontSize: 88 },
  alertTitle: { fontSize: 32, fontWeight: '800', color: '#fff', marginTop: 12 },
  alertSub: { fontSize: 16, color: '#dcefff', textAlign: 'center', marginTop: 12, lineHeight: 24 },
  alertBtn: { marginTop: 32, backgroundColor: '#fff', paddingVertical: 14, paddingHorizontal: 40, borderRadius: 28 },
  alertBtnText: { fontSize: 18, fontWeight: '700', color: '#1f7fd0' },
});
