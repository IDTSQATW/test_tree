# CR070-TDES: converted from CR070-TDES.pts
# The commands and their timeouts are in CR070-TDES.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "60-xx 63 status": "56 69 56 4F 74 65 63 68 32 00 60 63 00 00 FF 0E",
    "60-10 00 11 wl1": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C8 DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 81 83 02 7D 00 80 1F 44 28 00 A3 00 25 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 23 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F 36 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 03",
    "60-10 00 11 wl0": "56 69 56 4F 74 65 63 68 32 00 60 00 ?? ?? C8 DF EE 25 02 00 07 57 00 5A 00 5F 34 00 5F 20 00 5F 24 00 9F 20 00 5F 25 00 5F 2D 00 50 00 4F 00 84 00 DF EE 23 82 01 25 02 1F 01 80 1F 44 28 00 A3 9B 25 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A C7 27 B0 60 AB FC 2B 62 30 63 56 C5 42 DD 51 19 76 F9 C4 A7 F5 33 DF 57 A0 51 6A B8 84 A0 DB A1 D9 A7 07 69 F7 9E B1 F3 B5 6E 36 8A 7B BA D9 6A 14 54 E5 AA D2 82 F8 83 48 1D 2B 27 8E 17 D8 3B 40 A4 11 38 6D B4 E6 F4 CE 1B DC 33 AA 1A DD A5 4D E7 DC EB EE 91 F1 84 EB A7 BE A3 B1 96 55 B0 10 20 AB 0F 25 79 50 0F 4B B6 47 A0 3F 00 90 41 61 4C FA 02 7A 39 19 C9 14 7F 29 F4 7A E4 8F 76 51 A0 94 9A 36 29 DF 8B 00 74 C6 C1 9B AE 3A C0 F6 7D DB 56 83 A2 89 22 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "USE MAGSTRIPE": "56 69 56 4F 74 65 63 68 32 00 61 01 00 10 03 00 00 02 00 45 4E 03 00 81 13 1C 02 00 00 00 23 0F",
    "9f39": "9F 39 01 80",
    "df30": "FF EE 01 ?? DF 30 01 0C",
    "dfee26": "DF EE 26 01 C8",
    "dfef4c-4d wl1": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 27 3B 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 3F",
    "dfef4c-4d wl0": "DF EF 4C 06 00 27 00 00 00 00 DF EF 4D 28 CE 1B DC 33 AA 1A DD A5 4D E7 DC EB EE 91 F1 84 EB A7 BE A3 B1 96 55 B0 10 20 AB 0F 25 79 50 0F 81 7F 41 4F 19 AF 61 4E",
    "91 00": "56 69 56 4F 74 65 63 68 32 00 91 00 00 00 D4 CC",
    "C7-A2 resp": "56 69 56 4F 74 65 63 68 32 00 2C 00 00 32 30 30 02 01 01 31 2B 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D",
    "C7 0A": "56 69 56 4F 74 65 63 68 32 00 2C 0A 00 00",
}
YES = 6
NO = 7
# name: (command, timeout in ms), same as in CR070-TDES.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "05-01 Cancel transaction": ("05 01", 5000),
    "60-10 fallback": ("60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 10000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "91-10 Set MSR White List (Discover PAN 0~0125)": ("91 10 32 00 30 30 02 01 01 31 2B 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 00 00", 2000),
    "C7-A2 Retrieve Get MSR Whitelist": ("2C 51", 2000),
    "Clear MSR White List": ("91 11", 2000),
    "Set whitelist ~ 4761739001010020": ("91 10 32 00 30 30 02 01 01 31 2B 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 02 D6 95 6E 02 04 00 00 00 00 30 0C 02 04 02 D6 95 6E 02 04 00 0F 69 64 00 00", 5000),
}
sent_at = None          # start of a send() that got no reply
quiet_until = 0
pending = False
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
    global sent_at
    left = quiet_until - watch.Elapsed.TotalMilliseconds
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    sent_at = None                      # the operator did something: listen the full time again


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
r1 = 0
r2 = 0
r3 = 0
r4 = 0
r5 = 0
readercheck = 0
whitelist = 0

def precondition():
    global result
    log("Erase All Keys...")
    send("Erase All Keys")
    result = wait("erase key ok", 2000)
    pause(500)

    if result:
        log("Set DUKPT Key Encryption Type...")
        send("0-use TDES to encrypt (C7-32)")
        result = wait("set dukpt type", 2000)
        pause(500)

        if result:
            log("Get DUKPT Key Encryption Type...")
            send("Get account DUKPT encryption type (C7-33)")
            result = wait("get dukpt type", 2000)
            pause(500)

            if result:
                log("OK!")
            else:
                log("Get DUKPT Key Encryption Type: FAIL!")
        else:
            log("Set DUKPT Key Encryption Type: FAIL!")
    else:
        log("Erase All Keys: FAIL!")


def loadkey_D():
    global result
    log("Loading DUKPT key...")
    send("Load Plaintext KPK Component (the 1st)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext KPK Component (the last)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load KPK")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Load DUKPT key (key index 5)")
                result = wait("dukpt ok", 2000)
                pause(500)

                if result:
                    log("OK!")
                else:
                    log("Load DUKPT key (key index 5): FAIL!")
            else:
                log("Load KPK: FAIL!")
        else:
            log("Load Plaintext KPK Component (the last): FAIL!")
    else:
        log("Load Plaintext KPK Component (the 1st): FAIL!")


def msrtest():
    global r1, r2, r3, r4, r5, result
    if result:
        log("--- 60-10 Contact Start Transaction (support FallBack)")
        send("60-10 fallback")
        result = wait("60-xx 63 status", 10000)

        if result:
            message("Click OK --> Insert card but can not be powered on ICC (fallback to MSR)")
            result = wait("USE MAGSTRIPE", 10000)

            if result:
                message("Remove card, click OK, swipe Discover (PAN=xxxx....0125)")

                if whitelist == 1:
                    r1 = wait("60-10 00 11 wl1", 10000)

                if not whitelist:
                    r1 = wait("60-10 00 11 wl0", 10000)
                r2 = wait("9f39", 2000)
                r3 = wait("df30", 2000)
                r4 = wait("dfee26", 2000)

                if whitelist == 1:
                    r5 = wait("dfef4c-4d wl1", 2000)

                if not whitelist:
                    r5 = wait("dfef4c-4d wl0", 2000)

                if not r1 or not r2 or (not r3) or (not r4) or (not r5):
                    result = 0
                pause(1000)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR070-TDES")
readercheck = yes_no("Does reader support MSR White List?")

if readercheck == YES:
    precondition()

    if result:
        loadkey_D()

    if result:
        log("--- Data Encryption: Enable")
        send("Data Encryption Enable (C7-36)")
        result = wait("enc on", 2000)

    if result:
        log("--- 91-10 Set MSR White List (Discover PAN 0~0125)")
        send("91-10 Set MSR White List (Discover PAN 0~0125)")
        result = wait("91 00", 2000)

    if result:
        log("--- C7-A2 Retrieve Get MSR Whitelist")
        send("C7-A2 Retrieve Get MSR Whitelist")
        result = wait("C7-A2 resp", 2000)

    if result:
        whitelist = 1
    msrtest()

    if result:
        log("--- Clear MSR White List")
        send("Clear MSR White List")
        result = wait("91 00", 2000)

    if result:
        log("--- C7-A2 Retrieve Get MSR Whitelist")
        send("C7-A2 Retrieve Get MSR Whitelist")
        result = wait("C7 0A", 2000)

    if result:
        whitelist = 0
    msrtest()

    if not result:
        send("05-01 Cancel transaction")
        pause(2000)
else:
    log("The reader did not support White List, Skip this case.")

if not result:
    fail("Final result = FAILED")
summary()
