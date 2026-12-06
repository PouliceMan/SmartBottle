// 사용 안내 튜토리얼(12장). 앱 처음 실행 때와 "사용방법" 버튼을 눌렀을 때 전체 화면으로 보인다.
// 내용은 tutorialHtml.ts 의 HTML 이고, 웹 미리보기는 iframe, 폰은 WebView 로 띄운다.
import React, { useEffect } from 'react';
import { Platform, StyleSheet, View } from 'react-native';
import { WebView } from 'react-native-webview';
import html from './tutorialHtml';

export type TutorialResult = 'close' | 'settings';

export function Tutorial(props: { onDone: (r: TutorialResult) => void }) {
  const { onDone } = props;

  // 웹 미리보기: iframe 이 보내는 메시지 받기
  useEffect(() => {
    if (Platform.OS !== 'web') return;
    const h = (e: MessageEvent) => {
      if (e.data === 'mokm:close') onDone('close');
      if (e.data === 'mokm:settings') onDone('settings');
    };
    window.addEventListener('message', h);
    return () => window.removeEventListener('message', h);
  }, [onDone]);

  return (
    <View style={s.root}>
      {Platform.OS === 'web' ? (
        React.createElement('iframe', { srcDoc: html, style: { border: 0, width: '100%', height: '100%' } })
      ) : (
        <WebView
          originWhitelist={['*']}
          source={{ html }}
          style={s.web}
          onMessage={(e) => {
            const m = e.nativeEvent.data;
            if (m === 'close' || m === 'settings') onDone(m);
          }}
          bounces={false}
          overScrollMode="never"
        />
      )}
    </View>
  );
}

const s = StyleSheet.create({
  root: { flex: 1, backgroundColor: '#0f1d24' },
  web: { flex: 1, backgroundColor: '#0f1d24' },
});
