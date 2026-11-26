#!/usr/bin/env python3
"""
serial_io.py — 보드에 명령을 보내고 일정 시간 동안 출력을 받아 오는 비대화형 시리얼 도구.
Claude Code 가 `arduino-cli monitor`(대화형) 대신 쓰기 위한 것.

설치:  pip3 install pyserial
예:
  python3 tools/serial_io.py --list                       # 포트 목록
  python3 tools/serial_io.py -p /dev/cu.usbmodem1101 -t 8 # 8초 동안 출력만 받기
  python3 tools/serial_io.py -p /dev/cu.usbmodem1101 -t 6 -c r -c m   # 'r', 'm' 보내고 6초 수집
  python3 tools/serial_io.py -p PORT -t 15 -c t --wait 3 -c "c 360" -c s  # 명령 사이 3초 대기
  python3 tools/serial_io.py -p PORT -t 30 --grep EVT     # EVT 로 시작하는 줄만

주의
- 포트는 한 프로그램만 열 수 있음. Arduino IDE 시리얼 모니터/플로터, loadcell_viewer.html 을 닫을 것.
- ESP32-C3 내장 USB 는 포트를 열 때 DTR/RTS 변화로 리셋될 수 있음. 그래서 DTR/RTS 를 내린 채 열고,
  --boot-wait 초(기본 2초) 기다린 뒤 명령을 보냄. 리셋돼도 setup() 출력이 같이 잡히므로 문제 없음.
- 같은 줄이 반복되면(예: raw:0 수천 줄) --max-lines 로 잘라서 보여 줌.
"""
import argparse
import sys
import time

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    sys.exit("pyserial 이 없습니다: pip3 install pyserial")


def main():
    ap = argparse.ArgumentParser(description="ESP32 시리얼 명령 전송 + 출력 수집")
    ap.add_argument("-p", "--port", help="예: /dev/cu.usbmodem1101 (생략하면 usbmodem 자동 선택)")
    ap.add_argument("-b", "--baud", type=int, default=115200)
    ap.add_argument("-t", "--time", type=float, default=5.0, help="마지막 명령 후 수집 시간(초)")
    ap.add_argument("-c", "--cmd", action="append", default=[], help="보낼 명령(여러 번 가능). 줄바꿈 자동 추가")
    ap.add_argument("--wait", type=float, default=1.0, help="명령 사이 대기(초)")
    ap.add_argument("--boot-wait", type=float, default=2.0, help="포트 연 뒤 첫 명령까지 대기(초)")
    ap.add_argument("--grep", help="이 문자열이 들어간 줄만 출력")
    ap.add_argument("--max-lines", type=int, default=400, help="출력 줄 수 상한 (앞 200 + 뒤 200)")
    ap.add_argument("--list", action="store_true", help="포트 목록만 출력")
    a = ap.parse_args()

    ports = list(list_ports.comports())
    if a.list:
        for p in ports:
            print(f"{p.device}\t{p.description}")
        return
    port = a.port
    if not port:
        cand = [p.device for p in ports if "usbmodem" in p.device or "ttyACM" in p.device]
        if not cand:
            sys.exit("ESP32 포트를 찾지 못했습니다. --list 로 확인하세요.")
        port = cand[0]
        print(f"# 포트 자동 선택: {port}", file=sys.stderr)

    ser = serial.Serial()
    ser.port, ser.baudrate, ser.timeout = port, a.baud, 0.05
    ser.dtr = False
    ser.rts = False
    try:
        ser.open()
    except serial.SerialException as e:
        sys.exit(f"포트 열기 실패 ({e}). 다른 프로그램이 포트를 쓰고 있는지 확인: lsof {port}")

    lines, buf = [], b""

    def pump(seconds):
        nonlocal buf
        end = time.time() + seconds
        while time.time() < end:
            chunk = ser.read(4096)
            if chunk:
                buf += chunk
                while b"\n" in buf:
                    ln, buf = buf.split(b"\n", 1)
                    lines.append(ln.decode("utf-8", "replace").rstrip("\r"))

    pump(a.boot_wait)
    for i, c in enumerate(a.cmd):
        lines.append(f">>> {c}")
        ser.write((c + "\n").encode())
        ser.flush()
        pump(a.wait if i < len(a.cmd) - 1 else 0)
    pump(a.time)
    if buf:
        lines.append(buf.decode("utf-8", "replace"))
    ser.close()

    if a.grep:
        lines = [l for l in lines if a.grep in l or l.startswith(">>>")]
    n = len(lines)
    if n > a.max_lines:
        half = a.max_lines // 2
        lines = lines[:half] + [f"... ({n - 2 * half}줄 생략) ..."] + lines[-half:]
    print("\n".join(lines))
    print(f"# 총 {n}줄 수신", file=sys.stderr)


if __name__ == "__main__":
    main()
