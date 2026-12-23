# ADPT005-1: converted from ADPT005-1.pts
# The commands and their timeouts are in ADPT005-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 0E",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "write data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 91 00 31 76",
    "read data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 91 00 0E 9C",
    "2C 0A": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00 DB 5A",
}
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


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

def pollcard():
    global result
    if result:
        log("--- Poll for token")
        send("Step 2. Poll for token")
        result = wait("poll token resp (NEO2)", 2000)
        pause(200)


def maintest():
    global result
    if result:
        log("--- GetVersion 1")
        send("Step 3. GetVersion 1")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- GetVersion 2")
        send("Step 4. GetVersion 2")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- GetVersion 3")
        send("Step 5. GetVersion 3")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Select default AID")
        send("Step 6. Select default AID")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Auth 1 Get RandA")
        send("Step 7. Auth 1 Get RandA")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Authenticate")
        send("Step 8. Authenticate")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Select APP 000000")
        send("Step 9. Select APP 000000")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Create App 000111 with KeySetting 0F and 01 Key")
        send("Step 10. Create App 000111 with KeySetting 0F and 01 Key")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Select APP 000111")
        send("Step 11. Select APP 000111")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Create a Plain Text with ID 01, size 100000")
        send("Step 12. Create a Plain Text with ID 01, size 100000")
        result = wait("2c cmd 00 resp", 2000)
        pause(200)

    if result:
        log("--- Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD")
        send("Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD")
        result = wait("write data resp", 2000)
        pause(200)

    if result:
        log("--- Read file 01, no offset , no size")
        send("Step 14. Read file 01, no offset , no size")
        result = wait("read data resp", 2000)
        pause(200)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT005-1")
message("Place Mifare DESFire EV1 2K card on reader and then click OK")

if result:
    log("--- PassThrough Start")
    send(">>>>> Set PT mode ON >>>>>>>>>>>>>>>")
    result = wait("pt resp", 2000)
    pause(200)
pollcard()
maintest()

if result:
    log("--- 2C-0D w/ A8 = DESELECT !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    send("2C-0D w/ A8 = DESELECT")
    result = wait("2c cmd 00 resp", 2000)
    pause(200)

if result:
    log("--- Select APP 000111")
    send("Step 11. Select APP 000111")
    result = wait("2C 0A", 2000)
    pause(200)

if result:
    log("--- Read file 01, no offset , no size")
    send("Step 14. Read file 01, no offset , no size")
    result = wait("2C 0A", 2000)
    pause(200)
pollcard()

if result:
    log("--- Select APP 000111")
    send("Step 11. Select APP 000111")
    result = wait("2c cmd 00 resp", 2000)
    pause(200)

if result:
    log("--- Read file 01, no offset , no size")
    send("Step 14. Read file 01, no offset , no size")
    result = wait("read data resp", 2000)
    pause(200)

if result:
    log("--- PassThrough Stop")
    send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
    result = wait("pt resp", 10000)
else:
    log("--- PassThrough Stop")
    send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
    pause(300)

if not result:
    fail("Final result = FAILED")
summary()
