# ST103: converted from ST103.pts
# The commands and their timeouts are in ST103.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Name in the script -> TID in ST103.txt
TIDS = {
    "C7-33": "C7-33",
    "0-use AES to encrypt (C7-32)": "0-use AES to encrypt (C7-32)",
    "Get Data Encryption (C7-37)": "Get Data Encryption (C7-37)",
    "Enable Data Encryption  (C7-36)": "Enable Data Encryption (C7-36)",
    "Erase All Key (83-00)": "Erase All Key (83-00)",
    "Load Plaintext Key - command 1 (80-00)": "Load Plaintext Key - command 1 (80-00)",
    "Load Plaintext Key - command 2  (80-00)": "Load Plaintext Key - command 2 (80-00)",
    "Load Encrypted KPK (80-01)": "Load Encrypted KPK (80-01)",
    "Enter DUKPT Key (81-00)": "Enter DUKPT Key (81-00)",
    "poll on demand": "poll on demand",
    "burst mode off": "burst mode off",
    "burst mode off (NEO2)": "burst mode off (NEO2)",
    "04-00 DFEF4B = 12 00 00": "04-00 DFEF4B = 12 00 00",
    "C7-65 set private key": "C7-65 set private key",
    "case 1.1": "case 1.1",
    "case 1.1 (NEO2)": "case 1.1 (NEO2)",
    "02-40 case 1.1": "02-40 case 1.1",
    "case 3.1": "case 3.1",
    "case 3.1 (NEO2)": "case 3.1 (NEO2)",
    "02-40 case 3.1": "02-40 case 3.1",
    "case 5.1": "case 5.1",
    "case 5.1 (NEO2)": "case 5.1 (NEO2)",
    "02-40 case 5.1": "02-40 case 5.1",
    "case 0.6": "case 0.6",
    "case 0.6 (NEO2)": "case 0.6 (NEO2)",
    "02-40 case 0.6": "02-40 case 0.6",
}
# Expected replies (?? = any byte, ** = optional byte)
RX = {
    "C7-37 resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 03",
    "C7-33 resp = AES": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 01",
    "83-00 ok resp": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "80-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "81-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "C7-xx ok resp": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "C7 00": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00",
    "01-01 resp 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04-00 resp 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "02-40 case 1.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 3.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 5.1": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? C3 FF EE 08 00 ** ** ** ** ** ** ** ** ** ** ** ** ** ** 9F 39 01 07 FF EE 01 04 DF 30 01 00 DF EE 26 01 C3",
    "02-40 case 0.6": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? D3",
    "02-40 case 0.6_56/ 9F6B": "56 A1 3E 2A 35 34 31 33 2A 2A 2A 2A 2A 2A 2A 2A 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 31 39 30 36 ?? ?? ?? 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 56 C1 40 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B A1 13 54 13 CC CC CC CC 48 00 D1 90 ?? ?? CC CC CC CC CC CC CC 9F 6B C1 20",
    "02-40 case 0.6_FFEE08": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 0.6_9F39": "9F 39 01 91",
    "02-40 case 0.6_DF30": "FF EE 01 ?? DF 30 01 00",
    "02-40 case 0.6_DFEE26": "DF EE 26 01 D3",
    "02-40 case 1.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 3.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E3 FF EE 08 ?? DF EF 76 ?? 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 5.1 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 57 ?? ?? E3 FF EE 08 04 DF EF 76 00 9F 39 01 07 FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 0.6 (NEO2)": "56 69 56 4F 74 65 63 68 32 00 02 23 ?? ?? F3",
    "02-40 case 0.6_56/ 9F6B (NEO2)": "56 A1 3E 2A 35 34 31 33 2A 2A 2A 2A 2A 2A 2A 2A 34 38 30 30 5E 53 55 50 50 4C 49 45 44 2F 4E 4F 54 5E 31 39 30 36 ?? ?? ?? 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 2A 56 C1 40 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 9F 6B A1 13 54 13 CC CC CC CC 48 00 D1 90 ?? ?? CC CC CC CC CC CC CC 9F 6B C1 20",
    "02-40 case 0.6_FFEE08 (NEO2)": "FF EE 08 66 DF EF 76 62 94 03 2F 61 73 76 94 01 06 69 04 02 71 79 79 71 54 03 1F 63 75 73 94 03 06 63 69 64 04 12 34 56 78 90 19 01 03 03 54 63 70 6C 00 ?? ?? 54 03 02 63 75 74 04 7B 54 03 27 61 73 76 94 01 05 69 05 01 F7 97 98 54 02 19 6C 79 94 03 09 6F 69 64 04 ?? ?? ?? ?? ?? ?? ?? ?? 54 01 06 6E 05 F3 24 23 42 34",
    "02-40 case 0.6_9F39 (NEO2)": "9F 39 01 91",
    "02-40 case 0.6_DF30 (NEO2)": "FF EE 01 ?? DF EE 30 01 00",
    "02-40 case 0.6_DFEE26 (NEO2)": "DF EE 26 02 F3 01",
}
# Commands and timeouts (same as in ST103.txt), used if SendCommand fails
TID_COMMANDS = {
    "C7-33": ("IDG", "C7 33", 1000),
    "0-use AES to encrypt (C7-32)": ("IDG", "C7 32 01", 3000),
    "Get Data Encryption (C7-37)": ("IDG", "C7 37", 1000),
    "Enable Data Encryption (C7-36)": ("IDG", "C7 36 03", 3000),
    "Erase All Key (83-00)": ("IDG", "83 00", 2000),
    "Load Plaintext Key - command 1 (80-00)": ("IDG", "80 00 30 45 43 36 30 46 33 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 39 43 30 37 41 39 39 31 44 43 38 30 33 34 45 43 31 32 45 31 36 39 43 30 44 35 34 35 35 44 45 41 32 39 34 35 31 34 32 34 37 38 30 38 30 35 36 38 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext Key - command 2 (80-00)": ("IDG", "80 00 31 34 43 45 32 35 35 35 31 34 37 45 43 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 46 35 30 36 46 36 41 33 44 34 30 38 39 39 45 30 35 35 42 42 35 42 39 45 33 41 44 44 36 30 30 42 38 38 35 33 32 37 37 39 32 32 34 36 30 39 32 36 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Encrypted KPK (80-01)": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 43 44 32 46 43 43 36 44 37 39 32 44 33 42 32 34 46 30 38 33 37 42 30 33 32 44 30 38 36 38 46 45 43 39 46 44 44 43 39 43 32 36 33 31 31 35 46 30 44 43 43 34 42 44 42 35 37 43 36 30 33 43 34 32 46 34 41 35 30 34 34 39", 2000),
    "Enter DUKPT Key (81-00)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 39 34 34 38 36 43 33 31 36 38 43 41 31 46 42 34 41 38 30 39 45 36 33 39 46 46 39 43 33 42 37 32 36 45 32 34 37 43 35 39 30 42 32 32 38 43 35 44 32 32 36 35 30 46 36 36 39 37 45 38 34 37 41 32 46 38 41 32 37 33 39 33", 2000),
    "poll on demand": ("IDG", "01 01 01", 3000),
    "burst mode off": ("IDG", "04 00 FF F7 01 00", 5000),
    "burst mode off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 3000),
    "04-00 DFEF4B = 12 00 00": ("IDG", "04 00 DF EF 4B 03 12 00 00", 5000),
    "C7-65 set private key": ("IDG", "C7 65 00 00 00 01 82 6D 17 E5 07 67 B1 65 B0 E4 D9 E3 32 F8 D1 D1 E2 02 24 28 4F B4 DA F1 E5 0A 03 24 6E 70 79 7D", 3000),
    "case 1.1": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 1.1 (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "02-40 case 1.1": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 02 DF ED 28 01 00", 5000),
    "case 3.1": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 01 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 3.1 (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 01 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "02-40 case 3.1": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 0A DF ED 28 01 00", 5000),
    "case 5.1": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 5.1 (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 01 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "02-40 case 5.1": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 81 B8 DF EF 1A 01 06 DF EF 1B 81 AE 14 03 67 73 73 72 94 03 05 6F 69 64 04 98 76 67 89 54 03 56 73 75 67 01 99 01 19 03 54 73 75 74 02 65 6E 52 65 77 61 72 64 20 50 72 6F 67 72 61 6D 20 41 70 70 6C 69 65 64 59 01 2C 03 54 73 75 64 02 65 6E 31 30 20 70 6F 69 6E 74 73 20 68 61 76 65 20 62 65 65 6E 20 61 64 64 65 64 20 74 6F 20 79 6F 75 72 20 61 63 63 6F 75 6E 74 54 03 3B 6E 73 72 01 99 01 15 03 54 6E 73 74 02 65 6E 4D 79 20 6C 6F 79 61 6C 74 79 20 70 72 6F 67 72 61 6D 59 01 15 03 55 6E 73 75 00 65 78 61 6D 70 6C 65 2E 63 6F 6D 2F 76 61 6C 75 61 62 6C 65", 5000),
    "case 0.6": ("IDG", "04 03 FF E4 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "case 0.6 (NEO2)": ("IDG", "04 03 DF EE 2D 01 8E DF EE 3B 04 00 BC 61 4E DF EE 3C 00 DF EE 3D 00 DF EF 25 00 DF ED 01 00 DF ED 02 05 00 00 00 00 04 DF ED 03 01 00 DF ED 04 01 01 DF ED 05 01 01 DF ED 06 01 00 DF ED 07 01 00", 5000),
    "02-40 case 0.6": ("IDG", "02 40 30 9F 02 06 00 00 00 00 00 01 9C 01 00 FF EE 08 0A DF EF 1A 01 01 DF ED 28 01 00", 5000),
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


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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
c = ""
t = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: ST103")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if readerType != "NEO2":
    if result:
        log("--- 0-use AES to encrypt (C7-32)")
        send("0-use AES to encrypt (C7-32)")
        result = wait("C7 00", 3000)

    if result:
        log("--- Enable Data Encryption  (C7-36)")
        send("Enable Data Encryption  (C7-36)")
        result = wait("C7 00", 3000)

    if result:
        log("--- Erase All Key (83-00)")
        send("Erase All Key (83-00)")
        result = wait("83-00 ok resp", 2000)
        pause(1000)

        if result:
            log("--- Load KPK")
            send("Load Plaintext Key - command 1 (80-00)")
            result = wait("80-xx ok resp", 2000)
            pause(500)

            if result:
                send("Load Plaintext Key - command 2  (80-00)")
                result = wait("80-xx ok resp", 2000)
                pause(500)

                if result:
                    send("Load Encrypted KPK (80-01)")
                    result = wait("80-xx ok resp", 2000)
                    pause(500)

                    if result:
                        log("--- Load DUKPT key")
                        send("Enter DUKPT Key (81-00)")
                        result = wait("81-xx ok resp", 2000)
                        pause(300)
else:
    if result:
        log("--- C7-33, data key = AES type")
        send("C7-33")
        result = wait("C7-33 resp = AES", 1000)
        pause(500)
        log("--- C7-37, Get Data Encryption = 03")
        send("Get Data Encryption (C7-37)")
        result = wait("C7-37 resp", 1000)
        pause(500)

    if not result:
        log("Please load data key (AES) & enable encryption (03) by manual first...")

if result:
    log("--- Poll on demand")
    send("poll on demand")
    result = wait("01-01 resp 00", 3000)
    pause(600)

if result:
    log("--- Burst mode off *** %s" % readerType)

    if readerType != "NEO2":
        send("burst mode off")
    else:
        send("burst mode off (NEO2)")
    result = wait("04-00 resp 00", 3000)
    pause(600)

if result:
    log("--- C7-65 set private key")
    send("C7-65 set private key")
    result = wait("C7 00", 3000)
    pause(1000)

if result:
    for t in range(1, 5):
        if t == 1:
            c = "case 1.1"

        if t == 2:
            c = "case 3.1"

        if t == 3:
            c = "case 5.1"

        if t == 4:
            c = "case 0.6"

        if result:
            log("--- %s >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>" % c)

            if readerType != "NEO2":
                send(c)
            else:
                send("%s (NEO2)" % c)
            result = wait("04-00 resp 00", 5000)

        if result:
            message("Click OK --> Tap phone (Merchant APP: %s)" % c)
            log("--- 02-40 %s" % c)
            send("02-40 %s" % c)

            if readerType != "NEO2":
                result = wait("02-40 %s" % c, 6000)
                pause(1000)

                if t == 4:
                    if result:
                        result = wait("02-40 %s_56/ 9F6B" % c, 2000)

                    if result:
                        result = wait("02-40 %s_FFEE08" % c, 2000)

                    if result:
                        result = wait("02-40 %s_9F39" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DF30" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DFEE26" % c, 2000)
            else:
                result = wait("02-40 %s (NEO2)" % c, 6000)
                pause(1000)

                if t == 4:
                    if result:
                        result = wait("02-40 %s_56/ 9F6B (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_FFEE08 (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_9F39 (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DF30 (NEO2)" % c, 2000)

                    if result:
                        result = wait("02-40 %s_DFEE26 (NEO2)" % c, 2000)

if not result:
    fail("Final result = FAILED")
summary()
