# AC018: converted from AC018.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in AC018.txt)
COMMANDS = {
    "Poll on Demand": "01 01 01",
    "Activate Transaction (02-40)": "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20",
    "Cancel Transaction": "05 01",
}

# Expected replies
RX = {
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "Cancel Transaction Response": "56 69 56 4F 74 65 63 68 32 00 05 00 00 00 D8 A2",
}

replies = []         # replies of the last command
wait_from = 0        # start time of the next wait(), in ms
watch = Stopwatch.StartNew()


def poll(ms):
    # Read a frame that arrives without a new command, "" = nothing
    try:
        reply = str(DL.GetResponse(ms) or "")
    except Exception:
        reply = ""
    reply = " ".join(re.findall("..", "".join(reply.upper().split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global wait_from
    for i in range(20):                 # frames that arrived before this command do not count
        if not poll(50):
            break
    del replies[:]
    wait_from = now_ms()
    try:
        ok = DL.SendCommand(name)
    except Exception as e:
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        timeout = 10000
        wait_from = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand("IDG", COMMANDS[name], timeout, 1)
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = watch.Elapsed.TotalMilliseconds - wait_from < timeout
    if ok:
        read_replies()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not.
    # A display message (61-01) can arrive before the reply: keep listening until the Docklight limit.
    global wait_from
    until = wait_from + limit_ms
    while True:
        now = watch.Elapsed.TotalMilliseconds
        if len([r for r in replies if matches(r, RX[name])]) >= count:
            wait_from = max(wait_from, now)
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
        if now >= until:
            break
        reply = poll(max(1, int(min(100, until - now))))
        if reply:
            replies.append(reply)
        else:
            time.sleep(0.01)
    wait_from = until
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


def pause(ms):
    global wait_from
    wait_from = wait_from + ms          # the next wait() starts after this pause
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def matches(reply, pattern):
    return pattern in reply


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: AC018")

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("Poll Response", 10000)

if result:
    log("--- Activate Transaction (02-40)")
    # Test purpose: cancel a transaction that is still running.
    # Docklight sends 02-40, pauses 50 ms and sends 05-01 (the reader is still waiting for a card).
    # A normal NGAT send would block until the reader times out (02-08 after 10 s), and the
    # cancel would then go to an idle reader. So 02-40 is sent with a 50 ms response timeout
    # ("Get Response Failed" is expected here) and 05-01 follows right away.
    body = COMMANDS["Activate Transaction (02-40)"]
    DL.SetWindowText("Blue", "NOTE: no response is expected for 02-40 (reader waits for a card); 05-01 follows after 50 ms")
    t_at = now_ms()
    DL.SendIOCommand("IDG", body, 50, 1)
    left = 50 - (now_ms() - t_at)

    if left > 0:
        pause(left)
    log("--- Cancel Transaction")
    t_cancel = now_ms()
    log("02-40 -> 05-01: %d ms" % int(t_cancel - t_at))
    # SendCommand throws (NullReference) right after a SendIOCommand that got no response,
    # so 05-01 is sent with SendIOCommand too (10 s, as the Docklight wait)
    body_c = COMMANDS["Cancel Transaction"]
    ok_c = DL.SendIOCommand("IDG", body_c, 10000, 1)
    del replies[:]
    read_replies()
    wait_from = t_cancel
    result = wait("Cancel Transaction Response", 10000)

    if result and (t_cancel - t_at) > 5000:
        # the reader times out the 02-40 after 10 s (02-08): only an early cancel tests the purpose
        DL.SetWindowText("Red", "05-01 was sent %d ms after 02-40, the transaction may not be running anymore" % int(t_cancel - t_at))
        result = 0
PrintMyResult(result)
summary()
