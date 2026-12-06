// 물방울 모양 안에서 물이 출렁이는 모션. pct(0~1) 만큼 물이 차 있다.
import { useEffect, useState } from 'react';
import { StyleSheet, View } from 'react-native';
import Svg, { ClipPath, Defs, Ellipse, LinearGradient, Path, Stop } from 'react-native-svg';
import { Text } from './AppText';

const W = 200;
const TOP = 10;
const BOTTOM = 240;
// 유리 물방울: 뾰족한 위쪽 끝, 아래로 갈수록 둥글게 퍼지는 모양
const DROP =
  'M100 8 C106 36 172 118 172 168 C172 214 140 240 100 240 C60 240 28 214 28 168 C28 118 94 36 100 8 Z';

function wavePath(level: number, phase: number, amp: number, k: number): string {
  let d = `M0 ${BOTTOM + 20} L0 ${level}`;
  for (let x = 0; x <= W; x += 4) {
    d += ` L${x} ${(level + amp * Math.sin((x / W) * Math.PI * 2 * k + phase)).toFixed(1)}`;
  }
  return d + ` L${W} ${BOTTOM + 20} Z`;
}

export function WaterDrop(props: { pct: number; label: string; sub: string; size?: number }) {
  const size = props.size ?? 220;
  const [phase, setPhase] = useState(0);
  const [level, setLevel] = useState(BOTTOM);

  // 물결 움직임
  useEffect(() => {
    let raf: number;
    const loop = (t: number) => {
      setPhase(t / 450);
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, []);

  // 물 높이는 부드럽게 따라간다
  const target = BOTTOM - Math.min(1, Math.max(0, props.pct)) * (BOTTOM - TOP - 6);
  useEffect(() => {
    const id = setInterval(() => setLevel((l) => (Math.abs(l - target) < 0.5 ? target : l + (target - l) * 0.12)), 30);
    return () => clearInterval(id);
  }, [target]);

  const amp = props.pct <= 0 ? 0 : 5;
  return (
    <View style={{ width: size, height: size * 1.3, alignItems: 'center', justifyContent: 'center', marginTop: 20 }}>
      <Svg width={size} height={size * 1.3} viewBox="0 0 200 260">
        <Defs>
          <ClipPath id="drop">
            <Path d={DROP} />
          </ClipPath>
          {/* 유리: 가운데는 밝고 양 옆은 푸르스름한 회색 */}
          <LinearGradient id="glass" x1="0" y1="0" x2="1" y2="0">
            <Stop offset="0" stopColor="#6f8fb0" stopOpacity={0.55} />
            <Stop offset="0.35" stopColor="#dbe8f4" stopOpacity={0.5} />
            <Stop offset="0.7" stopColor="#c4d7ea" stopOpacity={0.4} />
            <Stop offset="1" stopColor="#7d9bbc" stopOpacity={0.6} />
          </LinearGradient>
          <LinearGradient id="water" x1="0" y1="0" x2="0" y2="1">
            <Stop offset="0" stopColor="#dcecfa" stopOpacity={0.95} />
            <Stop offset="1" stopColor="#5c9ed6" stopOpacity={0.95} />
          </LinearGradient>
          <LinearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor="#4d6f93" />
            <Stop offset="1" stopColor="#9db8d4" />
          </LinearGradient>
        </Defs>

        {/* 배경은 투명(유리 몸통 색 없음), 그림자 없음 — 물과 하이라이트, 테두리만 그린다 */}
        <Path d={wavePath(level + 4, -phase * 0.8, amp, 1.6)} fill="#bcdcf5" fillOpacity={0.7} clipPath="url(#drop)" />
        <Path d={wavePath(level, phase, amp, 1.2)} fill="url(#water)" clipPath="url(#drop)" />

        {/* 유리 하이라이트: 왼쪽 가장자리 빛, 작은 반짝임, 오른쪽 테두리 빛 */}
        <Path d="M48 168 C48 130 78 70 98 28" stroke="#ffffff" strokeWidth={4} strokeLinecap="round" fill="none" strokeOpacity={0.55} clipPath="url(#drop)" />
        <Path d="M50 186 C52 202 60 214 74 222" stroke="#ffffff" strokeWidth={3} strokeLinecap="round" fill="none" strokeOpacity={0.75} clipPath="url(#drop)" />
        <Path d="M156 150 C156 138 150 124 142 112" stroke="#d8ecff" strokeWidth={3} strokeLinecap="round" fill="none" strokeOpacity={0.7} clipPath="url(#drop)" />
        <Ellipse cx="82" cy="150" rx="3" ry="9" fill="#ffffff" fillOpacity={0.7} transform="rotate(12 82 150)" />

        {/* 얇은 테두리 */}
        <Path d={DROP} fill="none" stroke="url(#rim)" strokeWidth={2} />
      </Svg>
      <View style={s.center} pointerEvents="none">
        <Text style={s.label}>{props.label}</Text>
        <Text style={s.sub}>{props.sub}</Text>
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  // 물방울 몸통 한가운데(세로 약 50%)에 글자 덩어리의 가운데가 오도록 맞춘다
  center: { position: 'absolute', top: '50%', alignItems: 'center' },
  label: { fontSize: 26, fontWeight: '800', color: '#0f2a40' },
  sub: { fontSize: 13, color: '#0f2a40', marginTop: 2 },
});
