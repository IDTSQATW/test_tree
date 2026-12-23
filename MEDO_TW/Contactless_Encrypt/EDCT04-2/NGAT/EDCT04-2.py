# EDCT04-2: converted from EDCT04-2.pts
# The commands and their timeouts are in EDCT04-2.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDCT04-2.txt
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
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D1 FF EE 12 0A 62 99 49 01 2C 00 04 60 ?? ?? FF EE 13 A1 41",
    "02-01 resp - plaintext": "56 69 56 4F 74 65 63 68 32 00 02 23 00 9F",
    "Track 1": "FF EE 13 41 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 FF EE 14",
    "Track 2": "FF EE 14 25 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 3D 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30 84",
    "Tag FFEE12": "FF EE 12 0A 62 99 49 01 2C 00 04 60",
    "Tag 84": "84 08 A0 00 00 03 24 10 10 01",
    "Tag 9F06": "9F 06 07 A0 00 00 03 24 10 10",
    "Tag 9F35": "9F 35 01",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9A": "9A 03 07 11 21",
    "Tag 9F21": "9F 21 03 10 15",
    "Tag 56": "56 41 42 36 35 31 30 30 30 30 30 30 30 30 30 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 31 30 30 30 30 39 35 30 30 30 30 30 30",
    "Tag 57": "57 13 65 10 00 00 00 00 01 25 D1 71 22 01 10 00 09 50 00 00 0F",
    "Tag FFEE01": "FF EE 01 ?? DF 30 01 00",
    "Tag DFEE26": "DF EE 26 01 D1",
    "Track 1 - mask": "FF EE 13 A1 41 2A 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 5E 43 41 52 44 2F 49 4D 41 47 45 20 30 38 20 20 20 20 20 20 20 20 20 20 20 20 20 5E 31 37 31 32 32 30 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 13 C1",
    "Track 1 - Enc dukpt": "FF EE 13 C1 48 FF 3C 59 FD A6 2E 20 E9 C5 45 45 3F E7 CB 1D 69 C1 FB 78 B2 EA 34 FF 22 DE 5B 55 2F EB 9D 87 D5 18 E4 DD 60 F7 7D E2 CA 52 01 2D FD 85 79 23 0E 9D 66 BB 79 F7 61 DB 37 F4 8B 0C F9 B1 72 4D 2A 52 A6 59 E0 10 AB 4A 3B FF EE 14 A1",
    "Track 2 - mask": "FF EE 14 A1 25 36 35 31 30 2A 2A 2A 2A 2A 2A 2A 2A 30 31 32 35 3D 31 37 31 32 32 30 31 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A FF EE 14 C1",
    "Track 2 - Enc dukpt": "FF EE 14 C1 30 87 A1 16 48 FF 13 E0 8A 93 2F 76 7B DD 64 03 82 5B 99 19 4D EE F0 7E 05 48 EC 5E 95 7D 80 DF 38 60 98 3A 4F B5 A0 BF 21 8B C9 3C 99 AA F7 E7 FA 84",
    "DFEF4C 1": "DF EF 4C 06 43 00 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 48 C7 27 B0 60 AB FC 2B 62 30 63 56 C5 42 DD 51 19 76 F9 C4 A7 F5 33 DF 57 A0 51 6A B8 84 A0 DB A1 D9 A7 07 69 F7 9E B1 F3 B5 6E 36 8A 7B BA D9 6A 14 54 E5 AA D2 82 F8 83 48 1D 2B 27 8E 17 D8 3B 3C EA C2 06 A6 A5 19 CC",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 28 CE 1B DC 33 AA 1A DD A5 4D E7 DC EB EE 91 F1 84 EB A7 BE A3 B1 96 55 B0 10 20 AB 0F 25 79 50 0F 81 7F 41 4F 19 AF 61 4E",
    "DFEF4C 3": "DF EF 4C 06 00 00 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 00",
    "DFEF4C 4": "DF EF 4C 06 43 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 70 C7 27 B0 60 AB FC 2B 62 30 63 56 C5 42 DD 51 19 76 F9 C4 A7 F5 33 DF 57 A0 51 6A B8 84 A0 DB A1 D9 A7 07 69 F7 9E B1 F3 B5 6E 36 8A 7B BA D9 6A 14 54 E5 AA D2 82 F8 83 48 1D 2B 27 8E 17 D8 3B D7 78 89 2A AE 0A B8 9A 0F 9E BC 9A 07 2F 04 AA 05 D8 63 90 F7 B2 22 87 8D 83 24 90 1C 1E B6 54 31 F3 A5 A7 7B C4 95 55 04 0A 02 3C 57 77 74 81",
    "DFEF4C 5": "DF EF 4C 06 43 00 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 48 C7 27 B0 60 AB FC 2B 62 30 63 56 C5 42 DD 51 19 76 F9 C4 A7 F5 33 DF 57 A0 51 6A B8 84 A0 DB A1 D9 A7 07 69 F7 9E B1 F3 B5 6E 36 8A 7B BA D9 6A 14 54 E5 AA D2 82 F8 83 48 1D 2B 27 8E 17 D8 3B 3C EA C2 06 A6 A5 19 CC",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 28 CE 1B DC 33 AA 1A DD A5 4D E7 DC EB EE 91 F1 84 EB A7 BE A3 B1 96 55 B0 10 20 AB 0F 25 79 50 0F 81 7F 41 4F 19 AF 61 4E",
    "DFEF4C 7": "DF EF 4C 06 43 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 70 C7 27 B0 60 AB FC 2B 62 30 63 56 C5 42 DD 51 19 76 F9 C4 A7 F5 33 DF 57 A0 51 6A B8 84 A0 DB A1 D9 A7 07 69 F7 9E B1 F3 B5 6E 36 8A 7B BA D9 6A 14 54 E5 AA D2 82 F8 83 48 1D 2B 27 8E 17 D8 3B D7 78 89 2A AE 0A B8 9A 0F 9E BC 9A 07 2F 04 AA 05 D8 63 90 F7 B2 22 87 8D 83 24 90 1C 1E B6 54 31 F3 A5 A7 7B C4 95 55 04 0A 02 3C 57 77 74 81",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EDCT04-2.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "0-use TDES to encrypt (C7-32)": ("C7 32 00", 2000),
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
    for j in range(0, 16):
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
DL.SetWindowText("Blue", "TEST CASE: EDCT04-2")

if result:
    log("--- Data Encryption: Enable")
    send("Data Encryption Enable (C7-36)")
    result = wait("enc on", 2000)
else:
    countf = countf + 1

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
        if result:
            precondition()

            if result:
                loadkey_D()
            else:
                countf = countf + 1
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
        message("Click OK and then Tap Discover")
        log("--- 02-40 Activate Transaction")
        send("02-40")
        result = wait("02-01 resp", 10000)

        if result:
            r[0] = wait("Tag FFEE12", 2000)

            if not r[0]:
                log("Tag FFEE12...FAIL!")
            r[1] = wait("Tag 84", 1000)

            if not r[1]:
                log("Tag 84...FAIL!")
            r[2] = wait("Tag 9F06", 1000)

            if not r[2]:
                log("Tag 9F06...FAIL!")
            r[3] = wait("Tag 9F35", 1000)

            if not r[3]:
                log("Tag 9F35...FAIL!")
            r[4] = wait("Tag 9F37", 1000)

            if not r[4]:
                log("Tag 9F37...FAIL!")
            r[5] = wait("Tag 9F39", 1000)

            if not r[5]:
                log("Tag 9F39...FAIL!")
            r[6] = wait("Tag 9A", 1000)

            if not r[6]:
                log("Tag 9A...FAIL!")
            r[7] = wait("Tag 9F21", 1000)

            if not r[7]:
                log("Tag 9F21...FAIL!")
            r[8] = wait("Tag FFEE01", 1000)

            if not r[8]:
                log("Tag FFEE01...FAIL!")
            r[9] = wait("Track 1 - Enc dukpt", 1000)

            if not r[9]:
                log("Track 1 - Enc dukpt...FAIL!")
            r[10] = wait("Track 2 - Enc dukpt", 1000)

            if not r[10]:
                log("Track 2 - Enc dukpt...FAIL!")
            r[11] = wait("Tag DFEE26", 1000)

            if not r[11]:
                log("Tag DFEE26...FAIL!")
            r[12] = wait("Track 1 - mask", 2000)

            if not r[12]:
                log("Track 1 - mask...FAIL!")
            r[13] = wait("Track 2 - mask", 2000)

            if not r[13]:
                log("Track 2 - mask...FAIL!")
            r[14] = wait("DFEF4C %s" % i, 1000)

            if not r[14]:
                log("DFEF4C...FAIL!")
            r[15] = wait("DFEF4D %s" % i, 1000)

            if not r[15]:
                log("DFEF4D...FAIL!")
            countfail()
        else:
            countf = countf + 1
            log("** RX format...FAIL! **")
        pause(500)
else:
    countf = countf + 1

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
