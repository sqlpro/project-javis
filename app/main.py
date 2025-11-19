import asyncio
import sounddevice as sd
import uuid
import os
import sys

from app.mic import MicStreamManager, SAMPLE_RATE
from app.aws import TranscribeSession

LANGUAGE_CODE = "ko-KR"
DEFAULT_DEVICE_INDEX = 1

# 세션 ID 생성 (프로그램 실행 시 한 번)
SESSION_ID = uuid.uuid4().hex[:8]  # 예: a1b2c3d4

# 로그 디렉토리 지정
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)  # 디렉토리 없으면 생성

def list_input_devices():
    devices = sd.query_devices()
    default_input_index = sd.default.device[0]  # (입력, 출력) 튜플에서 입력 인덱스 추출

    input_devices = [d for d in devices if d['max_input_channels'] > 0]

    print("✅ [MIC] 입력에 사용할 소스를 선택하세요. 선택하지 않으시면 기본 마이크가 선택됩니다.\n")
    for idx, d in enumerate(input_devices):
        device_index = devices.index(d)
        is_default = device_index == default_input_index
        label = f"[{idx}] {d['name']}"
        if is_default:
            label += " (기본 입력소스)"
        print(label)

    return input_devices


def prompt_device_index():
    input_devices = list_input_devices()
    
    while True:
        try:
            sys.stdout.flush()
            user_input = sys.stdin.readline().strip()
            
            if not user_input:
                continue
                
            selected = int(user_input)
            
            if 0 <= selected < len(input_devices):
                device_name = input_devices[selected]['name']
                
                # 전체 디바이스 목록에서 해당 디바이스의 실제 인덱스 찾기
                all_devices = sd.query_devices()
                device_index = None
                for i, device in enumerate(all_devices):
                    if device['name'] == device_name:
                        device_index = i
                        break
                
                if device_index is not None:
                    print(f">> '{device_name}' 선택됨")
                    return device_index
                else:
                    print("⚠️ 디바이스를 찾을 수 없습니다.")
            else:
                print("⚠️ 유효한 번호를 입력하세요.")
        except ValueError:
            print("⚠️ 숫자를 입력하세요.")
        except KeyboardInterrupt:
            print("\n>> 프로그램을 종료합니다.")
            exit(0)
        except Exception as e:
            print(f"⚠️ 오류: {e}")


def prompt_tmux_session():
    print("\n✅ [TMUX] Q Developer CLI가 실행 중인 tmux 세션명을 입력하세요 (기본값: q):")
    sys.stdout.flush()
    
    while True:
        try:
            user_input = sys.stdin.readline().strip()
            
            if not user_input:
                session_name = "q"
                print(f">> 기본 세션명 '{session_name}' 사용")
                return session_name
            
            session_name = user_input
            print(f">> tmux 세션 '{session_name}' 선택됨")
            return session_name
            
        except KeyboardInterrupt:
            print("\n>> 프로그램을 종료합니다.")
            exit(0)
        except Exception as e:
            print(f"⚠️ 오류: {e}")


# --- 메인 프로세스 ---
async def main():
    loop = asyncio.get_running_loop()
    device_index = prompt_device_index()
    tmux_session = prompt_tmux_session()
    
    # command 모듈에 tmux 세션명 설정
    from app import command
    command.tmux_session = tmux_session
    
    mic = MicStreamManager(loop, device_index=device_index)
    session = TranscribeSession(LANGUAGE_CODE, SAMPLE_RATE, mic)
    
    await session.run()



# --- Entry Point ---
if __name__ == "__main__":
    asyncio.run(main())

