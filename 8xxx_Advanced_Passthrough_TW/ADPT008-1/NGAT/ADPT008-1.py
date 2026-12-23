# ADPT008-1: converted from ADPT008-1.pts
# The commands and their timeouts are in ADPT008-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in ADPT008-1.txt
TIDS = {
    "02-01": "02-01",
    "02-40": "02-40",
    "CLT 02-01": "CLT 02-01",
    "CLT 02-40": "CLT 02-40",
    "02-40 (w/ FFEE08)": "02-40 (w/ FFEE08)",
    "05-01": "05-01",
    "jiliang0240": "jiliang0240",
    "jiliang0201": "jiliang0201",
    "PT on": "PT on",
    "Poll for token": "Poll for token",
    "2c-03  AID (virtual card)": "2c-03 AID (virtual card)",
    "2c-03 (physical card)": "2c-03 (physical card)",
    "2c-03 GetVersion 1": "2c-03 GetVersion 1",
    "PT off": "PT off",
    "2c-07 Read Block #2": "2c-07 Read Block #2",
    "2c-08 Write Block #2": "2c-08 Write Block #2",
    "2c-02 w/ ECP1.0 (VAS only)": "2c-02 w/ ECP1.0 (VAS only)",
    "2c-02 w/ ECP1.0 VAS & PAY": "2c-02 w/ ECP1.0 VAS & PAY",
    "2c-02 w/ ECP1.0 VAS or PAY": "2c-02 w/ ECP1.0 VAS or PAY",
    "2c-02 w/ ECP2.0 (VAS only)": "2c-02 w/ ECP2.0 (VAS only)",
    "2c-02 w/ ECP2.0 VAS & PAY": "2c-02 w/ ECP2.0 VAS & PAY",
    "2c-02 w/ ECP2.0 VAS or PAY": "2c-02 w/ ECP2.0 VAS or PAY",
    "2c-02 w/ Contactless Interface only (all enabled)": "2c-02 w/ Contactless Interface only (all enabled)",
    "2c-02 w/ ECP2.0 w/o DFED57": "2c-02 w/ ECP2.0 w/o DFED57",
    "2c-02 w/ incorrect length of tag FFEE06": "2c-02 w/ incorrect length of tag FFEE06",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "pt resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 00 1C 9B",
    "poll token resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 ?? ?? 01",
    "2c cmd 00 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00",
    "2c-03  AID (virtual card) resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 16 6F 12 85 10 14 02 0C 11 22 33 44 55 66 77 00 00 61 41 A9 5D 90 00 44 96",
}
# name: (command, timeout in ms), same as in ADPT008-1.txt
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
    "2c-03 AID (virtual card)": ("2C 03 00 A4 04 00 10 A0 00 00 03 96 56 43 41 03 00 30 00 00 00 00 00 00", 3000),
    "2c-03 (physical card)": ("2C 03 00 A4 04 00 07 D2 76 00 00 85 01 00", 5000),
    "2c-03 GetVersion 1": ("2C 03 90 60 00 00 00", 3000),
    "PT off": ("2C 01 00", 3000),
    "2c-07 Read Block #2": ("2C 07 41 02", 5000),
    "2c-08 Write Block #2": ("2C 08 41 02 11 11 11 11", 5000),
    "2c-02 w/ ECP1.0 (VAS only)": ("2C 02 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 01 00 DF 01 01 03", 33000),
    "2c-02 w/ ECP1.0 VAS & PAY": ("2C 02 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 33000),
    "2c-02 w/ ECP1.0 VAS or PAY": ("2C 02 20 00 0F FF EE 06 18 9F 22 02 01 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01", 33000),
    "2c-02 w/ ECP2.0 (VAS only)": ("2C 02 20 00 0F FF EE 06 1A 9F 22 02 02 00 9F 26 04 00 00 00 02 DF ED 57 06 C3 02 00 02 00 01 DF 01 01 03", 33000),
    "2c-02 w/ ECP2.0 VAS & PAY": ("2C 02 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00", 33000),
    "2c-02 w/ ECP2.0 VAS or PAY": ("2C 02 20 00 0F FF EE 06 22 9F 22 02 02 00 9F 26 04 00 00 00 00 9F 2B 05 01 00 00 00 00 DF 01 01 01 DF ED 57 06 C3 02 00 01 01 00", 33000),
    "2c-02 w/ Contactless Interface only (all enabled)": ("2C 02 20 00 0F", 33000),
    "2c-02 w/ ECP2.0 w/o DFED57": ("2C 02 20 00 0F FF EE 06 10 9F 26 04 00 00 00 02 9F 22 02 02 00 DF 01 01 03", 33000),
    "2c-02 w/ incorrect length of tag FFEE06": ("2C 02 20 00 0F FF EE 06 19 9F 22 02 01 00 9F 26 04 00 00 00 01 9F 2B 05 01 00 00 00 00 DF 01 01 01", 33000),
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


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def message(text, title=""):
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global spent_ms, sent_at, quiet_until, pending
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    if not pending:
        clear_replies()
    pending = False
    body, timeout = COMMANDS[TIDS[key]]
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
        DL.SetWindowText("Orange", "[" + key + "] no response")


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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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
cmd = ""
i = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ADPT008-1")

for i in range(1, 7):
    if result:
        if i == 1:
            cmd = "2c-02 w/ ECP1.0 (VAS only)"

        if i == 2:
            cmd = "2c-02 w/ ECP1.0 VAS & PAY"

        if i == 3:
            cmd = "2c-02 w/ ECP1.0 VAS or PAY"

        if i == 4:
            cmd = "2c-02 w/ ECP2.0 (VAS only)"

        if i == 5:
            cmd = "2c-02 w/ ECP2.0 VAS & PAY"

        if i == 6:
            cmd = "2c-02 w/ ECP2.0 VAS or PAY"

        if result:
            log("--- PassThrough Start ///////////////////////////////////////////////////")
            send("PT on")
            result = wait("pt resp", 2000)

        if result:
            message("Place Mifare DESFire virtual card (MIFARE 2GO Client Test App w/ MIFARE 2GO Accenture Card Bundle.json) on reader and then click OK")
            log("--- Poll for token >>> %s" % cmd)
            send(cmd)
            result = wait("poll token resp", 2000)

        if result:
            pause(500)
            log("--- GetVersion 1")
            send("2c-03 GetVersion 1")
            result = wait("2c cmd 00 resp", 3000)
            pause(300)

        if result:
            pause(500)
            log("--- 2c-03  AID (virtual card)")
            send("2c-03  AID (virtual card)")
            result = wait("2c-03  AID (virtual card) resp", 3000)
            pause(300)
            message("Remove the card --> Click OK")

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
