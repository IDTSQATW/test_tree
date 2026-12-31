# AC204: CL common AID function (EFTPOS), converted from AC204.pts
# Card: #474 (Card script\Card 474# Cobrand EFTPOS-Visa.py)
# The commands and their timeouts are in AC204.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands and timeouts (same as in the .txt file), used only if SendCommand fails
COMMANDS = {
    "Set default config": ("04 09", 10000),
    "Poll on Demand": ("01 01 01", 2000),
    "Burst Off": ("04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("04 00 DF EE 7E 01 00", 2000),
    "Set tag DFED48 = 40 (Prefer US Common Debit EFTPOS AID)": ("04 00 DF ED 48 01 40", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 02 00 9C 01 00 DF EF 37 01 02", 10000),
}

# Expected replies
RX = {
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "Tag 84 = A0000000031010 (VISA)": "84 07 A0 00 00 00 03 10 10",
    "Tag 84 = A00000038410 (EFTPOS)": "84 06 A0 00 00 03 84 10",
}

replies = []         # replies of the last command
watch = Stopwatch.StartNew()
wait_from = 0        # start time of the next wait(), in ms


def log(text):
    DL.SetWindowText("Black", text)


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:                   # Stop button: GetResponse only returns "STOPPED BY USER!"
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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    log("--- " + name)
    wait_from = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout = COMMANDS[name]
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", body, timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))


def wait(name, limit_ms):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if [r for r in replies if RX[name] in r]:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until or DL.bIsStopRun:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
    DL.SetWindowText("Red", "[" + name + "] not received: FAIL")
    return 0


def tap_card(tag84, limit_ms):
    # Tap card #474, the reader must use the AID in tag 84
    DL.ShowMessageBox("Card", "Click OK --> Tapped #474 card", 0)
    send("02-40")
    pause(1000)
    ok = wait("02 23", limit_ms)
    if ok:
        ok = wait(tag84, limit_ms)
    pause(500)
    return ok


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC204")
isNEO2 = DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1
log("readerType = " + ("NEO2" if isNEO2 else "not NEO2"))

send("Set default config")
result = wait("04 00", 10000)

if result:
    send("Poll on Demand")
    result = wait("01 00", 2000)
    pause(500)

if result:
    send("Burst Off (NEO2)" if isNEO2 else "Burst Off")
    result = wait("04 00", 2000)
    pause(500)

# Set common AID (EFTPOS)
if result:
    send("Set tag DFED48 = 40 (Prefer US Common Debit EFTPOS AID)")
    result = wait("04 00", 2000)
    pause(500)

if result:
    DL.SetWindowText("Blue", "===== [1/2] DFED48 = 40: EFTPOS AID expected =====")
    result = tap_card("Tag 84 = A00000038410 (EFTPOS)", 8000)

# Default setting
if result:
    send("Set default config")
    result = wait("04 00", 10000)

if result:
    DL.SetWindowText("Blue", "===== [2/2] Default setting: VISA AID expected =====")
    result = tap_card("Tag 84 = A0000000031010 (VISA)", 5000)

log("---------- END OF TEST ----------")
if DL.bIsStopRun:
    log("Stopped by the user")
    result = 0
if result:
    DL.SetWindowText("Green", "Result = PASSED")
else:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "Result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
