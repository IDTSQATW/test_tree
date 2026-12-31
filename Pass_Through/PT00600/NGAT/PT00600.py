# PT00600: converted from PT00600.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Pass-Through - START and STOP (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "Antenna Disabled (OK)": "56 69 56 4F 74 65 63 68 32 00 28 00 00 00 D6 6A",
    "LED command status (OK)": "56 69 56 4F 74 65 63 68 32 00 0A 00 00 00 0C 4C",
    "Buzzer command status (OK)": "56 69 56 4F 74 65 63 68 32 00 0B 00 00 00 7A F8",
    "Poll for Token command rejected (OK)": "56 69 56 4F 74 65 63 68 32 00 2C 0C 00 00 69 FA",
    "Poll for Token command rejected (OK) (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 0B 00 00",
}

# Commands and timeouts (same as in PT00600.txt), used if SendCommand fails
COMMANDS = {
    "Enable Pass Through": ("2C 01 01", 10000),
    "Disable Pass Through": ("2C 01 00", 10000),
    "Enable Antenna": ("28 01 01", 5000),
    "Disable Antenna": ("28 01 00", 4000),
    "Poll for Token (10 Seconds)": ("2C 02 0A 14", 11000),
    "LED 1 ON": ("0A 02 01 01", 4000),
    "LED 1 OFF": ("0A 02 01 00", 4000),
    "Buzzer 200ms": ("0B 02 00", 4000),
    "Raw 2C 01 00": ("2C 01 00", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
timeout_ms = 0       # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name, always=False):
    # Send a command of the .txt file and keep its replies for wait().
    # always=True: also after Stop (commands that restore the reader)
    global sent_at, paused_ms, timeout_ms
    del replies[:]
    if DL.bIsStopRun and not always:
        return
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    body, timeout_ms = COMMANDS.get(name, ("", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        # NGAT can reconnect the reader first: count from the moment the command was really sent
        spent = DL.nSpentTime if ok else timeout_ms
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - spent)
    except Exception as e:
        if not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - sent_at < timeout_ms
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def only_messages():
    # True = no answer yet, only display messages (61-01) or "insert/swipe" notices (02-63)
    for reply in replies:
        if reply[30:35] not in ("61 01", "02 63"):
            return False
    return True


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # limit_ms (Docklight limit) counts from the command, plus the pauses of the script.
    # A display message (61-01) can come before the answer: keep listening for it.
    while not [1 for reply in replies if reply[30:35] != "61 01" and matches(reply, RX[name])]:
        end = sent_at + paused_ms + limit_ms
        if only_messages():
            end = max(end, sent_at + timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = poll(max(1, int(min(100, left))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: PT00600")
result = 1
send("Raw 2C 01 00")
pause(200)

if result:
    send("Enable Pass Through")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(100)

if result:
    send("Disable Pass Through")
    result = wait("Pass-Through - START and STOP (OK)", 10000)
pause(100)

if result:
    send("Disable Antenna")
    result = wait("Antenna Disabled (OK)", 4000)
    result = 0 if result or DL.bIsStopRun else 1
pause(100)

if result:
    send("LED 1 ON")
    result = wait("LED command status (OK)", 4000)
    result = 0 if result or DL.bIsStopRun else 1
pause(100)

if result:
    send("LED 1 OFF")
    result = wait("LED command status (OK)", 4000)
    result = 0 if result or DL.bIsStopRun else 1
pause(100)

if result:
    send("Buzzer 200ms")
    # Docklight waits for the LED reply (0A 00) here, so an accepted buzzer command was never seen
    result = wait("Buzzer command status (OK)", 4000)
    result = 0 if result or DL.bIsStopRun else 1
pause(100)

if result:
    send("Poll for Token (10 Seconds)")
    result = wait("Poll for Token command rejected (OK)", 1200)

    if not result:
        result = wait("Poll for Token command rejected (OK) (NEO2)", 1200)
pause(100)
send("Raw 2C 01 00", True)
pause(200)

if not result:
    fail("Final result = FAILED")
summary()
