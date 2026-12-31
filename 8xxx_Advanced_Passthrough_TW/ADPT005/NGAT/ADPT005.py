# ADPT005: converted from ADPT005.pts
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in ADPT005.txt)
COMMANDS = {
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": "2C 01 01",
    "Step 2. Poll for token": "2C 02 00 C8",
    "Step 3. GetVersion 1": "2C 03 90 60 00 00 00",
    "Step 4. GetVersion 2": "2C 03 90 AF 00 00 00",
    "Step 5. GetVersion 3": "2C 03 90 AF 00 00 00",
    "Step 6. Select default AID": "2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00",
    "Step 7. Auth 1 Get RandA": "2C 03 90 0A 00 00 01 00 00",
    "Step 8. Authenticate": "2C 03 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00",
    "Step 9. Select APP 000000": "2C 03 90 5A 00 00 03 00 00 00 00",
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": "2C 03 90 CA 00 00 05 00 01 11 0F 01 00",
    "Step 11. Select APP 000111": "2C 03 90 5A 00 00 03 00 01 11 00",
    "Step 12. Create a Plain Text with ID 01, size 100000": "2C 03 90 CD 00 00 07 01 00 EE EE 10 00 00 00",
    "Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": "2C 03 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00",
    "Step 14. Read file 01, no offset , no size": "2C 03 90 BD 00 00 07 01 00 00 00 00 00 00 00",
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": "2C 01 00",
}

# Expected replies
RX = {
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp (NEO2)": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 08 0E",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "write data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 02 91 00 31 76",
    "read data resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 12 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 91 00 0E 9C",
}

replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
HEADER = "56 69 56 4F 74 65 63 68 32 00"
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()


def get_frames(ms):
    # Frames that arrive without a new command. No log in here: the time is measured.
    if DL.bIsStopRun:
        return []
    try:
        data = "".join(str(DL.GetResponse(ms) or "").upper().split())
    except Exception:
        data = ""
    frames = []
    for part in data.split(HEADER.replace(" ", ""))[1:]:
        frames.append(HEADER + " " + " ".join(part[k:k + 2] for k in range(0, len(part), 2)))
    return frames


def drain():
    # Frames that arrived before the next command do not count
    for k in range(20):
        frames = get_frames(50)
        if not frames:
            break
        for frame in frames:
            DL.SetWindowText("Black", "RX data (before the command): " + frame)


def read_on(start, timeout_ms):
    # If only a display message (61-01) came, read the reply of the command at once.
    # The time is measured from the start of the command, so it is never shorter than the real time.
    global spent_ms, after_message
    after_message = False
    if not replies or [reply for reply in replies if not reply.startswith(HEADER + " 61 ")]:
        return
    after_message = True
    first = len(replies)
    late = []
    while not late and watch.Elapsed.TotalMilliseconds - start < timeout_ms and not DL.bIsStopRun:
        frames = get_frames(20)
        spent_ms = watch.Elapsed.TotalMilliseconds - start
        replies.extend(frames)
        late = [frame for frame in frames if not frame.startswith(HEADER + " 61 ")]
    for reply in replies[first:]:
        DL.SetWindowText("Black", "RX data: " + reply)


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    start = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMANDS[name], TIMEOUTS.get(name, 5000), 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - start < TIMEOUTS.get(name, 5000)
    spent_ms = watch.Elapsed.TotalMilliseconds - start
    # NGAT's own time ("Time Spent") does not include its work after the reply; 0 is a valid value
    if ok and 0 <= int(DL.nSpentTime) <= spent_ms:
        spent_ms = int(DL.nSpentTime)
    if ok:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    read_on(start, TIMEOUTS.get(name, 5000))


def wait(name, limit_ms, count=1):
    # Check the replies of the last command: 1 = expected reply received, 0 = not.
    # A reply that takes longer than limit_ms is a failure.
    hits = [i for i, reply in enumerate(replies) if matches(reply, RX[name])]
    first = hits[0] if hits else 0
    if len(hits) < count or (not after_message and not DL.Check_RXResponse(first, RX[name], False)):
        DL.SetWindowText("Orange", "[" + name + "] not received")
        return 0
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        if after_message:
            DL.SetWindowText("Black", "A display message (61-01) came first, the time includes the NGAT time for it: run the script again")
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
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


def PrintMyResult(result):
    if result:
        log("Result = PASSED")
    else:
        fail("Result = FAILED")


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def matches(reply, pattern):
    return pattern in reply


POLL_2C02_LIMIT_MS = 131
result = 1
TIMEOUTS = {
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": 2000,
    "Step 2. Poll for token": 1000,
    "Step 3. GetVersion 1": 1000,
    "Step 4. GetVersion 2": 1000,
    "Step 5. GetVersion 3": 1000,
    "Step 6. Select default AID": 1000,
    "Step 7. Auth 1 Get RandA": 1000,
    "Step 8. Authenticate": 1000,
    "Step 9. Select APP 000000": 1000,
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": 1000,
    "Step 11. Select APP 000111": 1000,
    "Step 12. Create a Plain Text with ID 01, size 100000": 1000,
    "Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": 1000,
    "Step 14. Read file 01, no offset , no size": 1000,
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": 10000,
}

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT005")
drain()

if result:
    log("--- PassThrough Start")
    send(">>>>> Set PT mode ON >>>>>>>>>>>>>>>")
    result = wait("pt resp", 2000)
DL.ShowMessageBox("", "Place Mifare DESFire EV1 2K card on reader and then click OK", 0)
drain()

if result:
    log("--- Poll for token")
    send("Step 2. Poll for token")
    result = wait("poll token resp (NEO2)", POLL_2C02_LIMIT_MS)

    if not result:
        log("=> FAIL! check RX or RX respond time...")

if result:
    log("--- GetVersion 1")
    send("Step 3. GetVersion 1")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- GetVersion 2")
    send("Step 4. GetVersion 2")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- GetVersion 3")
    send("Step 5. GetVersion 3")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Select default AID")
    send("Step 6. Select default AID")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Auth 1 Get RandA")
    send("Step 7. Auth 1 Get RandA")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Authenticate")
    send("Step 8. Authenticate")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Select APP 000000")
    send("Step 9. Select APP 000000")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Create App 000111 with KeySetting 0F and 01 Key")
    send("Step 10. Create App 000111 with KeySetting 0F and 01 Key")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Select APP 000111")
    send("Step 11. Select APP 000111")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Create a Plain Text with ID 01, size 100000")
    send("Step 12. Create a Plain Text with ID 01, size 100000")
    result = wait("2c cmd 00 resp", 25)

if result:
    log("--- Write Data  AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD")
    send("Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD")
    result = wait("write data resp", 25)

if result:
    log("--- Read file 01, no offset , no size")
    send("Step 14. Read file 01, no offset , no size")
    result = wait("read data resp", 25)

if result:
    log("--- PassThrough Stop")
    send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
    result = wait("pt resp", 10000)
else:
    log("--- PassThrough Stop")
    send(">>>>> Set PT mode OFF >>>>>>>>>>>>>>>")
    pause(500)
PrintMyResult(result)
summary()
