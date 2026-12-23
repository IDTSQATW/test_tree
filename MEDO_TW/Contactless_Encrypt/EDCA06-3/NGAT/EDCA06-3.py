# EDCA06-3: converted from EDCA06-3.pts
# The commands and their timeouts are in EDCA06-3.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDCA06-3.txt
TIDS = {
    "Erase All Keys": "Erase All Keys",
    "Load Plaintext KPK Component (the 1st)": "Load Plaintext KPK Component (the 1st)",
    "Load Plaintext KPK Component (the last)": "Load Plaintext KPK Component (the last)",
    "Load KPK": "Load KPK",
    "Load DUKPT key (key index 5)": "Load DUKPT key (key index 5)",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "02-40": "02-40",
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
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D3 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 82",
    "02-01 resp - plaintext": "56 69 56 4F 74 65 63 68 32 00 02 23 01 E1 00 00 00",
    "Tag FFEE12": "FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01",
    "Tag 50": "50 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 56": "56 29 42 35 31 32 38 35 37 30 31 30 30 30 33 38 31 37 31 5E 20 2F 5E 31 38 30 33 36 32 32 30 30 30 ?? ?? ?? ?? ?? ?? ?? ?? ?? 32",
    "Tag 82": "82 02 19 80",
    "Tag 84": "84 07 A0 00 00 00 04 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03 07 11 21",
    "Tag 9C": "9C 01 00",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 02 65 6E",
    "Tag 9F02": "9F 02 06 00 00 00 00 10 00",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 04 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F11": "9F 11 01 01",
    "Tag 9F12": "9F 12 10 44 65 62 69 74 20 4D 61 73 74 65 72 43 61 72 64",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F1E": "9F 1E 08 30 30 30 30 30 30 30 30",
    "Tag 9F21": "9F 21 03 10 15",
    "Tag 9F33": "9F 33 03 00 00 E8",
    "Tag 9F34": "9F 34 03 00 00 00",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 91",
    "Tag 9F53": "9F 53 01 00",
    "Tag 9F6B": "9F 6B 13 51 28 57 01 00 03 81 71 D1 80 36 22 00 ?? ?? ?? ?? ?? 2F",
    "Tag 9F6D": "9F 6D 02 00 01",
    "Tag 9F6E": "9F 6E 07 08 40 00 00 30 30 00",
    "Tag DF8129": "DF 81 29 08 30 F0 F0 00 30 F0 FF 00",
    "Tag FF8106": "FF 81 06",
    "Tag DF812A": "DF 81 2A 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF812B": "DF 81 2B 07 00 00 00 00 00 00 0F",
    "Tag DF8115": "DF 81 15 06 00 00 00 00 00 FF",
    "Tag FF8105": "FF 81 05",
    "Tag FFEE01": "FF EE 01",
    "Tag DF30": "DF 30 01 00",
    "Tag DF31": "DF 31 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DF32": "DF 32 0D 30 30 30 30 30 30 30 30 30 30 30 30 30",
    "Tag DFEE26": "DF EE 26 01 D3",
    "Tag DF812A - Enc dukpt": "DF 81 2A C1 20 DC 21 E6 8D 9A 89 C1 3C 86 5C C9 2D A3 25 30 D9 0B 2C 6A 94 6C 3C D1 0F 0B 63 38 A9 15 D7 5F BE DF 81 2B C1",
    "Tag DF812B - Enc dukpt": "DF 81 2B C1 10 7F 4C 6A 42 60 54 3E 39 21 1F 37 06 A2 9B B5 ED",
    "Tag 56 - mask": "56 A1 29 2A 35 31 32 38 2A 2A 2A 2A 2A 2A 2A 2A 38 31 37 31 5E 20 2F 5E 31 38 30 33 36 32 32 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 56 C1",
    "Tag 56 - Enc dukpt": "56 C1 30 82 59 2D 74 C3 4B 95 86 90 EF 46 F4 85 EB B5 33 30 77 3B DD 04 82 0F 38 69 68 37 49 78 29 73 84",
    "Tag 9F6B - mask": "9F 6B A1 13 51 28 CC CC CC CC 81 71 D1 80 36 22 CC CC CC CC CC CC CC 9F 6B C1",
    "Tag 9F6B - Enc dukpt": "9F 6B C1 20 B8 E5 90 8D A0 60 42 61 F4 5B 46 52 40 93 26 DF",
    "Tag DF31 - Enc dukpt": "DF 31 C1 10 7D D2 4A 26 04 17 57 C5 C6 14 E7 63 34 36 76 C8 DF 32 C1",
    "Tag DF32 - Enc dukpt": "DF 32 C1 10 DF 2F C2 CE 3F 2B C8 61 95 AE 46 DF 56 1D 2B E0",
    "DFEF4C 1": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 30 68 C3 1A B4 2A D2 65 85 5C 40 B4 C0 34 84 87 50",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 30 AF 40 D2 A6 75 AE 4F CE E1 17 05 BB 59 90 42 C9",
    "DFEF4C 3": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 30 68 C3 1A B4 2A D2 65 85 5C 40 B4 C0 34 84 87 50",
    "DFEF4C 4": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 30 AF 40 D2 A6 75 AE 4F CE E1 17 05 BB 59 90 42 C9",
    "DFEF4C 5": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 30 68 C3 1A B4 2A D2 65 85 5C 40 B4 C0 34 84 87 50",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 30 AF 40 D2 A6 75 AE 4F CE E1 17 05 BB 59 90 42 C9",
    "DFEF4C 7": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 30 AF 40 D2 A6 75 AE 4F CE E1 17 05 BB 59 90 42 C9",
}
spent_ms = 0         # response time of the last command
watch = Stopwatch.StartNew()
# name: (command, timeout in ms), same as in EDCA06-3.txt
COMMANDS = {
    "Erase All Keys": ("83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "Poll On Demand": ("01 01 01", 2000),
    "burst mode off": ("04 00 FF F7 01 00", 2000),
    "02-40": ("02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "1-use AES to encrypt (C7-32)": ("C7 32 01", 2000),
    "Get account DUKPT encryption type (C7-33)": ("C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("C7 36 03", 2000),
    "Data Encryption disable (C7-36)": ("C7 36 00", 5000),
    "04-00-----DFEF4B 1": ("04 00 DF EF 4B 03 A4 00 00", 5000),
    "04-00-----DFEF4B 2": ("04 00 DF EF 4B 03 92 00 00", 5000),
    "04-00-----DFEF4B 3": ("04 00 DF EF 4B 03 89 00 00", 5000),
    "04-00-----DFEF4B 4": ("04 00 DF EF 4B 03 B6 00 00", 5000),
    "04-00-----DFEF4B 5": ("04 00 DF EF 4B 03 AD 00 00", 5000),
    "04-00-----DFEF4B 6": ("04 00 DF EF 4B 03 9B 00 00", 5000),
    "04-00-----DFEF4B 7": ("04 00 DF EF 4B 03 BF 00 00", 5000),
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
r = [0] * 45

def countfail():
    global countf, j
    for j in range(0, 45):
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
DL.SetWindowText("Blue", "TEST CASE: EDCA06-3")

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
            log("--- 04-00-----DFEF4B = A4 T1+T1 Sentinel+Only First Element Found")

        if i == 2:
            log("--- 04-00-----DFEF4B = 92 T2+T2 Sentinel+Only First Element Found")

        if i == 3:
            log("--- 04-00-----DFEF4B = 89 T3+T3 Sentinel+Only First Element Found")

        if i == 4:
            log("--- 04-00-----DFEF4B = B6 T1+T2+T1 Sentinel+T2 Sentinel+Only First Element Found")

        if i == 5:
            log("--- 04-00-----DFEF4B = AD T1+T3+T1 Sentinel+T3 Sentinel+Only First Element Found")

        if i == 6:
            log("--- 04-00-----DFEF4B = 9B T2+T3+T2 Sentinel+T3 Sentinel+Only First Element Found")

        if i == 7:
            log("--- 04-00-----DFEF4B = BF T1+T2+T3+T1 Sentinel+T2 Sentinel+T3 Sentinel+Only First Element Found")
        send("04-00-----DFEF4B %s" % i)
        result = wait("burst off", 10000)
        message("Click OK and then Tap MChip")
        log("--- 02-40 Activate Transaction")
        send("02-40")
        result = wait("02-01 resp", 10000)

        if result:
            r[0] = wait("Tag FFEE12", 2000)

            if not r[0]:
                log("Tag FFEE12...FAIL!")
            r[1] = wait("Tag 50", 1000)

            if not r[1]:
                log("Tag 50...FAIL!")
            r[2] = wait("Tag 56 - Enc dukpt", 1000)

            if not r[2]:
                log("Tag 56 - Enc dukpt...FAIL!")
            r[3] = wait("Tag 82", 1000)

            if not r[3]:
                log("Tag 82...FAIL!")
            r[4] = wait("Tag 84", 1000)

            if not r[4]:
                log("Tag 84...FAIL!")
            r[5] = wait("Tag 95", 1000)

            if not r[5]:
                log("Tag 95...FAIL!")
            r[6] = wait("Tag 9A", 1000)

            if not r[6]:
                log("Tag 9A...FAIL!")
            r[7] = wait("Tag 9C", 1000)

            if not r[7]:
                log("Tag 9C...FAIL!")
            r[8] = wait("Tag 5F2A", 1000)

            if not r[8]:
                log("Tag 5F2A...FAIL!")
            r[9] = wait("Tag 5F2D", 1000)

            if not r[9]:
                log("Tag 5F2D...FAIL!")
            r[10] = wait("Tag 9F02", 1000)

            if not r[10]:
                log("Tag 9F02...FAIL!")
            r[11] = wait("Tag 9F03", 1000)

            if not r[11]:
                log("Tag 9F03...FAIL!")
            r[12] = wait("Tag 9F06", 1000)

            if not r[12]:
                log("Tag 9F06...FAIL!")
            r[13] = wait("Tag 9F09", 1000)

            if not r[13]:
                log("Tag 9F09...FAIL!")
            r[14] = wait("Tag 9F11", 1000)

            if not r[14]:
                log("Tag 9F11...FAIL!")
            r[15] = wait("Tag 9F12", 1000)

            if not r[15]:
                log("Tag 9F12...FAIL!")
            r[16] = wait("Tag 9F1A", 1000)

            if not r[16]:
                log("Tag 9F1A...FAIL!")
            r[17] = wait("Tag 9F1E", 1000)

            if not r[17]:
                log("Tag 9F1E...FAIL!")
            r[18] = wait("Tag 9F21", 1000)

            if not r[18]:
                log("Tag 9F21...FAIL!")
            r[19] = wait("Tag 9F33", 1000)

            if not r[19]:
                log("Tag 9F33...FAIL!")
            r[20] = wait("Tag 9F34", 1000)

            if not r[20]:
                log("Tag 9F34...FAIL!")
            r[21] = wait("Tag 9F35", 1000)

            if not r[21]:
                log("Tag 9F35...FAIL!")
            r[22] = wait("Tag 9F36", 1000)

            if not r[22]:
                log("Tag 9F36...FAIL!")
            r[23] = wait("Tag 9F37", 1000)

            if not r[23]:
                log("Tag 9F37...FAIL!")
            r[24] = wait("Tag 9F39", 1000)

            if not r[24]:
                log("Tag 9F39...FAIL!")
            r[25] = wait("Tag 9F53", 1000)

            if not r[25]:
                log("Tag 9F53...FAIL!")
            r[26] = wait("Tag 9F6B - Enc dukpt", 1000)

            if not r[26]:
                log("Tag 9F6B - Enc dukpt...FAIL!")
            r[27] = wait("Tag 9F6D", 1000)

            if not r[27]:
                log("Tag 9F6D...FAIL!")
            r[28] = wait("Tag 9F6E", 1000)

            if not r[28]:
                log("Tag 9F6E...FAIL!")
            r[29] = wait("Tag DF8129", 1000)

            if not r[29]:
                log("Tag DF8129...FAIL!")
            r[30] = wait("Tag FF8106", 1000)

            if not r[30]:
                log("Tag FF8106...FAIL!")
            r[31] = wait("Tag DF812A - Enc dukpt", 1000)

            if not r[31]:
                log("Tag DF812A - Enc dukpt...FAIL!")
            r[32] = wait("Tag DF812B - Enc dukpt", 1000)

            if not r[32]:
                log("Tag DF812B - Enc dukpt...FAIL!")
            r[33] = wait("Tag DF8115", 1000)

            if not r[33]:
                log("Tag DF8115...FAIL!")
            r[34] = wait("Tag 9F6E", 1000)

            if not r[34]:
                log("Tag 9F6E...FAIL!")
            r[35] = wait("Tag FF8105", 1000)

            if not r[35]:
                log("Tag FF8105...FAIL!")
            r[36] = wait("Tag FFEE01", 1000)

            if not r[36]:
                log("Tag FFEE01...FAIL!")
            r[37] = wait("Tag DF30", 1000)

            if not r[37]:
                log("Tag DF30...FAIL!")
            r[38] = wait("Tag DF31 - Enc dukpt", 1000)

            if not r[38]:
                log("Tag DF31 - Enc dukpt...FAIL!")
            r[39] = wait("Tag DF32 - Enc dukpt", 1000)

            if not r[39]:
                log("Tag DF32 - Enc dukpt...FAIL!")
            r[40] = wait("Tag DFEE26", 1000)

            if not r[40]:
                log("Tag DFEE26...FAIL!")
            r[41] = wait("Tag 9F6B - mask", 1000)

            if not r[41]:
                log("Tag 9F6B - mask...FAIL!")
            r[42] = wait("Tag 56 - mask", 1000)

            if not r[42]:
                log("Tag 56 - mask...FAIL!")
            r[43] = wait("DFEF4C %s" % i, 1000)

            if not r[43]:
                log("DFEF4C...FAIL!")
            r[44] = wait("DFEF4D %s" % i, 1000)

            if not r[44]:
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
