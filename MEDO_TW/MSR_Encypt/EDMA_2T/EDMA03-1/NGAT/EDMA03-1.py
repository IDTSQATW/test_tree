# EDMA03-1: converted from EDMA03-1.pts
# The commands and their timeouts are in EDMA03-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDMA03-1.txt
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
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01 BC 5E",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "ACT response - iso4909": "56 69 56 4F 74 65 63 68 32 00 02 00 ?? ?? CA DF EE 25 02 00 11 DF EE 23 82 01 3D 02 37 01 80 1F 4D 27 00 93 9B 25 2A 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 5E 4C 4C 49 42 52 45 20 52 4F 42 45 52 54 2D 47 55 49 4C 4C 45 52 4D 4F 20 5E 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 3B 34 35 34 37 2A 2A 2A 2A 2A 2A 2A 2A 30 30 30 30 3D 31 31 30 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 3F 2A 0A AF 41 FC AC B1 35 DC 25 D9 3B 4B 5B CB 73 B4 ED EE BD F3 AB 37 E6 39 9F 4F 17 F2 76 F8 DE 8D 59 93 BA 43 29 4C 5B 52 DC 92 7D 1D 9D ED 14 F8 51 58 0C 07 96 07 AB 28 01 80 18 BC D3 B7 0F 65 29 71 BD 69 3E DC 75 07 E5 E5 D8 6F 5B 39 E9 C1 AC 2A 4C 6E 5F EE A7 69 00 B1 4F B0 91 7E 68 83 82 84 EB 2B 4A 1F CD E3 89 DD 5E 4C BB F0 A7 E8 1C 29 C6 D8 A4 23 CB 79 F6 45 29 36 E8 4D 0B E6 BC 6D B0 09 54 4A 8E 4D B4 6B E2 83 32 3D 79 6E B0 13 AF 65 DF AF 57 85 96 18 2E D3 93 78 61 C2 BD 7D 77 E1 44 D2 BE 7C ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 62 99 49 01 2C 00 04 60 00 01 ?? ?? 03",
    "Tag 9F39": "9F 39 01 90",
    "Tag FFEE01": "FF EE 01 ?? DF 30 01 0C",
    "Tag DFEE26": "DF EE 26 01 CA",
    "DFEF4C 1": "DF EF 4C 06 4A 00 00 10 00 00",
    "DFEF4D 1": "DF EF 4D 60 3D 5C 33 31 27 52 51 7B 1E A7 F6 ED 82 C2 50 3E 4B 8D 55 6B 7C AA 10 3B FF 24 52 12 1A 0C 2D AC 4E 29 EA 10 6C 6F 6D F6 EF 13 DD B6 31 AD 8A 1E B3 55 99 A0 8E D1 31 11 04 2F 49 8B 33 32 B8 0A 61 2E 8F 41 D5 0A 58 1D DE 76 B2 79 CE AF 5A 0A 90 9F A4 46 F7 2C C8 FD 1F 75 25 BA D6 29 86 1A",
    "DFEF4C 2": "DF EF 4C 06 00 24 00 10 00 00",
    "DFEF4D 2": "DF EF 4D 40 36 79 81 56 0A 4B 55 DA 59 27 14 2E C3 71 EC 6A 48 BB C0 F5 5A 99 54 63 69 DD 99 A3 80 E6 2C 40 1C 5F 7F C6 0B A0 49 99 51 99 3E 54 DE 6B B2 89 6C C0 C7 37 83 54 16 A5 7F 45 17 27 85 5E 87 D7",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 10 00 00",
    "DFEF4D 3": "DF EF 4D 10 36 79 81 56 0A 4B 55 DA 59 27 14 2E C3 71 EC 6A",
    "DFEF4C 4": "DF EF 4C 06 4A 24 00 10 00 00",
    "DFEF4D 4": "DF EF 4D 80 3D 5C 33 31 27 52 51 7B 1E A7 F6 ED 82 C2 50 3E 4B 8D 55 6B 7C AA 10 3B FF 24 52 12 1A 0C 2D AC 4E 29 EA 10 6C 6F 6D F6 EF 13 DD B6 31 AD 8A 1E B3 55 99 A0 8E D1 31 11 04 2F 49 8B 33 32 B8 0A 61 2E 8F 41 D5 0A 58 1D DE 76 B2 79 CE AF 5A 0A B1 C1 65 F9 D2 B9 01 AE F9 39 BF E0 35 D9 2B F7 36 D4 E4 D7 16 F8 DA D4 D4 C3 41 B6 F0 EF 36 D8 95 67 35 CA DD B9 D3 2B 48 4C AF A1 63 FB E9 FE",
    "DFEF4C 5": "DF EF 4C 06 4A 00 00 10 00 00",
    "DFEF4D 5": "DF EF 4D 60 3D 5C 33 31 27 52 51 7B 1E A7 F6 ED 82 C2 50 3E 4B 8D 55 6B 7C AA 10 3B FF 24 52 12 1A 0C 2D AC 4E 29 EA 10 6C 6F 6D F6 EF 13 DD B6 31 AD 8A 1E B3 55 99 A0 8E D1 31 11 04 2F 49 8B 33 32 B8 0A 61 2E 8F 41 D5 0A 58 1D DE 76 B2 79 CE AF 5A 0A 90 9F A4 46 F7 2C C8 FD 1F 75 25 BA D6 29 86 1A",
    "DFEF4C 6": "DF EF 4C 06 00 24 00 10 00 00",
    "DFEF4D 6": "DF EF 4D 40 36 79 81 56 0A 4B 55 DA 59 27 14 2E C3 71 EC 6A 48 BB C0 F5 5A 99 54 63 69 DD 99 A3 80 E6 2C 40 1C 5F 7F C6 0B A0 49 99 51 99 3E 54 DE 6B B2 89 6C C0 C7 37 83 54 16 A5 7F 45 17 27 85 5E 87 D7",
    "DFEF4C 7": "DF EF 4C 06 4A 24 00 10 00 00",
    "DFEF4D 7": "DF EF 4D 80 3D 5C 33 31 27 52 51 7B 1E A7 F6 ED 82 C2 50 3E 4B 8D 55 6B 7C AA 10 3B FF 24 52 12 1A 0C 2D AC 4E 29 EA 10 6C 6F 6D F6 EF 13 DD B6 31 AD 8A 1E B3 55 99 A0 8E D1 31 11 04 2F 49 8B 33 32 B8 0A 61 2E 8F 41 D5 0A 58 1D DE 76 B2 79 CE AF 5A 0A B1 C1 65 F9 D2 B9 01 AE F9 39 BF E0 35 D9 2B F7 36 D4 E4 D7 16 F8 DA D4 D4 C3 41 B6 F0 EF 36 D8 95 67 35 CA DD B9 D3 2B 48 4C AF A1 63 FB E9 FE",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EDMA03-1.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "Data Encryption disable (C7-36)": ("C7 36 00", 5000),
    "04-00-----DFEF4B 1": ("04 00 DF EF 4B 03 60 00 00", 5000),
    "04-00-----DFEF4B 2": ("04 00 DF EF 4B 03 50 00 00", 5000),
    "04-00-----DFEF4B 3": ("04 00 DF EF 4B 03 48 00 00", 5000),
    "04-00-----DFEF4B 4": ("04 00 DF EF 4B 03 70 00 00", 5000),
    "04-00-----DFEF4B 5": ("04 00 DF EF 4B 03 68 00 00", 5000),
    "04-00-----DFEF4B 6": ("04 00 DF EF 4B 03 58 00 00", 5000),
    "04-00-----DFEF4B 7": ("04 00 DF EF 4B 03 78 00 00", 5000),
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
        send("1-use AES to encrypt (C7-32)")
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
DL.SetWindowText("Blue", "TEST CASE: EDMA03-1")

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
            log("--- 04-00-----DFEF4B = 60 T1+PAN")

        if i == 2:
            log("--- 04-00-----DFEF4B = 50 T2+PAN")

        if i == 3:
            log("--- 04-00-----DFEF4B = 48 T3+PAN")

        if i == 4:
            log("--- 04-00-----DFEF4B = 70 T1+T2+PAN")

        if i == 5:
            log("--- 04-00-----DFEF4B = 68 T1+T3+PAN")

        if i == 6:
            log("--- 04-00-----DFEF4B = 58 T2+T3+PAN")

        if i == 7:
            log("--- 04-00-----DFEF4B = 78 T1+T2+T3+PAN")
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
