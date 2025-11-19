import subprocess
import re
import sys
from datetime import datetime
from pathlib import Path
import yaml
from pathlib import Path
from typing import Dict, Set

# 실행할 tmux 세션 이름
tmux_session = "q"
is_q_active = False  # 자비스 호출 상태 여부
is_muted = False     # 음성 전달 여부 (뮤트 상태)

# 커맨드 디렉토리에서 모든 명령어 세트 불러오기
def load_command_sets_from_yaml(filepath: str = "commands.yaml") -> Dict[str, Set[str]]:
    # 현재 파일의 디렉토리를 기준으로 경로 설정
    current_dir = Path(__file__).parent
    path = current_dir / filepath
    if not path.exists():
        print(f"⚠️ 명령어 YAML 파일 '{filepath}'가 존재하지 않습니다.")
        return {}

    with open(path, "r", encoding="utf-8") as f:
        raw_data = yaml.safe_load(f) or {}

    # 각 커맨드 타입별로 set으로 변환
    return {key: set(value) for key, value in raw_data.items()}

# 텍스트가 해당 명령어 세트에 포함된 키워드를 포함하는지 확인
def is_command(text: str, keywords: Set[str]) -> bool:
    return any(keyword in text for keyword in keywords)


# --- 커맨드 핸들링 ---
def handle_command(text):
    global is_q_active, is_muted

    clean_text = text.strip()

    # 음성 전달만 멈추는 뮤트
    if "얼음" in clean_text or "뮤트" in clean_text or "너한테 한 이야기 아니야" in clean_text:
        if is_q_active:
            is_muted = True
            print(">> 자비스는 계속 활성화 상태입니다. (뮤트됨: Q에게 명령 전달 안 됨)")
        else:
            print(">> 자비스 모드가 비활성화되어 있습니다. 뮤트는 무시됩니다.")
        return

    # 자비스 종료
    if "이제 그만" in clean_text or "수고했어" in clean_text or "아디오스" in clean_text:
        if is_q_active:
            is_q_active = False
            is_muted = False
            send_to_q("/quit")
            print(">> 자비스 모드가 완전히 종료되었습니다.")
        else:
            print(">> 자비스 모드는 이미 비활성화 상태입니다.")
        return

    # y/n 입력
    if "예스" in clean_text:
        send_to_q("y")
        return
    elif "노" in clean_text:
        send_to_q("n")

    # 개발자 호출 (재활성화 및 뮤트 해제)
    if "자비스" in clean_text or "큐야" in clean_text:
        is_q_active = True
        is_muted = False
        print(">> 비서 모드 시작. 이후 음성은 Q Developer CLI로 전달됩니다.")
        send_to_q("q")
        send_to_q("""
        기본룰: 
        1. 뭔가 실행을 지시하기 전에는 임의로 코드를 생성하거나 파일을 생성하는 등을 하지 말 것. 
        2. 최대한 질문 범위에 집중해서 답을 하고, 질문에 벗어나는 범위에 대해서는 확장하지 말 것. 
        3. 굳이 설명할 필요 없는 내용에 대해서는 간단히 '네'라고만 하고 끝낼 것
        """)

        # "" 뒤에 추가 명령이 있다면 바로 처리
        extra_command = clean_text.replace("자비스", "", 1).strip()
        extra_command = extra_command.replace("큐야", "", 1).strip()

        if extra_command:
            return send_to_q(extra_command)
        return

    # 하이재은 모드 + 뮤트 해제 상태일 때만 Q에 전달
    if is_q_active and not is_muted:
        return send_to_q(text)

    # 일반 시스템 명령 처리
    if "시스템 정보" in text:
        print(">> 시스템 정보 출력")
        subprocess.run(["uname", "-a"])

    elif "디렉토리 목록" in text:
        print(">> 디렉토리 목록 출력")
        subprocess.run(["ls", "-al"])

    elif "시스템 종료해" in text or "프로그램 종료" in text:
        print(">> 시스템 종료 요청됨. 애플리케이션 종료 중...")
        sys.exit(0)

    elif (match := re.match(r"(명령어|command)[:：]\s*(.+)", text, re.IGNORECASE)):
        command = match.group(2)
        print(f">> 명령어 실행: {command}")
        try:
            subprocess.run(command, shell=True)
        except Exception as e:
            print(f">> 명령어 실행 오류: {e}")
    else:
        print(f">> (명령어 아님) {text}")


# Q에게 명령 전달
def send_to_q(text):
    try:
        print(f">> Q Developer CLI에게 전달 중: '{text}'")
        subprocess.run(["tmux", "send-keys", "-t", tmux_session, text, "C-m"])

        # 로그 파일에 기록
        log_command_to_file(text)

        return "q"
    except FileNotFoundError:
        print(">> Q CLI가 설치되어 있지 않거나, PATH 상에 없습니다.")
    except Exception as e:
        print(f">> Q 실행 중 오류 발생: {e}")


# Q에제 전달된 커맨드를 로그로 저장
def log_command_to_file(command: str):
    now = datetime.now()
    log_filename = f"q_commands_{now.strftime('%Y%m%d')}.log"  # 예: q_commands_20250418.log
    log_line = f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] {command}\n"

    try:
        with open(log_filename, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"⚠️ 로그 기록 실패: {e}")

# 최초 로딩
command_sets = load_command_sets_from_yaml()