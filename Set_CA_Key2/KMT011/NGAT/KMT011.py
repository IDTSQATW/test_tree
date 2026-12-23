# KMT011
import time

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Successful Command": "56 69 56 4F 74 65 63 68 32 00 D0 00 00 00 CC E4",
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
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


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


def matches(reply, pattern):
    return pattern in reply


def prNumKeyLoaded():
    log("\r\nNumber of key(s) already loaded: %s\r\n" % keyCounter)


# =====================================================================
#  Converted from KMT011.pts
# =====================================================================
result = 1
i = 0
keyCounter = 0
result1 = 0
unLoadedCnt = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: KMT011")
try:
    keyCounter = 0
    unLoadedCnt = 0
    if result:
        log("--- Delete All CA Public Key")
        send("DeleteAllKeys")
        result1 = wait("Successful Command", 10000)
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index 00")
        send("Set Test Key A0 00 00 00 04 - Index 00")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index 02")
        send("Set Test Key A0 00 00 00 04 - Index 02")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index 05")
        send("Set Test Key A0 00 00 00 04 - Index 05")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index EF")
        send("Set Test Key A0 00 00 00 04 - Index EF")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F1")
        send("Set Test Key A0 00 00 00 04 - Index F1")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F3")
        send("Set Test Key A0 00 00 00 04 - Index F3")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F5")
        send("Set Test Key A0 00 00 00 04 - Index F5")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F6")
        send("Set Test Key A0 00 00 00 04 - Index F6")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F7")
        send("Set Test Key A0 00 00 00 04 - Index F7")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F8")
        send("Set Test Key A0 00 00 00 04 - Index F8")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index F9")
        send("Set Test Key A0 00 00 00 04 - Index F9")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key A0 00 00 00 04 - Index FA")
        send("Set Test Key A0 00 00 00 04 - Index FA")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key B0 12 34 56 78 - Index F3")
        send("Set Test Key B0 12 34 56 78 - Index F3")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key B0 12 34 56 78 - Index F5")
        send("Set Test Key B0 12 34 56 78 - Index F5")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key B0 12 34 56 78 - Index F6")
        send("Set Test Key B0 12 34 56 78 - Index F6")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key B0 12 34 56 78 - Index F7")
        send("Set Test Key B0 12 34 56 78 - Index F7")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key B0 12 34 56 78 - Index F8")
        send("Set Test Key B0 12 34 56 78 - Index F8")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key B0 12 34 56 78 - Index F9")
        send("Set Test Key B0 12 34 56 78 - Index F9")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: aa")
        send("aa")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ab")
        send("ab")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ac")
        send("ac")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ad")
        send("ad")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ae")
        send("ae")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: af")
        send("af")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ba")
        send("ba")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: bb")
        send("bb")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: bc")
        send("bc")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: bd")
        send("bd")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: be")
        send("be")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: bf")
        send("bf")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ca")
        send("ca")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: cb")
        send("cb")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: cc")
        send("cc")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: cd")
        send("cd")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: ce")
        send("ce")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: cf")
        send("cf")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: da")
        send("da")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: db")
        send("db")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: dc")
        send("dc")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: dd")
        send("dd")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: de")
        send("de")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: df")
        send("df")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 06")
        send("06")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 07")
        send("07")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 08")
        send("08")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 09")
        send("09")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 10")
        send("10")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 11")
        send("11")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 12")
        send("12")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 13")
        send("13")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 14")
        send("14")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 15")
        send("15")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 16")
        send("16")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 17")
        send("17")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 18")
        send("18")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 19")
        send("19")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 20")
        send("20")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 21")
        send("21")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 22")
        send("22")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 23")
        send("23")
        result = wait("Successful Command", 10000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 24")
        send("24")
        result = wait("Successful Command", 5000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 25")
        send("25")
        result = wait("Successful Command", 5000)
        keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        pause(400)
        log("Set Test Key: 26")
        send("26")
        result = wait("Successful Command", 5000)
        keyCounter = keyCounter + 1
    if result:
        for i in range(64, 91):
            if result:
                prNumKeyLoaded()
                pause(400)
                log("Set Test Key: %s" % i)
                send(str(i))
                result = wait("Successful Command", 5000)
                keyCounter = keyCounter + 1
    if result:
        prNumKeyLoaded()
        if keyCounter < 60:
            result = 0
    log("\r\nTried to load %s keys. The number of actually loaded is %s.\r\n" % (keyCounter + unLoadedCnt, keyCounter))
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
