# EGN38: converted from EGN38.pts
# The commands and their timeouts are in EGN38.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "data key in slot 00": "02 00 00",
    "data key in slot 03": "02 00 03",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "tdes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 00 00 00 00 00 00",
    "aes": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 06 01 02 00 00 00 00",
    "KSN 10": "DF EE 12 0A",
    "KSN 12": "DF EE 12 0C",
    "DFEE26 = TDES DUKPT DEK: TDES": "DF EE 26 02 ?? 00",
    "DFEE26 = AES DUKPT DEK: AES-128": "DF EE 26 02 ?? 01",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EGN38.txt
COMMANDS = {
    "C7-A2 TDES DUKPT manage_TDES, data key (KeySlot 3)": ("C7 A2 01 03 00 00 00 00 00 00", 5000),
    "C7-A2 AES DUKPT manage_AES-128, Data key both ways (KeySlot 0)": ("C7 A2 01 00 01 02 00 00 00 00", 5000),
    "C7-A3 (KeySlot 00)": ("C7 A3 01 00", 1000),
    "C7-A3 (KeySlot 03)": ("C7 A3 01 03", 1000),
    "02-40": ("02 40 78 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 4000),
    "C7-A5": ("C7 A5", 5000),
    "C7-A4 Set DEK KeySlot = 00": ("C7 A4 00 01 00", 2000),
    "C7-A4 Set DEK KeySlot = 03": ("C7 A4 00 01 03", 2000),
    "81-0C Retrieve Key Info": ("81 0C", 1000),
    "C7-36 = 03": ("C7 36 03", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
replies = []         # replies of the last command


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
    pattern = RX[name]
    now = watch.Elapsed.TotalMilliseconds
    end = (now if sent_at is None else sent_at) + limit_ms
    if len([r for r in replies if matches(r, pattern)]) >= count:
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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
aescheck = 0
countf = 0
i = 0
keyslot0 = 0
keyslot3 = 0
r = []
tdescheck = 0
r = [0] * 6

def countfail():
    global countf, i
    for i in range(0, 6):
        if not r[i]:
            countf = countf + 1


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EGN38")
log("--- C7-36 = 03 = enable data encyrption")
send("C7-36 = 03")
pause(200)

if result:
    log("--- 81-0C Retrieve Key Info")
    send("81-0C Retrieve Key Info")
    pause(500)
    keyslot0 = wait("data key in slot 00", 1000)
    keyslot3 = wait("data key in slot 03", 1000)

    if keyslot0:
        log("--- C7-A3 (KeySlot 00)")
        send("C7-A3 (KeySlot 00)")
        aescheck = wait("aes", 1000)
        tdescheck = wait("tdes", 1000)

    if keyslot3:
        log("--- C7-A3 (KeySlot 03)")
        send("C7-A3 (KeySlot 03)")
        tdescheck = wait("tdes", 1000)

    if not keyslot0 or not keyslot3:
        result = 0

if result:
    for i in range(1, 4):
        if i != 2:
            if result:
                log("--- C7-A4 Set DEK KeySlot = 00 *** AES DUKPT DEK: AES-128")
                send("C7-A4 Set DEK KeySlot = 00")
                result = wait("C7 00", 2000)
                pause(200)
        elif i == 2:
            if result:
                log("--- C7-A4 Set DEK KeySlot = 03 *** TDES DUKPT DEK: TDES")
                send("C7-A4 Set DEK KeySlot = 03")
                result = wait("C7 00", 2000)
                pause(200)

        if result:
            message("Click OK --> Tap ANY CL card")
            log("--- 02-40")
            send("02-40")
            pause(1000)

            if i != 2:
                result = wait("KSN 12", 4000)

                if result:
                    result = wait("DFEE26 = AES DUKPT DEK: AES-128", 4000)
            elif i == 2:
                result = wait("KSN 10", 4000)

                if result:
                    result = wait("DFEE26 = TDES DUKPT DEK: TDES", 4000)
            pause(500)
else:
    if not tdescheck and (not aescheck):
        log("***** Please load DEK (TDES DUKPT: TDES) in KeySlot 03 & DEK (AES DUKPT: AES-128) in KeySlot 00 to reader first.....")
        log("Use TX cmd: ")
        log("C7-A2 TDES DUKPT manage_TDES, data key (KeySlot 3)")
        log("C7-A2 AES DUKPT manage_AES-128, Data key both ways (KeySlot 0)")

    if not tdescheck and aescheck:
        log("***** Please load DEK (TDES DUKPT: TDES) in KeySlot 03 to reader first.....")
        log("Use TX cmd: ")
        log("C7-A2 TDES DUKPT manage_TDES, data key (KeySlot 3)")

    if tdescheck and (not aescheck):
        log("***** Please load DEK (AES DUKPT: AES-128) in KeySlot 00 to reader first.....")
        log("Use TX cmd: ")
        log("C7-A2 AES DUKPT manage_AES-128, Data key both ways (KeySlot 0)")
log("--- C7-A4 Set DEK KeySlot = 00")
send("C7-A4 Set DEK KeySlot = 00")
pause(200)

if not result:
    fail("Final result = FAILED")
summary()
