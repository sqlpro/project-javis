#!/usr/bin/env python3
import sounddevice as sd

def list_input_devices():
    devices = sd.query_devices()
    default_input_index = sd.default.device[0]
    input_devices = [d for d in devices if d['max_input_channels'] > 0]

    print("✅ [MIC] 입력에 사용할 소스를 선택하세요:")
    for idx, d in enumerate(input_devices):
        device_index = devices.index(d)
        is_default = device_index == default_input_index
        label = f"[{idx}] {d['name']}"
        if is_default:
            label += " (기본 입력소스)"
        print(label)
    return input_devices

def main():
    print(">> 테스트 시작")
    input_devices = list_input_devices()
    
    try:
        selected = int(input(">> "))
        device_name = input_devices[selected]['name']
        print(f">> '{device_name}' 선택됨")
        print(">> 테스트 완료!")
    except Exception as e:
        print(f">> 오류: {e}")

if __name__ == "__main__":
    main()
