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
HEADER = "56 69 56 4F 74 65 63 68 32 00"
after_message = False   # True: a display message (61-01) came before the reply
watch = Stopwatch.StartNew()
# Commands, timeouts and protocols (same as in the .txt file), used if SendCommand fails
COMMANDS = {
    ">>>>> Set PT mode ON >>>>>>>>>>>>>>>": ("2C 01 01", 2000, "IDG"),
    "Step 2. Poll for token": ("2C 02 00 C8", 2000, "IDG"),
    "Step 3. GetVersion 1": ("2C 03 90 60 00 00 00", 2000, "IDG"),
    "Step 4. GetVersion 2": ("2C 03 90 AF 00 00 00", 2000, "IDG"),
    "Step 5. GetVersion 3": ("2C 03 90 AF 00 00 00", 2000, "IDG"),
    "Step 6. Select default AID": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 2000, "IDG"),
    "Step 7. Auth 1 Get RandA": ("2C 03 90 0A 00 00 01 00 00", 2000, "IDG"),
    "Step 8. Authenticate": ("2C 03 90 AF 00 00 10 89 B0 7B 35 A1 B3 F4 7E A3 55 F7 0C 7B CB 81 50 00", 2000, "IDG"),
    "Step 9. Select APP 000000": ("2C 03 90 5A 00 00 03 00 00 00 00", 2000, "IDG"),
    "Step 10. Create App 000111 with KeySetting 0F and 01 Key": ("2C 03 90 CA 00 00 05 00 01 11 0F 01 00", 2000, "IDG"),
    "*** Get List of APP": ("2C 03 90 6A 00 00 00", 5000, "IDG"),
    "Step 11. Select APP 000111": ("2C 03 90 5A 00 00 03 00 01 11 00", 2000, "IDG"),
    "Step 12. Create a Plain Text with ID 01, size 100000": ("2C 03 90 CD 00 00 07 01 00 EE EE 10 00 00 00", 2000, "IDG"),
    "*** Get File ID.": ("2C 03 90 6F 00 00 00", 5000, "IDG"),
    "Step 13. Write Data AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD": ("2C 03 90 3D 00 00 17 01 00 00 00 10 00 00 AA AA BB BB CC CC DD DD AA AA BB BB CC CC DD DD 00", 2000, "IDG"),
    "Step 14. Read file 01, no offset , no size": ("2C 03 90 BD 00 00 07 01 00 00 00 00 00 00 00", 2000, "IDG"),
    "End of Transaction(Select Application(0x5A))": ("2C 03 90 5A 00 00 03 00 00 00 00", 5000, "IDG"),
    "2C-FB": ("2C FB 05", 5000, "IDG"),
    ">>>>> Set PT mode OFF >>>>>>>>>>>>>>>": ("2C 01 00", 10000, "IDG"),
    "2C-0D w/ A8 = DESELECT": ("2C 0D A8", 2000, "IDG"),
}


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    drain()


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


def send_command(tid):
    # Returns (True if there is a reply, start time)
    start = watch.Elapsed.TotalMilliseconds
    try:
        return DL.SendCommand(tid), start
    except Exception as e:
        # SendCommand can throw after frames were read with GetResponse: send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + tid + ") failed (" + str(e) + "), sent with SendIOCommand")
        body, timeout_ms, protocol = COMMANDS[tid]
        start = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, timeout_ms, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        return watch.Elapsed.TotalMilliseconds - start < timeout_ms, start


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms
    del replies[:]
    ok, start = send_command(tid)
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
    read_on(start, COMMANDS[tid][1])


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
    if len(hits) >= count and (after_message or DL.Check_RXResponse(first, pattern, False)):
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
drain()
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
