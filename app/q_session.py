import pty
import subprocess
import threading
import os
import time

class QSession:
    def __init__(self):
        self.log_path = "q_output.log"
        self.master_fd, self.slave_fd = pty.openpty()

        self.process = subprocess.Popen(
            ["q", "chat"],
            stdin=self.slave_fd,
            stdout=self.slave_fd,
            stderr=self.slave_fd,
            text=True,
            bufsize=0,
        )

        self._running = True
        self.output_thread = threading.Thread(target=self._read_output, daemon=True)
        self.output_thread.start()

        print("✅ Q 대화형 세션 시작됨 (PTY 모드)")

    def _read_output(self):
        buffer = ""
        while self._running:
            try:
                data = os.read(self.master_fd, 1024).decode("utf-8", errors="ignore")

                if data:
                    buffer += data
                    lines = buffer.splitlines()

                    for line in lines:
                        clean = line.strip()
                        if clean:
                            print("Q >", clean)

                    buffer = ""  # flush after each batch
                    time.sleep(0.1)  # 🔹 CPU 안정화를 위한 타이밍 조절
            except OSError:
                break


    def _poll_response_loop(self):
        last_size = 0
        print("📡 Q 응답을 폴링 중... (log 기반)")

        while self._running:
            try:
                if os.path.exists(self.log_path):
                    with open(self.log_path, "r") as f:
                        f.seek(last_size)
                        new_data = f.read()
                        if new_data.strip():
                            print("📥 Q 응답 도착:")
                            print(new_data.strip())
                        last_size = f.tell()
                time.sleep(1.0)
            except Exception as e:
                print("폴링 에러:", e)


    def send(self, text: str):
        os.write(self.master_fd, (text + "\n").encode("utf-8"))

    def close(self):
        self._running = False
        try:
            self.send("exit")
        except Exception:
            pass
        self.process.terminate()
        os.close(self.master_fd)
        os.close(self.slave_fd)
        print(">> Q 세션 종료됨")

q_session = QSession()
# q_session.send("오늘 점심 뭐 먹지?")

