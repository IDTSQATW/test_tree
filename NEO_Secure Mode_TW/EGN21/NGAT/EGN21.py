# EGN21
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "poll resp ok": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
}

YES = 6
NO = 7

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


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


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


# =====================================================================
#  Converted from EGN21.pts
# =====================================================================
result = 1
usercheck = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN21")
try:
    precondition()
    if result:
        loadkey_D()
    if result:
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)")
        result = wait("enc on", 2000)
    if result:
        log("--- Auto poll")
        send("auto poll")
        result = wait("poll resp ok", 2000)
    if result:
        log("--- Blue LED ON")
        send("F0-F7-----Enable Blue LED")
        pause(1000)
        DL.ShowMessageBox("", "Click OK, tap/ swipe card", 0)
        pause(8000)
        usercheck = yes_no("Does reader return any data?")
        if usercheck == YES:
            result = 0
        if result:
            usercheck = yes_no("Does LCD/ LED/ BEEP work?")
            if usercheck == NO:
                result = 0
    if result:
        log("--- Blue LED OFF")
        send("F0-F6-----Disable Blue LED")
        pause(1000)
        DL.ShowMessageBox("", "Click OK, tap/ swipe card", 0)
        pause(8000)
        usercheck = yes_no("Does reader return any data?")
        if usercheck == YES:
            result = 0
        if result:
            usercheck = yes_no("Does LCD/ LED/ BEEP work?")
            if usercheck == YES:
                result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
