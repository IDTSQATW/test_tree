# USAT100: converted from USAT100.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in USAT100.txt)
COMMANDS = {
    "Burst mode off": "04 00 FF F7 01 00",
    "Burst mode off (NEO2)": "04 00 DF EE 7E 01 00",
    "Poll on Demand": "01 01 01",
    "AT 02-40": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "Cancel Transaction": "05 01",
}

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "USAT Maintenance": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 36 02 30 00 80 1E 00 1F 00 82 00 3B 36 33 39 36 32 31 31 32 30 30 31 30 30 30 31 32 31 32 3D 33 37 31 32 35 34 33 30 32 3F 35 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08 ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** DF EF 4C 06 00 1E 00 00 00 00 DF EF 4D 1E 3B 36 33 39 36 32 31 31 32 30 30 31 30 30 30 31 32 31 32 3D 33 37 31 32 35 34 33 30 32 3F",
    "Blackboard-Valid card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 4F 02 49 00 83 1F 25 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 56 41 4C 49 44 20 43 41 52 44 2C 20 42 41 4C 20 24 39 39 39 2E 30 30 3F 35 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 30 3F 3A ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "Blackboard-Invalid account": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 47 02 41 00 83 1F 1D 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 49 4E 56 41 4C 49 44 20 41 43 43 4F 55 4E 54 3F 37 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 32 3F 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "Blackboard -$0.00 balance": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 1F 28 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 56 41 4C 49 44 20 43 41 52 44 20 42 41 4C 41 4E 43 45 20 3D 20 24 30 2E 30 30 3F 24 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 31 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "Blackboard-Expired": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 49 02 43 00 83 1F 1F 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 45 58 50 49 52 45 44 20 42 41 4C 20 24 35 2E 30 30 3F 20 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 34 3F 3E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "Blackboard-lost card": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 08 DF EE 25 02 00 11 DF EE 23 41 02 3B 00 83 1F 17 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 4C 4F 53 54 20 43 41 52 44 3F 37 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 33 3F 39 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 04 DF 30 01 0C DF EE 26 01 08",
    "USAT Maintenance (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 36 02 30 00 80 1E 00 1F 00 82 00 3B 36 33 39 36 32 31 31 32 30 30 31 30 30 30 31 32 31 32 3D 33 37 31 32 35 34 33 30 32 3F 35 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "Blackboard-Valid card (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 4F 02 49 00 83 1F 25 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 56 41 4C 49 44 20 43 41 52 44 2C 20 42 41 4C 20 24 39 39 39 2E 30 30 3F 35 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 30 3F 3A ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "Blackboard-Invalid account (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 47 02 41 00 83 1F 1D 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 49 4E 56 41 4C 49 44 20 41 43 43 4F 55 4E 54 3F 37 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 32 3F 38 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "Blackboard -$0.00 balance (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 52 02 4C 00 83 1F 28 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 56 41 4C 49 44 20 43 41 52 44 20 42 41 4C 41 4E 43 45 20 3D 20 24 30 2E 30 30 3F 24 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 31 3F 3B ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "Blackboard-Expired (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 49 02 43 00 83 1F 1F 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 45 58 50 49 52 45 44 20 42 41 4C 20 24 35 2E 30 30 3F 20 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 34 3F 3E ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
    "Blackboard-lost card (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 28 DF EE 25 02 00 11 DF EE 23 41 02 3B 00 83 1F 17 13 00 83 00 25 42 4C 41 43 4B 42 4F 41 52 44 20 4C 4F 53 54 20 43 41 52 44 3F 37 3B 39 39 38 37 37 37 30 30 30 30 30 30 31 32 32 33 3F 39 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03 9F 39 01 90 FF EE 01 ?? DF EE 30 01 0C DF EE 26 02 28 00",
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


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
    # ?? = any byte, ** = optional byte
    pattern = pattern.replace("??", "..") + " "
    pattern = re.sub(r"(?:\*\* )+", lambda m: "(?:.. ){0,%d}" % (len(m.group()) // 3), pattern)
    return re.search(pattern, reply + " ") is not None


#  Objective: to verify 6 test Blackboard cards provided by USAtech
# =====================================================================
result = 1
card = ""
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: USAT100")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

try:
    if result:
        clear_replies()
        log("--- Burst mode off *** %s" % readerType)

        if readerType != "NEO2":
            send("Burst mode off", 3000)
        else:
            send("Burst mode off (NEO2)", 3000)
        result = wait("04 00", 3000)

    if result:
        clear_replies()
        log("--- Poll on Demand")
        send("Poll on Demand", 3000)
        result = wait("01 00", 3000)

    if result:
        i = 1

        while i <= 6:
            if i == 1: card = "USAT Maintenance"

            if i == 2: card = "Blackboard-Valid card"

            if i == 3: card = "Blackboard-Invalid account"

            if i == 4: card = "Blackboard -$0.00 balance"

            if i == 5: card = "Blackboard-Expired"

            if i == 6: card = "Blackboard-lost card"

            if result:
                clear_replies()
                # Docklight: prompt first, then send; the reader answers after the swipe
                # (02-40 reader timeout 0A = 10 s, TIMEOUT 10000 in USAT100.txt)
                ans = DL.ShowMessageBox("", "Click OK --> Swipe %s" % card, 0)

                if ans == 1:
                    log("--- AT 02-40")
                    send("AT 02-40", 10000)

                    if readerType != "NEO2":
                        result = wait(card, 10000)
                    else:
                        result = wait("%s (NEO2)" % card, 10000)
                    pause(200)
                else:
                    # NGAT only: operator answered No -> send Cancel Transaction (05-01), card not tested
                    log("--- Operator answered No: %s not swiped, send Cancel Transaction (05-01)" % card)
                    send("Cancel Transaction", 3000)

                    if replies:
                        log("05-01 response: " + replies[0])
                    fail("%s: not tested (operator answered No)" % card)
                    result = 0
            i = i + 1
    log("---------- END OF TEST ----------")
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
