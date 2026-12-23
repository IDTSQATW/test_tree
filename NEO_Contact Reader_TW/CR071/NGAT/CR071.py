# CR071: converted from CR071.pts
# The commands and their timeouts are in CR071.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "91 00": "56 69 56 4F 74 65 63 68 32 00 91 00 00 00 D4 CC",
    "91 05": "56 69 56 4F 74 65 63 68 32 00 91 05 00 00",
    "C7-A2 resp": "30 81 86 02 01 01 31 81 80 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF",
    "C7-A2 resp cmd data 502 bytes": "30 82 01 F2 02 01 01 31 82 01 EB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF",
}
YES = 6
NO = 7
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    ok = DL.SendCommand(tid)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    if ok:
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            replies.append(" ".join(str(reply).upper().split()))
    else:
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # Check the replies of the last send(): 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    pattern = RX[name]
    hits = [i for i in range(len(replies)) if matches(replies[i], pattern)]
    first = hits[0] if hits else 0
    if DL.Check_RXResponse(first, pattern, False) and len(hits) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
readercheck = 0

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)")
        result = wait("set dukpt type", 2000)
        pause(500)

        if result:
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("get dukpt type", 2000)
            pause(500)

            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)

                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR071")
readercheck = yes_no("Does reader support MSR White List?")

if readercheck == YES:
    if result:
        log("--- 91-10 (JIRA#CS-3585) 4 BIN ranges")
        send("91-10 (JIRA#CS-3585) 4 BIN ranges")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- C7-A2 Retrieve Get MSR Whitelist")
        send("C7-A2 Retrieve Get MSR Whitelist")
        result = wait("C7-A2 resp", 2000)
        pause(500)

    if result:
        log("--- 91-10 5 BIN ranges")
        send("91-10 5 BIN ranges")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- 91-10 (JIRA#CS-3890) cmd data 374 bytes")
        send("91-10 (JIRA#CS-3890) cmd data 374 bytes")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- 91-10 cmd data 502 bytes")
        send("91-10 cmd data 502 bytes")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- 91-10 cmd data 534 data (out of scope)")
        send("91-10 cmd data 534 data (out of scope)")
        result = wait("91 05", 2000)
        pause(500)

    if result:
        log("--- C7-A2 Retrieve Get MSR Whitelist")
        send("C7-A2 Retrieve Get MSR Whitelist")
        result = wait("C7-A2 resp cmd data 502 bytes", 2000)
        pause(500)
    send("Clear MSR White List")
    pause(500)
else:
    log("The reader did not support White List, Skip this case.")

if not result:
    fail("Final result = FAILED")
summary()
