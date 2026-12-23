# ST100: 05-01 must cancel 02-01 / 02-40 with FFEE08 (SmartTap): 05 00 is received, 02 08 is not.
# Converted from ST100.pts. Commands and timeouts are in ST100.txt (TID:...).

import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02 08": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00",
    "05 00": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00",
}

# Data of 02-01 and 02-40
TRANSACTION = "05 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00"

replies = []         # replies of the last command
watch = Stopwatch.StartNew()


def send(name, command, timeout_ms):
    # Send a command of the .txt file by its name (TID:...) and keep the replies.
    # command and timeout_ms are only used when NGAT cannot run the name.
    del replies[:]
    try:
        answered = DL.SendCommand(name)
    except Exception as e:
        DL.SetWindowText("Orange", "SendCommand(%s) failed (%s): command sent directly" % (name, e))
        answered = send_direct(command, timeout_ms)
    if answered:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def send_direct(command, timeout_ms):
    # Send a command without the .txt file. True = answered in time.
    # Without an answer NGAT still holds the previous replies: do not read them.
    start = now_ms()
    DL.SendIOCommand("IDG", command, timeout_ms, 1)
    return now_ms() - start < timeout_ms


def read_replies():
    for i in range(10):
        reply = spaced(DL.Get_RXResponse(i))
        if not reply:
            break
        replies.append(reply)


def wait(name):
    # Check the replies of the last command: 1 = expected reply received, 0 = not
    hits = [i for i, reply in enumerate(replies) if RX[name] in reply]
    if hits and DL.Check_RXResponse(hits[0], RX[name], False):
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


def cancel_test(name, command):
    # Start a transaction and cancel it with 05-01 after 500 ms. 1 = cancelled, 0 = not.
    # The reader does not answer the first command (it waits for a card), so both commands are sent
    # directly: DL.SendCommand would wait for the TIMEOUT of the .txt file and 05-01 would be late.
    DL.SetWindowText("Blue", "TX " + name + " (no reply expected, 05-01 follows after 500 ms)")
    send_direct(command, 500)
    del replies[:]
    if send_direct("05 01", 3000):
        read_replies()
    received = " ".join(replies)
    cancelled = RX["05 00"] in received
    if cancelled:
        DL.SetWindowText("Green", "[05 00] received")
    else:
        DL.SetWindowText("Orange", "[05 00] not received")

    # 02 08 must not come: it would mean that the transaction was not cancelled
    end = now_ms() + 7000
    while RX["02 08"] not in received and now_ms() < end:
        frame = listen(200)
        if frame:
            received = frame
        else:
            pause(10)
    if RX["02 08"] in received:
        DL.SetWindowText("Red", "[02 08] received: the transaction was not cancelled")
        return 0
    DL.SetWindowText("Green", "[02 08] not received within 7000 ms (expected)")
    return 1 if cancelled else 0


def listen(*ms):
    # Read a frame that arrives without a new command. "" = nothing received
    try:
        return spaced(DL.GetResponse(*ms))
    except Exception:
        return ""


def spaced(frame):
    # "5669..." or "56 69 ..." => "56 69 ..."
    frame = "".join(str(frame or "").upper().split())
    return " ".join(frame[i:i + 2] for i in range(0, len(frame), 2))


def log(text):
    DL.SetWindowText("Black", text)


def pause(ms):
    time.sleep(ms / 1000.0)


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


def yes(question):
    # Message box: OK = Yes, Cancel = No
    return DL.ShowMessageBox("", question, 0) == 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST100")
reader_type = ask_reader_type()
log("readerType = " + reader_type)
sred = yes("Is this SRED project? (or Enc ON)")
result = 1

if not sred and reader_type != "NEO2":
    log("--- 04-F0")
    send("04-F0", "04 F0", 15000)
    result = wait("04-00 resp 00")
    pause(15000)

if result:
    log("--- Poll on demand")
    send("poll on demand", "01 01 01", 3000)
    result = wait("01-01 resp 00")

if result:
    log("--- Burst mode off")
    if reader_type == "NEO2":
        send("burst mode off (NEO2)", "04 00 DF EE 7E 01 00", 3000)
    else:
        send("burst mode off", "04 00 FF F7 01 00", 3000)
    result = wait("04-00 resp 00")

if result and not sred:
    log("--- cmd 02-01 w/ FFEE08")
    result = cancel_test("02-01 w/ FFEE08", "02 01 " + TRANSACTION)
    pause(500)

if result:
    log("--- cmd 02-40 w/ FFEE08")
    result = cancel_test("02-40 w/ FFEE08", "02 40 " + TRANSACTION)
    pause(500)

# ---------------- RESULT ----------------
if not result:
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** Final result = FAILED")

if DL.fails + DL.warnings > 0:
    DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
else:
    DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")
