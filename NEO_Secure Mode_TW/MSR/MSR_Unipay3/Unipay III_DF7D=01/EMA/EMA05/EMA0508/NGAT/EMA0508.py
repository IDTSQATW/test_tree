# EMA0508
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in EMA0508.txt)
COMMANDS = {
    "Encrypted Output Data Parameter Default": "04 00 FF EE 1D 05 04 04 2A 0C 31",
    "MaskAscii 04 04 7E 0C 31": "04 00 FF EE 1D 05 04 04 7E 0C 31",
    "Set MSR Secure Parameters (C7-38)- 08": "C7 38 DF DE 04 01 08",
    "1-use AES to encrypt (C7-32)": "C7 32 01",
    "Get account DUKPT encryption type (C7-33)": "C7 33",
    "Erase All Key (83-00)": "83 00",
    "Load Plaintext Key - command 1 (80-00)": "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30",
    "Load Plaintext Key - command 2 (80-00)": "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30",
    "Load Encrypted KPK (80-01)": "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39",
    "Enter DUKPT Key (81-00)": "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33",
    "Enable Data Encryption (C7-36)": "C7 36 03",
    "Auto Poll (01-01)": "01 01 00",
    "Poll on Demand (01-01)": "01 01 01",
    "Burst Off (04-00)": "04 00 FF F7 01 00",
    "Activate Transaction (02-40) - 9F02": "02 40 0A 9F 02 06 00 00 00 00 10 00",
    "03-40------Get Transaction Result": "03 40",
}

# Expected replies (?? = any byte)
RX = {
    "Set MSR Secure Parameters (C7-38) Default successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Set Encrypted Output Data Parameter (Default) successfully": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Erase all key successfully": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "Set encryption type successfully": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Check encryption - AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 ?? ??",
    "Load Plaintext Key successfully": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "Load DUKPT Key successfully": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "Data Encryption enable": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "Poll mode response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Burst mode response": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Activate transaction response - Discover (FFEE1D=04 04 7E 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 7E 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E 3B 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 3D 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "get transaction result response - Discover (FFEE1D=04 04 7E 0C 31)": "02 2F 01 80 1F 44 28 00 B3 9B 25 7E 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 33 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E 3B 36 35 31 30 7E 7E 7E 7E 7E 7E 7E 7E 30 30 32 36 3D 31 37 31 32 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 3F 7E EB AB 97 04 89 00 E7 C6 5D BC FB BC F9 B3 B5 CA FC 1F 2C A0 AF 39 EC D2 C0 84 15 E4 E9 B9 9D 06 A3 BB B0 91 70 E1 76 B2 C2 17 90 88 84 22 A8 3C D7 12 EA B5 DC A4 A7 0B 5D A0 65 9B C1 73 09 31 92 1F 7B 23 2E F6 FA 1D A4 0A 65 19 BB E1 39 4D 80 EC E5 50 73 BB BD 82 99 65 D2 EF E2 91 26 97 BA 56 C4 62 C8 18 70 F2 DE 1C AC 97 95 6C 0E 48 5E 8C 9F BB 62 EE 55 E7 47 B1 43 94 B2 D7 F4 31 51 48 AB 78 7E 8B 8D 05 DC 8A C9 07 9E FC 98 53 27 0B ED B9 10 02 52 D6 AA D8 46 CB 85 69 24 FE 7C 93 52 0B 36 DA D9 25 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
}

replies = []         # replies of the last command
extra = []           # data received without a command
check_point = 0
watch = Stopwatch.StartNew()


def send(name, timeout_ms, data=""):
    # Send a command and keep its replies for wait().
    # SendIOCommand is used because SendCommand can throw an error in this test.
    del replies[:]
    command = COMMANDS[name]
    for byte in data.split():
        command = command.replace("??", byte, 1)
    command = command.replace("??", "00")
    for attempt in range(2):
        try:
            DL.SendIOCommand("IDG", command, timeout_ms, 1)
            read_replies()
            break
        except Exception as e:
            DL.SetWindowText("Orange", "Send error on [" + name + "]: " + str(e))
            if attempt == 0:
                reconnect()
            else:
                warn("[" + name + "] could not be sent after reconnecting")
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    if not hits or not DL.Check_RXResponse(hits[0], RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Read all reply slots: a late reply can be in slot 1 while slot 0 is empty
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        replies.append(" ".join(reply.upper().split()))
    while replies and not replies[-1]:
        replies.pop()


def reconnect():
    # Close and open the reader connection again after a send error
    DL.SetWindowText("Orange", "Reconnecting to the reader...")
    try:
        DL.CloseDevice()
    except Exception:
        pass
    time.sleep(3)
    try:
        DL.OpenDevice()
    except Exception as e:
        DL.SetWindowText("Orange", "OpenDevice error: " + str(e))
    time.sleep(1)


def clear_extra():
    # Forget the data received without a command
    del extra[:]


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def PrintMyResult(result):
    global check_point
    check_point += 1
    if result:
        log("Result = PASSED (check point %d)" % check_point)
    else:
        if DL.fails == 0:
            fail("Result = FAILED (check point %d)" % check_point)
        else:
            DL.SetWindowText("Red", "Result = FAILED (check point %d)" % check_point)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if (0 < (DL.fails + DL.warnings)):
        msg = "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails)
        if fail_log:
            msg += "\r\n Failed items:\r\n  " + "\r\n  ".join(fail_log)
        DL.setText("RED", msg)
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


def wait_data(name, ms=10000):
    """Docklight sees data the reader sends on its own (02 02 5B 2F = LEFT button,
    02 03 4B 0E = RIGHT button, card data ...) in the same RX stream as the last response.
    NGAT keeps it apart, so look in the last responses, then poll GetResponse for it."""
    pat = RX[name]
    start = now_ms()
    while True:
        pool = list(replies) + extra
        if [r for r in pool if matches(r, pat)] or matches(" ".join(pool), pat):
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now_ms() - start >= ms:
            break
        try:
            r = DL.GetResponse()
        except Exception:
            r = None
        if r is not None and str(r).strip() != "":
            extra.append(spaced(r))
            continue
        time.sleep(0.2)
    DL.SetWindowText("Orange", "[" + name + "] not received in " + str(int(ms) // 1000) + " s")
    return 0


def step(seq, rxname, tmo, title=None, after=0, guard=True):
    """[If result <> 0 Then] SendSequence seq: result = WaitForSequence(rxname, 1, tmo)"""
    global result
    if guard and not result:
        return
    clear_extra()
    if title:
        DL.SetWindowText("Blue", title)
    send(seq, tmo)
    result = wait(rxname, tmo)
    if not result:
        _miss.append(" ".join(seq.split()) + " -> [" + rxname + "]")
    if after:
        pause(after)


def send_only(seq, title, after):
    """DL.SendSequence without WaitForSequence (the reply is not checked), then DL.Pause"""
    clear_extra()
    DL.SetWindowText("Blue", title)
    send(seq, 5000)
    pause(after)


def finish():
    log("---------- END OF TEST ----------")
    if not result:
        if _miss:
            fail_log.append("Not received: " + _miss[-1])
        for m in _miss[:-1]:
            DL.SetWindowText("Orange", "Also not received earlier: " + m)
    PrintMyResult(result)


def precondition():
    # no result check inside the sub: every command is sent, result = last WaitForSequence
    step("Erase All Key (83-00)", "Erase all key successfully", 10000, "--- Erase all Key", after=500, guard=False)
    step("1-use AES to encrypt (C7-32)", "Set encryption type successfully", 10000, "--- Encryption type = AES", after=500, guard=False)
    step("Get account DUKPT encryption type (C7-33)", "Check encryption - AES", 10000, "--- Check encryption", after=500, guard=False)
    step("Load Plaintext Key - command 1 (80-00)", "Load Plaintext Key successfully", 10000, "--- Load Plaintext Key - command 1 (80-00)", after=500, guard=False)
    step("Load Plaintext Key - command 2 (80-00)", "Load Plaintext Key successfully", 10000, "--- Load Plaintext Key - command 2 (80-00)", after=500, guard=False)
    step("Load Encrypted KPK (80-01)", "Load Plaintext Key successfully", 10000, "--- Load Encrypted KPK (80-01)", after=500, guard=False)
    step("Enter DUKPT Key (81-00)", "Load DUKPT Key successfully", 10000, "--- Enter DUKPT Key (81-00)", after=500, guard=False)
    step("Enable Data Encryption (C7-36)", "Data Encryption enable", 10000, "--- Enable Data Encryption (C7-36)", after=500, guard=False)
    step("Set MSR Secure Parameters (C7-38)- 08", "Set MSR Secure Parameters (C7-38) Default successfully", 10000, "--- Set MSR Secure Parameters (C7-38)- 08 (Default)", after=300, guard=False)


def POM():
    step("Poll on Demand (01-01)", "Poll mode response", 10000, "1. Poll on Demand", after=300, guard=False)
    step("Burst Off (04-00)", "Burst mode response", 10000, "2. Burst OFF", after=300, guard=False)


def ATP():
    step("Auto Poll (01-01)", "Poll mode response", 10000, "1. Auto poll", after=300, guard=False)
    step("Burst Off (04-00)", "Burst mode response", 10000, "2. Burst OFF", after=300, guard=False)
    DL.SetWindowText("Blue", "3. Please swipe the Discover card now (03-40 is sent in 3 s)")
    pause(3000)


fail_log = []
# =====================================================================
#  Converted from EMA0508.pts
# =====================================================================
result = 1
_miss = []

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EMA0508")
try:
    step("MaskAscii 04 04 7E 0C 31", "Set Encrypted Output Data Parameter (Default) successfully", 10000, "--- Tag FFEE1D = 04 04 7E 0C 31")
    step("Poll on Demand (01-01)", "Poll mode response", 10000)

    # ---- Poll on Demand + Burst mode OFF
    if result:
        precondition()
    if result:
        clear_extra()
        DL.SetWindowText("Blue", "***Poll on Demand + Activate Transaction***")
    if result:
        POM()
    if result:
        clear_extra()
        DL.SetWindowText("Blue", "3. Activate Transaction")
        DL.SetWindowText("Blue", "4. Please swipe the Discover card now (10 s)")
        # The reply comes when the card is swiped (a few seconds): wait for it as a normal
        # response (10 s, the Docklight limit); if it is not in the response slots, poll
        # GetResponse for the rest of the 10 s.
        t0 = now_ms()
        send("Activate Transaction (02-40) - 9F02", 10000)
        left = 10000 - int(now_ms() - t0)
        if left < 0:
            left = 0
        result = wait_data("Activate transaction response - Discover (FFEE1D=04 04 7E 0C 31)", left)
        if not result:
            _miss.append("Activate Transaction (02-40) - 9F02 -> [Activate transaction response - Discover (FFEE1D=04 04 7E 0C 31)]")
        pause(200)

    # ---- Auto Poll + Burst mode OFF
    if result:
        precondition()
    if result:
        clear_extra()
        DL.SetWindowText("Blue", "---Auto poll + burst mode off ---")
    if result:
        ATP()
    step("03-40------Get Transaction Result", "get transaction result response - Discover (FFEE1D=04 04 7E 0C 31)", 10000, "4. Get transaction result in AutoPoll")

    # ---- restore tag FFEE1D = 04 04 2A 0C 31 (default); the .pts does not check the reply
    send_only("Encrypted Output Data Parameter Default", "--- PrePAN 04 04 2A 0C(Default)", 300)

    finish()
except SystemExit:
    pass
except Exception as e:
    fail("Script error: " + str(e))
    fail_log.append("Script error: " + str(e))
summary()
