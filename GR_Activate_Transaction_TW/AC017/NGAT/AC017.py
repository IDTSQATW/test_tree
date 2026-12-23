# AC017: converted from AC017.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Time Out Response": "56 69 56 4F 74 65 63 68 32 00 02 08 00 00 20 2E",
}

replies = []         # replies of the last command
sent_at = None       # time of the last send()
watch = Stopwatch.StartNew()


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at
    del replies[:]
    sent_at = now_ms()
    ok = DL.SendCommand(name)
    if ok:
        read_replies()
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. The reader may send other frames first (e.g. 61-01),
    # so keep reading until limit_ms after the send.
    hits = len([r for r in replies if matches(r, RX[name])])
    while hits < count and now_ms() < sent_at + limit_ms:
        try:
            reply = DL.GetResponse()
        except Exception:
            reply = ""
        if reply:
            replies.append(spaced(reply))
            if matches(replies[-1], RX[name]):
                hits += 1
        else:
            time.sleep(0.05)
    if hits >= count:
        DL.SetWindowText("Green", "[" + name + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + name + "] not received")
    return 0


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def matches(reply, pattern):
    return pattern in reply


#  02-01 with reader timeout 0A (10 s): no card is presented, the reader must answer 02-08 (time out)
# =====================================================================
result = 1
prompt2 = ""

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC017")

try:
    if result:
        log("--- Poll on Demand")
        send("Poll on Demand")
        result = wait("Poll Response", 10000)

    if result:
        prompt2 = "%sWait 10 seconds for a time out response" % prompt2
        DL.ShowMessageBox("Advanced PassThrough", prompt2, 0)
        result = 1

    if result:
        log("--- Activate Transaction")
        # the 02-08 reply comes after about 10-11 s (Docklight log: 11.1 s);
        # TIMEOUT 14000 in AC017.txt, and wait() keeps reading GetResponse up to 14 s after the send
        send("Activate Transaction")
        result = wait("Time Out Response", 14000)
    PrintMyResult(result)
    log("---------- END OF TEST ----------")
except Exception as e:
    fail("Script error: %s" % str(e))
    result = 0
summary()
