# Voice To Amazon Q Developer CLI 

## Module Structure
```
project-q-v2c/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Entry point
│   ├── audio.py                 # 마이크 입력 관련 (mic_stream_generator)
│   ├── aws.py                   # AWS 관련 (자격증명, client 생성)
│   ├── handler.py               # Transcript 핸들러
│   ├── command.py               # 명령어 해석 및 실행
```

## Q Developer CLI와 연동하기
음성 명령어를 받아 Q Developer CLI로 전달하여 실행하는 통합 단계이다. 이번 단계의 목표는 아래와 같다. 
- 음성 입력 -> 자연어 명령 추출 
- 추출된 명령 -> Q Developer CLI에 전달 
- 결과 출력 또는 처리 

### Q Developer CLI와 연동 구조 
Q Developer CLI는 로컬에서 다음처럼 명령을 실행할 수 있다. 

```
$ q chat "시스템 정보를 보여줘"

시스템 정보를 출력해드리겠습니다. 다음 명령어를 실행하여 시스템 정보를 확인하겠습니다.

Execute shell command
▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔
I will run the following shell command:
system_profiler SPHardwareDataType

Enter y to run this tool, otherwise continue chatting.
> y

Executing `system_profiler SPHardwareDataType`...
▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔
Hardware:

    Hardware Overview:

      Model Name: MacBook Pro
      Model Identifier: MacBookPro17,1
      Model Number: Z11B000B4KH/A
      Chip: Apple M1
      Total Number of Cores: 8 (4 performance and 4 efficiency)
      Memory: 16 GB
      System Firmware Version: 11881.81.4
      OS Loader Version: 11881.81.4
      Serial Number (system): C02HC3C6Q05N
      Hardware UUID: D31FBF63-7204-5E45-9BDD-E05653295617
      Provisioning UDID: 00008103-001179583488801E
      Activation Lock Status: Disabled

...

```
파이썬 코드를 통해 Q와 연동하는 코드는 다음과 같다. 
```python 
def q_command(text: str) -> bool:
    try:
        print(f">> Q Developer에게 전달 중: {text}")
        result = subprocess.run(["q chat", text], capture_output=True, text=True)
        if result.returncode == 0:
            print(">> Q 결과:\n", result.stdout)
        else:
            print("❌ Q 에러:\n", result.stderr)
        return True
    except FileNotFoundError:
        print("❌ Q Developer CLI가 설치되어 있지 않거나, PATH에 없습니다.")
        return False
```

## Q Developer CLI에게 말 걸기: 대화형 모드 연동하기 
Q Developer CLI의 대화형 모드는 터미널에서 `q chat` 명령어를 입력 시 시작되며, 
이후 `입력 → 응답 → 입력 → 응답...` 으로 이어지는 대화형 세션이 유지된다. 

Python 애플리케이션에서 대화형 세션의 연동을 위해서는 `subprocess.Popen`을 통해 
Q와 `stdin/stdout`을 지속적으로 주고받는 구조를 만들어야 한다. 

### 구현 시 참고 사항 
1. `subprocess.Popen`은 입력을 지속적으로 유지해야 하므로, `stdin`을 열고 `flush()`를 반드시 해야 한다. 
2. `threading.Thread`로 `stdout`을 읽는 이유는 `asyncio`에서 blocking read를 피하기 위함
3. `asyncio` 기반으로도 구성 가능하지만, CLI 성능을 고려했을 때 thread + Popen이 현재로선 더 안정적일 것으로 판단
