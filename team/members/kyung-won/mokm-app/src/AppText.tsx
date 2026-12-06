// 앱 전체 글꼴: IBM Plex Sans KR (한글 글리프가 있는 IBM Plex Sans). fontWeight 에 맞는 굵기 파일을 고른다.
import {
  IBMPlexSansKR_400Regular,
  IBMPlexSansKR_500Medium,
  IBMPlexSansKR_600SemiBold,
  IBMPlexSansKR_700Bold,
} from '@expo-google-fonts/ibm-plex-sans-kr';
import { StyleSheet, Text as RNText, TextProps } from 'react-native';

export const APP_FONTS = {
  IBMPlexSansKR_400Regular,
  IBMPlexSansKR_500Medium,
  IBMPlexSansKR_600SemiBold,
  IBMPlexSansKR_700Bold,
};

function family(weight: unknown): string {
  const w = Number(weight ?? 400) || (weight === 'bold' ? 700 : 400);
  if (w >= 700) return 'IBMPlexSansKR_700Bold';
  if (w >= 600) return 'IBMPlexSansKR_600SemiBold';
  if (w >= 500) return 'IBMPlexSansKR_500Medium';
  return 'IBMPlexSansKR_400Regular';
}

export function Text({ style, ...rest }: TextProps) {
  const flat = StyleSheet.flatten(style) ?? {};
  // 굵기는 글꼴 파일로 정하므로 fontWeight 는 빼서 가짜 굵게 처리가 겹치지 않게 한다
  const { fontWeight, ...others } = flat as Record<string, unknown>;
  return <RNText {...rest} style={[others as object, { fontFamily: family(fontWeight) }]} />;
}
