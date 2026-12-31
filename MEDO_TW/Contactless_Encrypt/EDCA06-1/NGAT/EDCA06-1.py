# EDCA06-1: converted from EDCA06-1.pts
# The commands and their timeouts are in EDCA06-1.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in EDCA06-1.txt
TIDS = {
    "04-F0": "04-F0",
    "0-use TDES to encrypt (C7-32)": "0-use TDES to encrypt (C7-32)",
    "1-use AES to encrypt (C7-32)": "1-use AES to encrypt (C7-32)",
    "Erase All Keys": "Erase All Keys",
    "Load Plaintext Key - command 1 (80-00)": "Load Plaintext Key - command 1 (80-00)",
    "Load Plaintext Key - command 2  (80-00)": "Load Plaintext Key - command 2 (80-00)",
    "Load Encrypted KPK (80-01)": "Load Encrypted KPK (80-01)",
    "Enter DUKPT Key (81-00)": "Enter DUKPT Key (81-00)",
    "Data Encryption Enable (C7-36)": "Data Encryption Enable (C7-36)",
    "Poll On Demand": "Poll On Demand",
    "burst mode off": "burst mode off",
    "02-01": "02-01",
    "02-40": "02-40",
    "Get account DUKPT encryption type (C7-33)": "Get account DUKPT encryption type (C7-33)",
    "Data Encryption disable  (C7-36)": "Data Encryption disable (C7-36)",
    "TTQ 20 00 40 00": "TTQ 20 00 40 00",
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
    "02 0B": "56 69 56 4F 74 65 63 68 32 00 02 0B 00 00 79 7E",
    "set ttq resp ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "enc on": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "burst off": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "bc off ok": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "Poll Response": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "02-01 resp": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? C3 FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01 E1",
    "02-01 resp enc": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? C1 FF EE 12 0A FF FF 98 76 54 32 10 E0 ?? ?? E1",
    "02-01 resp - plaintext": "56 69 56 4F 74 65 63 68 32 00 02 23 00 E7 00 00 01 E1 7C 9F 66 04 20 00 40 00 82 02 20 00 95 05 00 00 00 00 00 5F 2A 02 08 40 50 0C 56 49 53 41 20 54 45 53 54 20 30 31 9F 26 08 AA BB CC DD EE FF 11 22 9F 27 01 40 9F 02 06 00 00 00 00 10 00 9F 03 06 00 00 00 00 00 00 9F 10 07 06 01 11 03 90 00 00 9F 1A 02 08 40 9F 36 02 00 03 9F 37 04 B9 59 47 E9 5A 08 47 61 73 90 01 01 00 10 84 07 A0 00 00 00 03 10 10 9A 03 07 11 21 9C 01 00 57 13 47 61 73 90 01 01 00 10 D2 01 21 20 00 12 33 99 00 03 1F 5F 24 03 20 12 31 5F 34 01 01 9F 06 07 A0 00 00 00 03 10 10 9F 09 02 00 02 9F 21 03 10 15 20 9F 5D 06 00 00 00 01 00 00 9F 39 01 07 9F 6C 02 20 00 5F 2D 04 65 73 65 6E 9F 35 01 25 FF EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08 DF EE 26 01 01 6F B1",
    "Tag FFEE12": "FF EE 12 0A 62 99 49 01 2C 00 04 60 00 01",
    "CR": "E1",
    "Tag 50": "50 0C 56 49 53 41 20 54 45 53 54 20 30 31",
    "Tag 57": "57 A1 13 47 61 CC CC CC CC 00 10 D2 01 21 20 CC CC CC CC CC CC CC",
    "Tag 5A": "5A 08 47 61 73 90 01 01 00 10",
    "Tag 82": "82 02 20 00",
    "Tag 84": "84 07 A0 00 00 00 03 10 10",
    "Tag 95": "95 05 00 00 00 00 00",
    "Tag 9A": "9A 03 07 11 21",
    "Tag 9C": "9C 01 00",
    "Tag 5F24": "5F 24 03 20 12 31",
    "Tag 5F2A": "5F 2A 02 08 40",
    "Tag 5F2D": "5F 2D 04 65 73 65 6E",
    "Tag 5F34": "5F 34 01 01",
    "Tag 9F02": "9F 02 06 00 00 00 00 10 00",
    "Tag 9F03": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F06": "9F 06 07 A0 00 00 00 03 10 10",
    "Tag 9F09": "9F 09 02 00 02",
    "Tag 9F10": "9F 10 07 06 01 11 03 90 00 00",
    "Tag 9F1A": "9F 1A 02 08 40",
    "Tag 9F21": "9F 21 03 10 15",
    "Tag 9F26": "9F 26 08 AA BB CC DD EE FF 11 22",
    "Tag 9F27": "9F 27 01 40",
    "Tag 9F35": "9F 35 01",
    "Tag 9F36": "9F 36 02 00 03",
    "Tag 9F37": "9F 37 04",
    "Tag 9F39": "9F 39 01 07",
    "Tag 9F5D": "9F 5D 06 00 00 00 01 00 00",
    "Tag 9F66": "9F 66 04 20 00 40 00",
    "Tag 9F6C": "9F 6C 02 20 00",
    "Tag FFEE01": "EE 01 0C DF 52 01 00 DF 30 01 00 DF 5B 01 08",
    "Tag DFEE26": "DF EE 26 01 C3",
    "Tag 5A - mask": "5A A1 08 47 61 CC CC CC CC 00 10",
    "Tag 5A - Enc dukpt": "5A C1 10 58 77 2E BE FC 4E E2 45 E5 BD F1 2E 70 13 42 5B",
    "Tag 57 - mask": "57 A1 13 47 61 CC CC CC CC 00 10 D2 01 21 20 CC CC CC CC CC CC CC 57 C1",
    "Tag 57 - Enc dukpt": "57 C1 20 DB 56 7C CE 98 19 99 52 25 60 A3 26 1B B6 88 0D 0B 23 43 3A 62 4F DE 78 BB 47 99 5B CE B4 8B 86",
    "FFEE13": "FF EE 13",
    "FFEE14": "FF EE 14",
    "DFEF4C 1": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 1": "DF EF 4D 30 15 72 24 25 DA F3 3B 04 F7 4F AA F1 24 B2 49 29 74 B1 96 51 A4 E1 97 9D D3 2C D4 15 E0 83 4F 53 33 01 A9 04 39 79 97 BC 04 11 1F CD 39 BC 95 A7",
    "DFEF4C 2": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 2": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
    "DFEF4C 3": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 3": "DF EF 4D 30 15 72 24 25 DA F3 3B 04 F7 4F AA F1 24 B2 49 29 74 B1 96 51 A4 E1 97 9D D3 2C D4 15 E0 83 4F 53 33 01 A9 04 39 79 97 BC 04 11 1F CD 39 BC 95 A7",
    "DFEF4C 4": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 4": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
    "DFEF4C 5": "DF EF 4C 06 00 25 00 00 00 00",
    "DFEF4D 5": "DF EF 4D 30 15 72 24 25 DA F3 3B 04 F7 4F AA F1 24 B2 49 29 74 B1 96 51 A4 E1 97 9D D3 2C D4 15 E0 83 4F 53 33 01 A9 04 39 79 97 BC 04 11 1F CD 39 BC 95 A7",
    "DFEF4C 6": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 6": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
    "DFEF4C 7": "DF EF 4C 06 00 27 00 00 00 00",
    "DFEF4D 7": "DF EF 4D 30 2D 2A 7E A5 CA 08 94 2B B8 A2 35 84 62 ED 0B A7 48 2E 1E 10 E5 03 22 32 3D F9 75 18 0F DB C7 C4 A8 84 5F E8 36 49 64 C0 52 49 F1 BE D8 7E 71 DC",
}
# Commands and timeouts (same as in EDCA06-1.txt), used if SendCommand fails
TID_COMMANDS = {
    "04-F0": ("IDG", "04 F0", 5000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 5000),
    "1-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 2000),
    "Erase All Keys": ("IDG", "83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("IDG", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "Data Encryption Enable (C7-36)": ("IDG", "C7 36 03", 2000),
    "Poll On Demand": ("IDG", "01 01 01", 2000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 2000),
    "02-01": ("IDG", "02 01 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 5000),
    "02-40": ("IDG", "02 40 0A 9F 02 06 00 00 00 00 10 00 9A 03 07 11 21 9F 21 03 10 15 20", 10000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Data Encryption disable (C7-36)": ("IDG", "C7 36 00", 5000),
    "TTQ 20 00 40 00": ("IDG", "04 00 9F 66 04 20 00 40 00", 2000),
    "04-00-----DFEF4B 1": ("IDG", "04 00 DF EF 4B 03 A4 00 00", 5000),
    "04-00-----DFEF4B 2": ("IDG", "04 00 DF EF 4B 03 92 00 00", 5000),
    "04-00-----DFEF4B 3": ("IDG", "04 00 DF EF 4B 03 89 00 00", 5000),
    "04-00-----DFEF4B 4": ("IDG", "04 00 DF EF 4B 03 B6 00 00", 5000),
    "04-00-----DFEF4B 5": ("IDG", "04 00 DF EF 4B 03 AD 00 00", 5000),
    "04-00-----DFEF4B 6": ("IDG", "04 00 DF EF 4B 03 9B 00 00", 5000),
    "04-00-----DFEF4B 7": ("IDG", "04 00 DF EF 4B 03 BF 00 00", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def warn(text):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


def read_frame(ms):
    # Read a frame that arrives without a new command, "" = nothing
    if DL.bIsStopRun:
        return ""
    try:
        reply = str(DL.GetResponse(ms) or "").upper()
    except Exception:
        reply = ""
    if "STOPPED" in reply:
        return ""
    reply = " ".join(re.findall("..", "".join(reply.split())))
    if reply:
        DL.SetWindowText("Black", "RX data: " + reply)
    return reply


def drain():
    # Frames that arrived before the next command do not count
    for i in range(20):
        if not read_frame(50):
            break


def send(name):
    # Send a command of the .txt file and keep its replies for wait()
    global sent_at, paused_ms, reply_timeout_ms
    del replies[:]
    key = find(name, TIDS)
    if key is None:
        warn("Send sequence not found: [" + name + "]")
        return
    name = TIDS[key]
    drain()
    protocol, body, reply_timeout_ms = TID_COMMANDS.get(name, ("", "", 0))
    paused_ms = 0
    sent_at = watch.Elapsed.TotalMilliseconds
    try:
        ok = DL.SendCommand(name)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # NGAT "Time Spent": without the time to reconnect the reader and the work of NGAT, 0 is valid
        if ok and 0 <= DL.nSpentTime <= elapsed:
            elapsed = DL.nSpentTime
        sent_at = max(sent_at, watch.Elapsed.TotalMilliseconds - (elapsed if ok else reply_timeout_ms))
    except Exception as e:
        if DL.bIsStopRun or not body:
            raise
        # SendCommand can throw (e.g. after a reader reboot): send the same command directly
        DL.SetWindowText("Orange", "SendCommand(" + name + ") failed (" + str(e) + "), sent with SendIOCommand")
        sent_at = watch.Elapsed.TotalMilliseconds
        DL.SendIOCommand(protocol, body, reply_timeout_ms, 1)
        elapsed = watch.Elapsed.TotalMilliseconds - sent_at
        # no reply within the timeout: NGAT still holds the previous reply, do not use it
        ok = elapsed < reply_timeout_ms
    if ok:
        read_replies(elapsed)
    listen_for_answer()
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")


def add_reply(reply):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()))


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)


def only_notices():
    # True = no final answer yet, only 02-63 (contact reader) or nothing
    for reply in replies:
        if reply[30:35] != "02 63":
            return False
    return True


def matches(reply, pattern):
    # "??" = any byte, "**" = optional byte
    rx = ""
    for byte in pattern.split():
        if byte == "??":
            rx += "[0-9A-F]{2} ?"
        elif byte == "**":
            rx += "(?:[0-9A-F]{2} ?)?"
        else:
            rx += byte + " ?"
    return re.search(rx, reply + " ") is not None


def wait(name, limit_ms, count=1):
    # 1 = expected reply received, 0 = not. limit_ms (Docklight limit) counts from the command,
    # plus the pauses of the script.
    key = find(name, RX)
    if key is None:
        warn("Receive sequence not found: [" + name + "]")
        return 0
    name = key
    hits = []
    checked = 0
    while True:
        for i in range(checked, len(replies)):
            if matches(replies[i], RX[name]):
                hits.append(i)
        checked = len(replies)
        if len(hits) >= count:
            break
        end = sent_at + paused_ms + limit_ms
        if only_notices():
            end = max(end, sent_at + reply_timeout_ms)
        left = end - watch.Elapsed.TotalMilliseconds
        if left <= 0 or DL.bIsStopRun:
            DL.SetWindowText("Orange", "[" + name + "] not received")
            return 0
        reply = read_frame(max(1, int(min(100, left))))
        if reply:
            add_reply(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
countf = 0
i = 0
j = 0
r = []
t1 = 0
t2 = 0
r = [0] * 38

def countfail():
    global countf, j
    for j in range(0, 38):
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
    send("Load Plaintext Key - command 1 (80-00)")
    result = wait("load kpk ok", 2000)
    pause(500)

    if result:
        send("Load Plaintext Key - command 2  (80-00)")
        result = wait("load kpk ok", 2000)
        pause(500)

        if result:
            send("Load Encrypted KPK (80-01)")
            result = wait("load kpk ok", 2000)
            pause(500)

            if result:
                send("Enter DUKPT Key (81-00)")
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


def at():
    global countf, i, result, t1, t2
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
            message("Click OK and then Tap VISA qVSDC")
            log("--- 02-40 Activate Transaction")
            send("02-40")
            result = wait("02-01 resp", 10000)

            if result:
                r[0] = wait("Tag FFEE12", 2000)

                if not r[0]:
                    log("Tag FFEE12...FAIL!")
                r[1] = wait("CR", 1000)

                if not r[1]:
                    log("Clearing Record...FAIL!")
                r[2] = wait("Tag 50", 1000)

                if not r[2]:
                    log("Tag 50...FAIL!")
                r[3] = wait("Tag 57 - Enc dukpt", 1000)

                if not r[3]:
                    log("Tag 57...FAIL!")
                r[4] = wait("Tag 5A - Enc dukpt", 1000)

                if not r[4]:
                    log("Tag 5A...FAIL!")
                r[5] = wait("Tag 82", 1000)

                if not r[5]:
                    log("Tag 82...FAIL!")
                r[6] = wait("Tag 84", 1000)

                if not r[6]:
                    log("Tag 84...FAIL!")
                r[32] = wait("Tag 95", 1000)

                if not r[32]:
                    log("Tag 95...FAIL!")
                r[7] = wait("Tag 9A", 1000)

                if not r[7]:
                    log("Tag 9A...FAIL!")
                r[8] = wait("Tag 9C", 1000)

                if not r[8]:
                    log("Tag 9C...FAIL!")
                r[9] = wait("Tag 5F24", 1000)

                if not r[9]:
                    log("Tag 5F24...FAIL!")
                r[10] = wait("Tag 5F2A", 1000)

                if not r[10]:
                    log("Tag 5F2A...FAIL!")
                r[11] = wait("Tag 5F2D", 1000)

                if not r[11]:
                    log("Tag 5F2D...FAIL!")
                r[12] = wait("Tag 5F34", 1000)

                if not r[12]:
                    log("Tag 5F34...FAIL!")
                r[13] = wait("Tag 9F02", 1000)

                if not r[13]:
                    log("Tag 9F02...FAIL!")
                r[14] = wait("Tag 9F03", 1000)

                if not r[14]:
                    log("Tag 9F03...FAIL!")
                r[15] = wait("Tag 9F06", 1000)

                if not r[15]:
                    log("Tag 9F06...FAIL!")
                r[16] = wait("Tag 9F09", 1000)

                if not r[16]:
                    log("Tag 9F09...FAIL!")
                r[17] = wait("Tag 9F10", 1000)

                if not r[17]:
                    log("Tag 9F10...FAIL!")
                r[18] = wait("Tag 9F1A", 1000)

                if not r[18]:
                    log("Tag 9F1A...FAIL!")
                r[19] = wait("Tag 9F21", 1000)

                if not r[19]:
                    log("Tag 9F21...FAIL!")
                r[20] = wait("Tag 9F26", 1000)

                if not r[20]:
                    log("Tag 9F26...FAIL!")
                r[21] = wait("Tag 9F27", 1000)

                if not r[21]:
                    log("Tag 9F27...FAIL!")
                r[22] = wait("Tag 9F35", 1000)

                if not r[22]:
                    log("Tag 9F35...FAIL!")
                r[23] = wait("Tag 9F36", 1000)

                if not r[23]:
                    log("Tag 9F36...FAIL!")
                r[24] = wait("Tag 9F37", 1000)

                if not r[24]:
                    log("Tag 9F37...FAIL!")
                r[25] = wait("Tag 9F39", 1000)

                if not r[25]:
                    log("Tag 9F39...FAIL!")
                r[26] = wait("Tag 9F5D", 1000)

                if not r[26]:
                    log("Tag 9F5D...FAIL!")
                r[27] = wait("Tag 9F66", 1000)

                if not r[27]:
                    log("Tag 9F66...FAIL!")
                r[28] = wait("Tag 9F6C", 1000)

                if not r[28]:
                    log("Tag 9F6C...FAIL!")
                r[29] = wait("Tag FFEE01", 1000)

                if not r[29]:
                    log("Tag FFEE01...FAIL!")
                r[30] = wait("Tag 5A - mask", 1000)

                if not r[30]:
                    log("Tag 5A - mask...FAIL!")
                r[31] = wait("Tag DFEE26", 1000)

                if not r[31]:
                    log("Tag DFEE26...FAIL!")
                t1 = wait("FFEE13", 1000)

                if t1 == 1:
                    r[33] = 0
                    log("FFEE13...FAIL!")
                else:
                    r[33] = 1
                t2 = wait("FFEE14", 1000)

                if t2 == 1:
                    r[34] = 0
                    log("FFEE14...FAIL!")
                else:
                    r[34] = 1
                r[35] = wait("Tag 57 - mask", 1000)

                if not r[35]:
                    log("Tag 57 - mask...FAIL!")
                r[36] = wait("DFEF4C %s" % i, 1000)

                if not r[36]:
                    log("DFEF4C...FAIL!")
                r[37] = wait("DFEF4D %s" % i, 1000)

                if not r[37]:
                    log("DFEF4D...FAIL!")
                countfail()
            else:
                countf = countf + 1
            pause(500)


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: EDCA06-1")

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
    log("--- Set TTQ (9F66) = 20 00 40 00")
    send("TTQ 20 00 40 00")
    result = wait("set ttq resp ok", 2000)
    pause(500)
else:
    countf = countf + 1
at()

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
