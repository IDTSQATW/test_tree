# ST603
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in ST603.txt)
COMMANDS = {
    "04-09 (2)": "04 09",
    "Case 0.1 - Get VAS Only": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.3 - Secure Get VAS Only": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.6 - Get VAS AND Payment": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.8 - Secure Get VAS AND Payment": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.13 - Get VAS OR Payment": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.14 - Secure Get VAS OR Payment": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 08 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.5 - Push VAS Only": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "Case 0.10 - Push VAS AND Payment": "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 0C 47 6F 6F 67 6C 65 20 53 74 6F 72 65 DF ED 01 00 DF ED 02 05 40 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00",
    "04-00 Terminal Mode = Get VAS Only": "04 00 DF EF 1A 01 02 DF ED 28 01 00",
    "04-00 Terminal Mode = Secure Get VAS Only": "04 00 DF EF 1A 01 0A DF ED 28 01 00",
    "04-00 Terminal Mode = Get VAS AND Payment": "04 00 DF EF 1A 01 01 DF ED 28 01 00",
    "04-00 Terminal Mode = Secure Get VAS AND Payment": "04 00 DF EF 1A 01 09 DF ED 28 01 00",
    "04-00 Terminal Mode = Get VAS OR Payment": "04 00 DF EF 1A 01 00 DF ED 28 01 00",
    "04-00 Terminal Mode = Secure Get VAS OR Payment": "04 00 DF EF 1A 01 08 DF ED 28 01 00",
    "04-00 Terminal Mode = Push VAS Only": "04 00 DF EF 1A 01 06 DF EF 1B 41 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65",
    "04-00 Terminal Mode = Push VAS AND Payment": "04 00 DF EF 1A 01 05 DF EF 1B 82 01 41 14 03 65 73 73 72 94 03 03 6F 69 64 04 23 34 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 16 2E 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 65 73 73 72 94 03 03 6F 69 64 04 04 D2 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74",
    "04-00 Terminal Mode = Payment Only": "04 00 DF EF 1A 01 03",
    "C7-65 set private key": "C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D",
    "01-01 - Auto Poll": "01 01 00",
    "Burst mode OFF": "04 00 FF F7 01 00",
    "01-0C - Data output = Simplified output mode": "01 0C 01",
    "01-0C - Data output = Tags only": "01 0C 02",
    "01-0D - Auto output = for good & bad reads": "01 0D 02",
}

# Expected replies (?? = any byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "02-xx resp 1_2": "33 32 34 32 33 34 32 33 34",
    "02-xx resp 2_2": "33 32 34 32 33 34 32 33 34",
    "02 23": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-xx resp 3_2": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 3D 31 39 30 36 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F DF EE 26 01",
    "02-xx resp 4_2": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 3D 31 39 30 36 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F DF EE 26 01",
    "02-xx resp 5_2": "33 32 34 32 33 34 32 33 34",
    "02-xx resp 6_2": "33 32 34 32 33 34 32 33 34",
    "02-xx resp 7_2": "",
    "02-xx resp 8_2": "FF EE 08 00 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 3D 31 39 30 36 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F DF EE 26 01",
    "02-xx resp 9_2": "56 69 56 4F 74 65 63 68 32 00 02 23",
    "02-xx resp 1_3": "DF ED 5F 01 57 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 2_3": "DF ED 5F 01 57 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "23": "DF ED 5F 01 23",
    "02-xx resp 3_3": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 3D 31 39 30 36 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F DF EE 26 01",
    "02-xx resp 4_3": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 3D 31 39 30 36 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F DF EE 26 01",
    "02-xx resp 5_3": "DF ED 5F 01 57 FF EE 08 67 DF EF 76 63 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 28 61 73 76 94 01 06 69 05 01 12 34 56 78 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 6_3": "DF ED 5F 01 57 FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 7_3": "DF ED 5F 01 57 FF EE 08 00 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01",
    "02-xx resp 8_3": "FF EE 08 00 DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 35 34 31 33 31 32 33 34 35 36 37 38 34 38 30 30 3D 31 39 30 36 31 30 31 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 3F DF EE 26 01",
    "02-xx resp 9_3": "DF ED 5F 01 23",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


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


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def not_sent(name):
    # Docklight sends a sequence that does not exist in the .ptp file: nothing goes out
    warn("Send sequence not found: [" + name + "]")
    return False


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from ST603.pts
# =====================================================================
result = 1
cmd = ""
failcount = 0
i = 0
j = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST603")
readerType = ask_reader_type()
log("readerType = " + readerType)
try:
    if result:
        clear_replies()
        log("--- 04-09 reset to default")
        send("04-09 (2)", 6000)
        result = wait("04 00", 6000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-01 - Auto Poll")
        send("01-01 - Auto Poll", 2000)
        result = wait("01 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- Burst mode OFF")
        if readerType != "NEO2":
            send("Burst mode OFF", 3000)
        if readerType == "NEO2":
            not_sent("Burst mode OFF (NEO2)")
        result = wait("04 00", 3000)
        pause(500)
    if result:
        clear_replies()
        log("--- C7-65 set private key")
        send("C7-65 set private key", 2000)
        result = wait("C7 00", 2000)
        pause(500)
    if result:
        clear_replies()
        log("--- 01-0D - Auto output = for good & bad reads")
        send("01-0D - Auto output = for good & bad reads", 2000)
        result = wait("01 00", 2000)
        pause(500)
    for i in range(2, 4):
        if i == 2:
            if result:
                clear_replies()
                log("=======================================================")
                log("--- 01-0C - Data output =  Simplified output mode")
                send("01-0C - Data output = Simplified output mode", 2000)
                result = wait("01 00", 2000)
                pause(500)
        if i == 3:
            if result:
                clear_replies()
                log("=======================================================")
                log("--- 01-0C - Data output =  Tags only")
                send("01-0C - Data output = Tags only", 2000)
                result = wait("01 00", 2000)
                pause(500)
        for j in range(1, 10):
            if j == 1:
                if result:
                    clear_replies()
                    log("--- Case 0.1 - Get VAS Only")
                    send("Case 0.1 - Get VAS Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.1 - Get VAS Only"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Get VAS Only")
                    send("04-00 Terminal Mode = Get VAS Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 2:
                if result:
                    clear_replies()
                    log("--- Case 0.3 - Secure Get VAS Only")
                    send("Case 0.3 - Secure Get VAS Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.3 - Secure Get VAS Only"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Secure Get VAS Only")
                    send("04-00 Terminal Mode = Secure Get VAS Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 3:
                if result:
                    clear_replies()
                    log("--- Case 0.6 - Get VAS AND Payment")
                    send("Case 0.6 - Get VAS AND Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.6 - Get VAS AND Payment"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Get VAS AND Payment")
                    send("04-00 Terminal Mode = Get VAS AND Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 4:
                if result:
                    clear_replies()
                    log("--- Case 0.8 - Secure Get VAS AND Payment")
                    send("Case 0.8 - Secure Get VAS AND Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.8 - Secure Get VAS AND Payment"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Secure Get VAS AND Payment")
                    send("04-00 Terminal Mode = Secure Get VAS AND Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 5:
                if result:
                    clear_replies()
                    log("--- Case 0.13 - Get VAS OR Payment")
                    send("Case 0.13 - Get VAS OR Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.13 - Get VAS OR Payment"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Get VAS OR Payment")
                    send("04-00 Terminal Mode = Get VAS OR Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 6:
                if result:
                    clear_replies()
                    log("--- Case 0.14 - Secure Get VAS OR Payment")
                    send("Case 0.14 - Secure Get VAS OR Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.14 - Secure Get VAS OR Payment"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Secure Get VAS OR Payment")
                    send("04-00 Terminal Mode = Secure Get VAS OR Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 7:
                if result:
                    clear_replies()
                    log("--- Case 0.5 - Push VAS Only")
                    send("Case 0.5 - Push VAS Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.5 - Push VAS Only"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Push VAS Only")
                    send("04-00 Terminal Mode = Push VAS Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 8:
                if result:
                    clear_replies()
                    log("--- Case 0.10 - Push VAS AND Payment")
                    send("Case 0.10 - Push VAS AND Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.10 - Push VAS AND Payment"
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Push VAS AND Payment")
                    send("04-00 Terminal Mode = Push VAS AND Payment", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
            if j == 9:
                if result:
                    clear_replies()
                    log("--- 04-00 Terminal Mode = Payment Only")
                    send("04-00 Terminal Mode = Payment Only", 2000)
                    result = wait("04 00", 2000)
                    pause(500)
                    cmd = "Case 0.1 - Payment Only"
            if result:
                clear_replies()
                log("--- VAS data auto output")
                message("Tap phone (Merchant APP: %s) --> Click OK" % cmd)
                if j == 3 or j == 4 or j == 8:
                    if i == 2:
                        result = wait("02 23", 2000)
                    if i == 3:
                        result = wait("23", 2000)
                    if result:
                        result = wait("02-xx resp %s_%s" % (j, i), 2000)
                else:
                    result = wait("02-xx resp %s_%s" % (j, i), 2000)
                if i == 2 and j == 7:
                    result = 0 if result else 1
                pause(500)
                if not result:
                    failcount = failcount + 1
                    log("** FAIL")
                    result = 1
    if failcount:
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
