# CR071: converted from CR071.pts
# The commands and their timeouts are in CR071.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "erase key ok": "56 69 56 4F 74 65 63 68 32 00 83 00 00 00 22 03",
    "set dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 00 86 6E",
    "get dukpt type": "56 69 56 4F 74 65 63 68 32 00 C7 00 00 01 00",
    "load kpk ok": "56 69 56 4F 74 65 63 68 32 00 80 00 00 00 B9 DF",
    "dukpt ok": "56 69 56 4F 74 65 63 68 32 00 81 00 00 00 CF 6B",
    "91 00": "56 69 56 4F 74 65 63 68 32 00 91 00 00 00 D4 CC",
    "91 05": "56 69 56 4F 74 65 63 68 32 00 91 05 00 00",
    "C7-A2 resp": "30 81 86 02 01 01 31 81 80 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF",
    "C7-A2 resp cmd data 502 bytes": "30 82 01 F2 02 01 01 31 82 01 EB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF",
}
YES = 6
NO = 7
# Commands and timeouts (same as in CR071.txt), used if SendCommand fails
TID_COMMANDS = {
    "Erase All Keys": ("IDG", "83 00", 2000),
    "Load Plaintext KPK Component (the 1st)": ("IDG", "80 00 30 39 36 46 31 35 35 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 45 30 39 46 43 39 35 35 45 36 33 43 32 45 43 43 30 42 34 39 44 42 46 35 31 37 36 36 42 32 41 39 34 34 33 37 32 37 35 39 30 32 33 30 32 32 30 32 32 33 34 39 38 37 31 32 30 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load Plaintext KPK Component (the last)": ("IDG", "80 00 31 32 45 43 36 30 30 37 37 45 39 41 44 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 30 30 38 30 31 44 31 45 36 30 44 36 45 32 46 38 44 31 44 36 32 34 42 44 34 34 36 42 43 39 33 31 34 33 33 41 30 33 33 36 33 31 30 34 35 36 37 38 32 37 37 30 32 33 41 39 39 37 31 32 36 32 33 34 30 30 30 30 30 30 30 30", 2000),
    "Load KPK": ("IDG", "80 01 41 30 30 38 38 4B 30 54 44 30 30 4E 30 30 30 30 46 41 42 44 39 44 34 32 37 34 31 30 42 36 46 41 35 45 44 33 42 37 36 41 44 37 46 41 45 38 45 33 31 36 30 32 31 33 42 46 44 38 31 31 38 32 32 33 38 31 38 41 45 43 46 30 43 44 41 44 42 31 39 41 42 45 39 37 41 41 32 43", 2000),
    "Load DUKPT key (key index 5)": ("IDG", "81 00 05 41 30 31 31 32 44 30 54 45 30 30 4E 30 31 30 30 4B 53 31 38 36 32 39 39 34 39 30 31 32 43 30 30 30 34 36 30 30 30 30 31 37 39 46 43 30 31 36 44 31 34 46 34 35 42 39 41 33 37 46 37 32 42 44 35 41 35 37 37 41 43 35 33 34 37 36 42 31 35 35 34 32 45 39 42 39 30 46 35 36 32 46 36 37 36 35 30 45 46 35 33 43 34 44 39 45 42 41 36 39 35 39 46", 2000),
    "05-01 Cancel transaction": ("IDG", "05 01", 5000),
    "60-10 fallback": ("IDG", "60 10 01 00 78 00 78 9C 01 00 5F 57 01 00 9F 02 06 00 00 00 00 02 00 9F 03 06 00 00 00 00 00 00 5F 2A 02 08 40", 5000),
    "0-use TDES to encrypt (C7-32)": ("IDG", "C7 32 00", 2000),
    "Get account DUKPT encryption type (C7-33)": ("IDG", "C7 33", 2000),
    "Data Encryption Enable (C7-36)": ("IDG", "C7 36 03", 5000),
    "91-10 (JIRA#CS-3585) 4 BIN ranges": ("IDG", "91 10 89 00 30 81 86 02 01 01 31 81 80 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 00 00", 2000),
    "91-10 5 BIN ranges": ("IDG", "91 10 B4 00 30 81 B1 02 01 01 31 81 AB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 00 00", 2000),
    "C7-A2 Retrieve Get MSR Whitelist": ("IDG", "2C 51", 2000),
    "Clear MSR White List": ("IDG", "91 11", 5000),
    "91-10 (JIRA#CS-3890) cmd data 374 bytes": ("IDG", "91 10 76 01 30 82 01 72 02 01 01 31 82 01 6B 30 1F 13 01 41 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 05 F5 E0 FF 30 1F 13 01 42 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 05 F5 E0 FF 30 1F 13 01 43 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 05 F5 E0 FF 30 1F 13 01 44 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 05 F5 E0 FF 30 1F 13 01 45 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1F 13 01 46 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 05 F5 E0 FF 30 1F 13 01 47 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 05 F5 E0 FF 30 1F 13 01 48 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 05 F5 E0 FF 30 1F 13 01 49 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 05 F5 E0 FF 30 1F 13 01 4A 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 05 F5 E0 FF 30 1F 13 01 4B 30 0C 02 04 00 00 00 00 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 00 01 86 9F 00 00", 2000),
    "91-10 cmd data 502 bytes": ("IDG", "91 10 F6 01 30 82 01 F2 02 01 01 31 82 01 EB 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF 00 00", 2000),
    "91-10 cmd data 534 data (out of scope)": ("IDG", "91 10 16 02 30 82 02 12 02 01 01 31 82 02 0B 30 1E 13 00 30 0C 02 04 03 58 BE 90 02 04 00 00 00 00 30 0C 02 04 03 58 BE 90 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 98 F9 EC 02 04 00 00 00 00 30 0C 02 04 03 98 FA 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 83 B3 D4 02 04 00 00 00 00 30 0C 02 04 03 83 B4 37 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 02 FE 5D 10 02 04 00 00 00 00 30 0C 02 04 02 FE 5D 73 02 04 FF FF FF FF 30 29 13 0B 49 44 54 45 43 48 20 54 45 53 54 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 00 30 0C 02 04 03 E1 58 E0 02 04 00 00 00 7D 30 1E 13 00 30 0C 02 04 03 95 5B C0 02 04 00 00 00 00 30 0C 02 04 03 B5 49 F7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 B6 82 78 02 04 00 00 00 00 30 0C 02 04 03 B8 25 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BC B9 E0 02 04 00 00 00 00 30 0C 02 04 03 BE 8E 9F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 BF A0 10 02 04 00 00 00 00 30 0C 02 04 03 D6 AA 7F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 EF 14 80 02 04 00 00 00 00 30 0C 02 04 04 2C 1D 80 02 04 00 00 00 00 30 1E 13 00 30 0C 02 04 03 93 87 00 02 04 00 00 00 00 30 0C 02 04 03 95 34 AF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 7D FC 8C 02 04 00 00 00 00 30 0C 02 04 03 7D FC EF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 CF 14 40 02 04 00 00 00 00 30 0C 02 04 04 CF 3B 4F 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 04 2E E6 64 02 04 00 00 00 00 30 0C 02 04 04 2E E6 C7 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 05 5D 4A 80 02 04 00 00 00 00 30 0C 02 04 05 F5 E0 FF 02 04 FF FF FF FF 30 1E 13 00 30 0C 02 04 03 0E 8E C5 02 04 00 00 00 00 30 0C 02 04 03 0E 8E C5 02 04 FF FF FF FF 00 00", 2000),
}

replies = []         # replies of the last command
times = []           # response time of each reply, in ms
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    DL.SetWindowText("Black", text)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    global paused_ms
    paused_ms = paused_ms + ms
    time.sleep(ms / 1000.0)


def yes_no(text, title=""):
    # OK = Yes, Cancel = No
    if DL.ShowMessageBox(title, text, 0) == 1:
        return YES
    return NO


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
    del times[:]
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


def add_reply(reply, elapsed):
    # A display message (61-01) is not the answer to a command
    if reply[30:35] != "61 01":
        replies.append(reply)
        times.append(elapsed)


def read_replies(elapsed):
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        add_reply(" ".join(reply.upper().split()), elapsed)


def listen_for_answer():
    # Only display messages so far: the answer of the reader comes after them
    while not replies and not DL.bIsStopRun:
        if watch.Elapsed.TotalMilliseconds - sent_at >= reply_timeout_ms:
            break
        reply = read_frame(100)
        if reply:
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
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
    # plus the pauses of the script. A reply that takes longer is a failure.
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
            add_reply(reply, watch.Elapsed.TotalMilliseconds - sent_at)
        else:
            time.sleep(0.01)
    spent_ms = times[hits[count - 1]]
    if spent_ms > limit_ms:
        DL.SetWindowText("Red", "[%s] received in %d ms, limit %d ms => too slow" % (name, spent_ms, limit_ms))
        return 0
    DL.SetWindowText("Green", "[%s] received in %d ms (limit %d ms)" % (name, spent_ms, limit_ms))
    return 1


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


result = 1
readercheck = 0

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
DL.SetWindowText("Blue", "TEST CASE: CR071")
readercheck = yes_no("Does reader support MSR White List?")

if readercheck == YES:
    if result:
        log("--- 91-10 (JIRA#CS-3585) 4 BIN ranges")
        send("91-10 (JIRA#CS-3585) 4 BIN ranges")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- C7-A2 Retrieve Get MSR Whitelist")
        send("C7-A2 Retrieve Get MSR Whitelist")
        result = wait("C7-A2 resp", 2000)
        pause(500)

    if result:
        log("--- 91-10 5 BIN ranges")
        send("91-10 5 BIN ranges")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- 91-10 (JIRA#CS-3890) cmd data 374 bytes")
        send("91-10 (JIRA#CS-3890) cmd data 374 bytes")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- 91-10 cmd data 502 bytes")
        send("91-10 cmd data 502 bytes")
        result = wait("91 00", 2000)
        pause(500)

    if result:
        log("--- 91-10 cmd data 534 data (out of scope)")
        send("91-10 cmd data 534 data (out of scope)")
        result = wait("91 05", 2000)
        pause(500)

    if result:
        log("--- C7-A2 Retrieve Get MSR Whitelist")
        send("C7-A2 Retrieve Get MSR Whitelist")
        result = wait("C7-A2 resp cmd data 502 bytes", 2000)
        pause(500)
    send("Clear MSR White List")
    pause(500)
else:
    log("The reader did not support White List, Skip this case.")

if not result:
    fail("Final result = FAILED")
summary()
