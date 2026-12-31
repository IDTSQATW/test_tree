# F8-01: send F8-01 (CTLS ANT Get) and show the RX data in the log
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

COMMAND = "F8 01"
LIMIT_MS = 1500                                  # same as TIMEOUT: in F8-01.txt
HEADER = "56 69 56 4F 74 65 63 68 32 00 "        # "ViVOtech2"

watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def spaced(reply):
    # "5669..." or "56 69 ..." -> "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply or "").upper().split())))


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        return ""
    if "STOPPED" in reply.upper():
        return ""
    return spaced(reply)


def get_reply():
    # Send F8-01 and return its reply, "" = no reply.
    # A display message (61-01) can come before the reply: keep listening.
    for i in range(20):                          # frames that arrived before the command
        if not poll(50):
            break
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand("F8-01")
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (DL.nSpentTime if ok else LIMIT_MS))
    except Exception as e:
        log("SendCommand failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMAND, LIMIT_MS, 1)
        ok = watch.Elapsed.TotalMilliseconds - sent_at < LIMIT_MS
    reply = spaced(DL.Get_RXResponse(0)) if ok else ""
    while not reply.startswith(HEADER + "F8"):
        if watch.Elapsed.TotalMilliseconds - sent_at > LIMIT_MS or DL.bIsStopRun:
            return ""
        reply = poll(100)
        if reply:
            log("RX data: " + reply)
        else:
            time.sleep(0.01)
    return reply


def show(reply):
    # Reply = header (10 bytes), F8, status, length (2 bytes), data, CRC (2 bytes)
    data = reply.split()
    status = data[11]
    length = int(data[12] + data[13], 16)
    complete = len(data) >= 14 + length + 2
    text = "Time   : " + time.strftime("%Y-%m-%d %H:%M:%S") + "\r\n"
    text += "TX     : " + COMMAND + "\r\n"
    text += "Status : " + status + "\r\n"
    text += "Length : %d bytes%s\r\n" % (length, "" if complete else " (RX NOT COMPLETE)")
    text += "Data   : " + " ".join(data[14:14 + length]) + "\r\n"
    text += "RX     : " + reply
    log(text)
    if status != "00":
        fail("Status = " + status + ", expected 00")
    if not complete:
        fail("The RX data is not complete")


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: F8-01")
reply = get_reply()
if len(reply.split()) >= 14:
    show(reply)
elif DL.bIsStopRun:
    fail("Stopped by the user")
else:
    fail("No reply to F8-01")
summary()
