# EDMT04-1: converted from EDMT04-1.pts
# The commands and their timeouts are in EDMT04-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDMT04-1.txt
TIDS = {
    "Erase All Keys": "Erase All Keys",
    "Load Plaintext KPK Component (the 1st)": "Load Plaintext KPK Component (the 1st)",
    "Load Plaintext KPK Component (the last)": "Load Plaintext KPK Component (the last)",
    "Load KPK": "Load KPK",
    "Load DUKPT key (key index 5)": "Load DUKPT key (key index 5)",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "02-40": "02-40",
    "0-use TDES to encrypt (C7-32)": "0-use TDES to encrypt (C7-32)",
    "1-use AES to encrypt (C7-32)": "1-use AES to encrypt (C7-32)",
    "Get account DUKPT encryption type (C7-33)": "Get account DUKPT encryption type (C7-33)",
    "Data Encryption Enable (C7-36)": "Data Encryption Enable (C7-36)",
    "Data Encryption disable  (C7-36)": "Data Encryption disable (C7-36)",
    "04-00-----DFEF4B 1": "04-00-----DFEF4B 1",
    "04-00-----DFEF4B 2": "04-00-----DFEF4B 2",
    "04-00-----DFEF4B 3": "04-00-----DFEF4B 3",
    "04-00-----DFEF4B 4": "04-00-----DFEF4B 4",
    "04-00-----DFEF4B 5": "04-00-----DFEF4B 5",
    "04-00-----DFEF4B 6": "04-00-----DFEF4B 6",
    "04-00-----DFEF4B 7": "04-00-----DFEF4B 7",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00 AC 7F",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ACT response - iso4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? C8 DF EE 25 02 00 11 DF EE 23 82 01 35 02 2F 01 80 1F 4D 27 00 83 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3D 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 27 C4 20 64 EA 81 19 7A FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 89 25 0C D0 4A 03 E4 2C BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Tag 9F39": "9F 39 01 90",
    "Tag FFEE01": "FF EE 01 ?? DF 30 01 0C",
    "Tag DFEE26": "DF EE 26 01 C8",
    "DFEF4C 1": "DF EF 4C 06 4C 00 00 10 00 00",
    "DFEF4D 1": "DF EF 4D 60 DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 2A 89 3B 50 57 59 0E 96 84 92 9E 9F DD D9 BC A0 B3 E7 FB CE C9 F7 FE C9",
    "DFEF4C 2": "DF EF 4C 06 00 26 00 10 00 00",
    "DFEF4D 2": "DF EF 4D 38 FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 04 12 C6 C6 3E CA 0E 87 2F EB 08 32 31 89 F6 58 DD 10 D7 04 E7 2E FA E3",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 10 00 00",
    "DFEF4D 3": "DF EF 4D 10 6E C9 E1 F6 C1 57 DC 8F 6B 35 97 7F 94 34 F5 00",
    "DFEF4C 4": "DF EF 4C 06 4C 26 00 10 00 00",
    "DFEF4D 4": "DF EF 4D 88 DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 EF 42 CE E6 58 9B F4 41 4E 38 38 8F 22 75 65 4F B5 1F 13 F1 45 CA B0 C2 A8 06 26 52 45 1B BC 9F 51 7A 63 DC 83 45 34 04 22 4C 3A 48 B8 9C CE BB 1E BE 5E 89 0E 14 7A 44 E6 7A DF 93 F4 67 C8 98",
    "DFEF4C 5": "DF EF 4C 06 4C 00 00 10 00 00",
    "DFEF4D 5": "DF EF 4D 60 DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 2A 89 3B 50 57 59 0E 96 84 92 9E 9F DD D9 BC A0 B3 E7 FB CE C9 F7 FE C9",
    "DFEF4C 6": "DF EF 4C 06 00 26 00 10 00 00",
    "DFEF4D 6": "DF EF 4D 38 FC BB A4 7C FC 22 D8 2C 80 ED D4 1E 2C 4D DF B5 D9 A5 18 39 AC 9B 27 02 AA 76 41 75 77 9D D0 C0 04 12 C6 C6 3E CA 0E 87 2F EB 08 32 31 89 F6 58 DD 10 D7 04 E7 2E FA E3",
    "DFEF4C 7": "DF EF 4C 06 4C 26 00 10 00 00",
    "DFEF4D 7": "DF EF 4D 88 DE 04 D2 DB BB F9 AA 18 EC 56 B9 DC 8C 3F 27 5F 5A B2 91 41 41 38 04 5F EE 1E 72 01 5B 35 30 E2 EC 75 97 64 E5 62 F9 BA 6E D0 3C 7D 7C 59 11 A0 7A 63 77 FB D6 DA DB A2 9B 3B A6 15 7A B2 92 09 4B 62 8C 26 8E A3 55 92 EF 42 CE E6 58 9B F4 41 4E 38 38 8F 22 75 65 4F B5 1F 13 F1 45 CA B0 C2 A8 06 26 52 45 1B BC 9F 51 7A 63 DC 83 45 34 04 22 4C 3A 48 B8 9C CE BB 1E BE 5E 89 0E 14 7A 44 E6 7A DF 93 F4 67 C8 98",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EDMT04-1.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 5000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "Data Encryption disable (C7-36)": ("C7 36 00", 5000),
    "04-00-----DFEF4B 1": ("04 00 DF EF 4B 03 64 00 00", 5000),
    "04-00-----DFEF4B 2": ("04 00 DF EF 4B 03 52 00 00", 5000),
    "04-00-----DFEF4B 3": ("04 00 DF EF 4B 03 49 00 00", 5000),
    "04-00-----DFEF4B 4": ("04 00 DF EF 4B 03 76 00 00", 5000),
    "04-00-----DFEF4B 5": ("04 00 DF EF 4B 03 6D 00 00", 5000),
    "04-00-----DFEF4B 6": ("04 00 DF EF 4B 03 5B 00 00", 5000),
    "04-00-----DFEF4B 7": ("04 00 DF EF 4B 03 7F 00 00", 5000),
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
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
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
countf = 0
i = 0
j = 0
r = []
r = [0] * 16

def countfail():
    global countf, j
    for j in range(0, 5):
        if not r[j]:
            countf = countf + 1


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


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDMT04-1")

if result:
    log("--- Poll on Demand")
    send("Poll On Demand")
    result = wait("Poll Response", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    log("--- Burst mode Off")
    send("burst mode off")
    result = wait("burst off", 2000)
    pause(500)
else:
    countf = countf + 1

if result:
    for i in range(1, 8):
        precondition()

        if result:
            loadkey_D()

        if result:
            log("--- Data Encryption: Enable")
            send("Data Encryption Enable (C7-36)")
            result = wait("enc on", 2000)
        else:
            countf = countf + 1

        if i == 1:
            log("--- 04-00-----DFEF4B = 64 T1+T1 Sentinel+PAN")

        if i == 2:
            log("--- 04-00-----DFEF4B = 52 T2+T2 Sentinel+PAN")

        if i == 3:
            log("--- 04-00-----DFEF4B = 49 T3+T3 Sentinel+PAN")

        if i == 4:
            log("--- 04-00-----DFEF4B = 76 T1+T2+T1 Sentinel+T2 Sentinel+PAN")

        if i == 5:
            log("--- 04-00-----DFEF4B = 6D T1+T3+T1 Sentinel+T3 Sentinel+PAN")

        if i == 6:
            log("--- 04-00-----DFEF4B = 5B T2+T3+T2 Sentinel+T3 Sentinel+PAN")

        if i == 7:
            log("--- 04-00-----DFEF4B = 7F T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel+PAN")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 10000)
        message("Click OK and then Swipe ISO4909")
        log("--- 02-40 Activate Transaction")
        send("02-40")
        result = wait("ACT response - iso4909", 10000)

        if not result:
            log("ACT response...FAIL!")

        if result:
            r[0] = wait("Tag 9F39", 1000)

            if not r[0]:
                log("Tag 9F39...FAIL!")
            r[1] = wait("Tag FFEE01", 1000)

            if not r[1]:
                log("Tag FFEE01...FAIL!")
            r[2] = wait("Tag DFEE26", 1000)

            if not r[2]:
                log("Tag DFEE26...FAIL!")
            r[3] = wait("DFEF4C %s" % i, 1000)

            if not r[3]:
                log("DFEF4C...FAIL!")
            r[4] = wait("DFEF4D %s" % i, 1000)

            if not r[4]:
                log("DFEF4D...FAIL!")
            countfail()
        else:
            countf = countf + 1
        pause(500)

if countf:
    result = 0
    log("==============")
    log("FAIL items: %s" % countf)
    log("==============")
else:
    result = 1

if not result:
    fail("Final result = FAILED")
summary()
