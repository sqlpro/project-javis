import pexpect

p = pexpect.spawn("/Users/hijaeeun/.local/bin/q", ["chat"], encoding="utf-8", timeout=None)

with open("q_debug.log", "w") as f:
    p.logfile = f

p.sendline("오늘 날씨 어때?")
p.expect("\n", timeout=5)  # 한 줄 나오면 됨
print("✅ 응답 수신 완료:", p.before.strip())

p.sendline("exit")
p.close()