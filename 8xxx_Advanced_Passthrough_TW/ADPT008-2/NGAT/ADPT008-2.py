# ADPT008-2: converted from ADPT008-2.pts
# The commands and their timeouts are in ADPT008-2.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c 05": "56 69 56 4F 74 65 63 68 32 00 2C 05 00 00",
}
# name: (command, timeout in ms), same as in ADPT008-2.txt
COMMANDS = {
    "02-01": ("02 01 0A 9C 01 00", 5000),
    "02-40": ("02 40 0A 9C 01 00", 5000),
    "CLT 02-01": ("02 01 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "CLT 02-40": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 15 00", 5000),
    "02-40 (w/ FFEE08)": ("02 40 1E 9C 01 00 9F 02 06 00 00 00 00 00 01 9F 03 06 00 00 00 00 00 00 DF EF 7A 01 01 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000),
    "05-01": ("05 01", 5000),
    "jiliang0240": ("02 40 05 9C 01 00 9F 02 06 00 00 00 00 10 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000),
    "jiliang0201": ("02 01 05 9C 01 00 9F 02 06 00 00 00 00 10 00 DF EC 20 16 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000),
    "PT on": ("2C 01 01", 2000),
    "Poll for token": ("2C 02 0F 00", 16000),
    "2c-03 AID (virtual card)": ("2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 5000),
    "2c-03 (physical card)": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 5000),
    "2c-03 GetVersion 1": ("2C 03 90 60 00 00 00", 5000),
    "PT off": ("2C 01 00", 3000),
    "2c-07 Read Block #2": ("2C 07 41 02", 5000),
    "2c-08 Write Block #2": ("2C 08 41 02 11 11 11 11", 5000),
    "2c-02 w/ ECP1.0 (VAS only)": ("2C 02 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 01 00 DF 01 01 03", 33000),
    "2c-02 w/ ECP1.0 VAS & PAY": ("2C 02 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 33000),
    "2c-02 w/ ECP1.0 VAS or PAY": ("2C 02 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 33000),
    "2c-02 w/ ECP2.0 (VAS only)": ("2C 02 20 00 0F FF EE 06 1A 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF 01 01 03 01 01", 33000),
    "2c-02 w/ ECP2.0 VAS & PAY": ("2C 02 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00", 33000),
    "2c-02 w/ ECP2.0 VAS or PAY": ("2C 02 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00", 33000),
    "2c-02 w/ Contactless Interface = 0F (NA)": ("2C 02 20 00 0F", 33000),
    "2c-02 w/ ECP2.0 w/o DFED57": ("2C 02 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 02 00 DF 01 01 03", 33000),
    "2c-02 w/ incorrect length of tag FFEE06": ("2C 02 20 00 0F FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 33000),
    "2c-02 w/ Contactless Interface = 07": ("2C 02 20 00 07", 33000),
    "2c-02 w/ Contactless Interface = 04": ("2C 02 20 00 04", 33000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
check_point = []


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = " ".join(str(reply).upper().split()) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that arrived before this command do not count any more
    for i in range(20):
        if not poll(50):
            break
    del replies[:]


def send(tid):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[tid]
    timeout = min(timeout, 20000)       # a very long SendIOCommand can hang
    sent_at = watch.Elapsed.TotalMilliseconds
    DL.SendIOCommand("IDG", body, timeout, 1)
    spent_ms = watch.Elapsed.TotalMilliseconds - sent_at
    got = []
    if spent_ms < timeout:              # else: no reply, the RX slots still hold the previous one
        for i in range(10):
            try:
                reply = DL.Get_RXResponse(i)
            except Exception:
                break
            if reply is None or str(reply).strip() == "":
                break
            got.append(" ".join(str(reply).upper().split()))
    replies.extend(got)
    if got:
        sent_at = None
    else:
        quiet_until = watch.Elapsed.TotalMilliseconds + 3000
        DL.SetWindowText("Orange", "[" + tid + "] no response")


def send_nowait(tid):
    # Send a command that gets no reply yet (the reader waits for a card)
    global sent_at, quiet_until, pending
    clear_replies()
    DL.SetWindowText("Blue", "NOTE: no response is expected yet for [" + tid + "]")
    DL.SendIOCommand("IDG", COMMANDS[tid][0], 50, 1)
    sent_at = None
    quiet_until = watch.Elapsed.TotalMilliseconds + 500
    pending = True


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    # a run of optional bytes is written as {0,n}: single optional groups make a failed search extremely slow
    import re
    from itertools import groupby
    rx = ""
    for byte, run in groupby(pattern.split()):
        n = len(list(run))
        if byte == "??":
            rx += "(?:[0-9A-F]{2} ?){%d}" % n
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?){0,%d}" % n
        else:
            rx += (byte + " ?") * n
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. Checks the replies since the last send(), then listens up to limit_ms.
    # A reply of the command itself that takes longer than limit_ms is a failure.
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
        if spent_ms > limit_ms:
            DL.SetWindowText("Red", "[" + name + "] received in %d ms, limit %d ms => too slow" % (int(spent_ms), int(limit_ms)))
            return 0
        DL.SetWindowText("Green", "[" + name + "] received in %d ms (limit %d ms)" % (int(spent_ms), int(limit_ms)))
        return 1
    while watch.Elapsed.TotalMilliseconds < end:
        reply = poll(100)
        if not reply:
            time.sleep(0.01)
            continue
        replies.append(reply)
        if len([r for r in replies if matches(r, pattern)]) >= count:
            DL.SetWindowText("Green", "[" + name + "] received")
            return 1
    DL.SetWindowText("Orange", "[" + name + "] not received (limit %d ms)" % int(limit_ms))
    return 0


def PrintMyResult(result):
    check_point.append(result)
    if result:
        log("Result = PASSED (check point %d)" % len(check_point))
    else:
        fail("Result = FAILED (check point %d)" % len(check_point))


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT008-2")

if result:
    log("--- PassThrough Start")
    send("PT on")
    result = wait("pt resp", 2000)

if result:
    log("--- 2c-02 w/ Contactless Interface = 0F (NA)")
    send("2c-02 w/ Contactless Interface = 0F (NA)")
    result = wait("2c 05", 2000)

if result:
    pause(500)
    log("--- 2c-02 w/ ECP2.0 w/o DFED57")
    send("2c-02 w/ ECP2.0 w/o DFED57")
    result = wait("2c 05", 3000)
    pause(300)

if result:
    pause(500)
    log("--- 2c-02 w/ incorrect length of tag FFEE06")
    send("2c-02 w/ incorrect length of tag FFEE06")
    result = wait("2c 05", 3000)
    pause(300)

if result:
    log("--- 2c-02 w/ Contactless Interface = 07")
    send_nowait("2c-02 w/ Contactless Interface = 07")
    message("Tap Mifare DESFire card --> Click OK")
    result = wait("2c cmd 00 resp", 2000)

if result:
    pause(500)
    log("--- PassThrough Stop")
    send("PT off")
    result = wait("pt resp", 3000)
else:
    log("--- PassThrough Stop")
    send("PT off")
    pause(1000)
PrintMyResult(result)
summary()
