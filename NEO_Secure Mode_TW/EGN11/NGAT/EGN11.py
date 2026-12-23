# EGN11
import re
import time

RetOfStep = True
Result = True

# Expected replies (?? = any byte)
RX = {
    "18-01 resp OK": "56 69 56 4F 74 65 63 68 32 00 18 00 00 00 FA 83",
    "83-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-00 resp OK": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "silk resp OK": "06 02 46 46 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 0D 0A 03",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "02-01 resp OK": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? 81 FF EE 12 0A FF FF 22 22 22 22 23 40 00 01 FF EE 13 C1",
    "c7-2f resp ok": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "81-02 resp ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 0C FF FF FF FF FF 01 FF FF FF FF FF FF 80 1F",
}

replies = []         # replies of the last command


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    del replies[:]
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # limit_ms is the Docklight limit; the timeout in use is TIMEOUT: in the .txt file.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if not DL.Check_RXResponse(first, RX[name], False) or len(hits) < count:
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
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
    del replies[:]
    warn("Send sequence not found: [" + name + "]")
    return False


def matches(reply, pattern):
    # ?? = any byte
    return re.search(pattern.replace("??", ".."), reply) is not None


# =====================================================================
#  Converted from EGN11.pts
# =====================================================================
result = 1
i = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN11")
try:
    if result:
        log("--- Ping")
        send("Ping")
        result = wait("18-01 resp OK", 2000)
        pause(300)
    if result:
        log("--- Erase All Key")
        send("HSM1.1-Vivopay Key Loading-Erase All Key")
        result = wait("83-00 resp OK", 2000)
        pause(300)
        if result:
            log("--- Loading Account DUKPT Key")
            send("HSM1.2- Vivopay Key Loading-Load KPK1.1")
            result = wait("80-00 resp OK", 2000)
            pause(300)
            if result:
                send("HSM1.3- Vivopay Key Loading-Load KPK1.2")
                result = wait("80-00 resp OK", 2000)
                pause(300)
                if result:
                    send("HSM1.4- Vivopay Key Loading-Load Key Block- BDK -33333333333333333333333333333333, KSN - FFFF2222222223400000")
                    result = wait("81-00 resp OK", 2000)
                    pause(300)
    if result:
        log("--- Loading Admin DUKPT Key")
        not_sent("HSM2.1-Silk2.0 Key Loading-Load KSN: FFFF2222222222C00000")
        result = wait("silk resp OK", 2000)
        pause(300)
        if result:
            not_sent("HSM2.1-Silk2.0 Key Loading-Load Key- Key: 33333333333333333333333333333333, KSN: FFFF2222222222C00000")
            result = wait("silk resp OK", 2000)
            pause(300)
    if result:
        log("--- Get admin key status")
        send("get admin key status")
        result = wait("c7-2f resp ok", 5000)
    if result:
        log("--- Get account key status")
        send("get account key status")
        result = wait("81-02 resp ok", 5000)
    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption (C7-36)")
        result = wait("C7-xx ok resp", 5000)
    if result:
        DL.ShowMessageBox("", "Click OK and then tap ViVOtech card", 0)
        log("--- Activate Transaction")
        send("02-01-----Activate Transaction (10 sec timeout)")
        result = wait("02-01 resp OK", 5000)
        pause(500)
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
