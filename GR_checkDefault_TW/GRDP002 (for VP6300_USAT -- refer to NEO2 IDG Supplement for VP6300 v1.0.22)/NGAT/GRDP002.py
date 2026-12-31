# GRDP002
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Commands (same as in GRDP002.txt)
COMMANDS = {
    "Get Params (03-02)": "03 02",
    "Get all Groups (03-06) Group 0": "03 06 DF EE 2D 01 00",
    "Get all Groups (03-06) Group 90": "03 06 DF EE 2D 01 90",
    "Get all Groups (03-06) Group 80": "03 06 DF EE 2D 01 80",
    "Get all Groups (03-06) Group A0": "03 06 DF EE 2D 01 A0",
    "Get all Groups (03-06) Group B0": "03 06 DF EE 2D 01 B0",
    "Get all Groups (03-06) Group C0": "03 06 DF EE 2D 01 C0",
    "Get all Groups (03-06) Group 8E": "03 06 DF EE 2D 01 8E",
    "Get all AIDs (03-05)": "03 05",
}

# Expected replies
RX = {
    "9C resp g0": "9C 01 00",
    "9F02 resp g0": "9F 02 06 00 00 00 00 00 01",
    "9F53 resp g0": "9F 53 01 00",
    "DFEE0C resp g0": "DF EE 0C 01 02",
    "DFEE0F resp g0": "DF EE 0F 01 01",
    "DFEE28 resp g0": "DF EE 28 03 00 08 E8",
    "DFEE29 resp g0": "DF EE 29 03 00 68 E8",
    "DFEE64 resp g0": "DF EE 64 01 00",
    "DFEF06 resp g0": "DF EF 06 01 00",
    "DFEF07 resp g0": "DF EF 07 01 00",
    "DFEE68 resp g0": "DF EE 68 01 01",
    "DFEE6A resp g0": "DF EE 6A 01 01",
    "DFEE75 resp g0": "DF EE 75 03 00 30 00",
    "DFEE7C resp g0": "DF EE 7C 01 00",
    "DFEE7F resp g0": "DF EE 7F 01 00",
    "DFEE44 resp g0": "DF EE 44 02 05 FF",
    "DFEE35 resp g0": "DF EE 35 03 01 07 01",
    "DF8126 resp g0": "DF 81 26 06 00 00 00 00 20 00",
    "DFEE7E resp g0": "DF EE 7E 01 00",
    "DFEE1C resp g0": "DF EE 1C 01 03",
    "DF8122 resp g0": "DF 81 22 05 00 00 00 00 00",
    "DF8120 resp g0": "DF 81 20 05 00 00 00 00 00",
    "DF8121 resp g0": "DF 81 21 05 00 00 00 00 00",
    "DF812D resp g0": "DF 81 2D 03 00 00 13",
    "DF8130 resp g0": "DF 81 30 01 0D",
    "DFED18 resp g0": "DF ED 18 01 01",
    "DFEE1D resp g0": "DF EE 1D 05 04 04 2A 0C 31",
    "DFEE3B resp g0": "DF EE 3B 04 00 BC 61 4E",
    "DFEF36 resp g0": "DF EF 36 04 00 00 00 00",
    "DFEF4B resp g0": "DF EF 4B 03 12 00 00",
    "DFEF3D resp g0": "DF EF 3D 01 00",
    "DFEF29 resp g0": "DF EF 29 02 00 00",
    "DFEE37 resp g0": "DF EE 37 01 03",
    "DFEE38 resp g0": "DF EE 38 01 00",
    "DFEF04 resp g0": "DF EF 04 01 0F",
    "DFED59 resp g0": "DF ED 59 01 01",
    "DFED7C resp g0": "DF ED 7C 04 DF FF 00 02",
    "DFED46 resp g0": "DF ED 46 01 09",
    "DFEF72 resp g0": "DF EF 72 01 00",
    "9A resp g80": "9A 03",
    "9C resp g80": "9C 01 00",
    "5F2A resp g80": "5F 2A 02 08 40",
    "5F36 resp g80": "5F 36 01 02",
    "5F57 resp g80": "5F 57 00",
    "9F01 resp g80": "9F 01 00",
    "9F02 resp g80": "9F 02 06 00 00 00 00 01 00",
    "9F03 resp g80": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp g80": "9F 09 02 00 02",
    "9F15 resp g80": "9F 15 02 11 11",
    "9F16 resp g80": "9F 16 00",
    "9F1A resp g80": "9F 1A 02 08 40",
    "9F1C resp g80": "9F 1C 00",
    "9F1D resp g80": "9F 1D 08 08 FF 80 00 00 00 00 00",
    "9F1E resp g80": "9F 1E 08 30 30 30 30 30 30 30 30",
    "9F35 resp g80": "9F 35 01 25",
    "9F40 resp g80": "9F 40 05 00 00 00 00 00",
    "9F4E resp g80": "9F 4E 00",
    "9F53 resp g80": "9F 53 01 01",
    "9F6D resp g80": "9F 6D 02 00 01",
    "9F7E resp g80": "9F 7E 00",
    "DFEE28 resp g80": "DF EE 28 03 00 08 E8",
    "DFEE29 resp g80": "DF EE 29 03 00 68 E8",
    "DFEE60 resp g80": "DF EE 60 00",
    "DFEE62 resp g80": "DF EE 62 00",
    "DFEE63 resp g80": "DF EE 63 00",
    "DFEE34 resp g80": "DF EE 34 06 00 00 00 01 00 00",
    "DFEE6B resp g80": "DF EE 6B 08 30 30 30 30 30 30 30 30",
    "DF8108 resp g80": "DF 81 08 00",
    "DF8109 resp g80": "DF 81 09 00",
    "DF810A resp g80": "DF 81 0A 00",
    "DF810D resp g80": "DF 81 0D 00",
    "DF8126 resp g80": "DF 81 26 06 00 00 00 05 00 00",
    "DFEE37 resp g80": "DF EE 37 01 03",
    "DFEE38 resp g80": "DF EE 38 01 00",
    "DF8122 resp g80": "DF 81 22 05 F4 50 84 80 0C",
    "DF8120 resp g80": "DF 81 20 05 F4 50 84 80 0C",
    "DF8121 resp g80": "DF 81 21 05 00 00 00 00 00",
    "DF8117 resp g80": "DF 81 17 01 00",
    "DF8118 resp g80": "DF 81 18 01 00",
    "DF8119 resp g80": "DF 81 19 01 08",
    "DF811A resp g80": "DF 81 1A 03 9F 6A 04",
    "DF811B resp g80": "DF 81 1B 01 80",
    "DF811C resp g80": "DF 81 1C 02 00 00",
    "DF811D resp g80": "DF 81 1D 01 00",
    "DF811E resp g80": "DF 81 1E 01 10",
    "DF811F resp g80": "DF 81 1F 01 08",
    "DF8123 resp g80": "DF 81 23 06 00 00 00 00 00 00",
    "DF8124 resp g80": "DF 81 24 06 00 00 00 05 00 00",
    "DF8125 resp g80": "DF 81 25 06 00 00 00 05 00 00",
    "DF812C resp g80": "DF 81 2C 01 00",
    "DFEE0F resp g80": "DF EE 0F 01 01",
    "DFEF0F resp g80": "DF EF 0F 01 01",
    "9C resp g90": "9C 01 00",
    "5F2A resp g90": "5F 2A 02 08 40",
    "5F36 resp g90": "5F 36 01 02",
    "9F02 resp g90": "9F 02 06 00 00 00 00 15 00",
    "9F03 resp g90": "9F 03 06 00 00 00 00 00 00",
    "9F1B resp g90": "9F 1B 04 00 00 00 00",
    "9F33 resp g90": "9F 33 03 00 08 E8",
    "9F35 resp g90": "9F 35 01 25",
    "9F66 resp g90": "9F 66 04 20 00 40 00",
    "DFEE67 resp g90": "DF EE 67 03 02 00 00",
    "DFEE34 resp g90": "DF EE 34 06 00 00 00 01 00 00",
    "DFEE35 resp g90": "DF EE 35 03 01 C7 03",
    "DF8126 resp g90": "DF 81 26 06 00 00 00 00 60 00",
    "DF8122 resp g90": "DF 81 22 05 F8 50 AC 58 00",
    "DF8120 resp g90": "DF 81 20 05 F8 50 AC A0 00",
    "DF8121 resp g90": "DF 81 21 05 00 00 00 00 00",
    "9A resp gA0": "9A 03",
    "9C resp gA0": "9C 01 00",
    "5F2A resp gA0": "5F 2A 02 08 40",
    "5F36 resp gA0": "5F 36 01 02",
    "9F02 resp gA0": "9F 02 06 00 00 00 00 00 01",
    "9F03 resp gA0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp gA0": "9F 09 02 00 01",
    "9F15 resp gA0": "9F 15 02 41 12",
    "9F1A resp gA0": "9F 1A 02 08 40",
    "9F1B resp gA0": "9F 1B 04 00 00 00 00",
    "9F33 resp gA0": "9F 33 03 60 88 88",
    "9F35 resp gA0": "9F 35 01 25",
    "9F4E resp gA0": "9F 4E 10 52 61 69 6C 77 61 79 20 4F 70 65 72 61 74 6F 72",
    "9F6D resp gA0": "9F 6D 01 C0",
    "9F6E resp gA0": "9F 6E 04 58 80 00 00",
    "DFEE34 resp gA0": "DF EE 34 06 00 00 00 00 15 00",
    "DFEE35 resp gA0": "DF EE 35 03 00 07 03",
    "DF8126 resp gA0": "DF 81 26 06 00 00 00 00 10 00",
    "DF8122 resp gA0": "DF 81 22 05 DE 00 FC 98 00",
    "DF8120 resp gA0": "DF 81 20 05 DC 50 FC 98 00",
    "DF8121 resp gA0": "DF 81 21 05 00 10 00 00 00",
    "DFED7F resp gA0": "DF ED 7F 12 00 00 00 00 00 00 00 00 00 00 15 00 00 00 00 00 10 00",
    "DFEE0F resp gA0": "DF EE 0F 01 01",
    "DFEF53 resp gA0": "DF EF 53 FF 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 07 00 00 00 00 00 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 03 00 00 00 00 00 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "DFEE5C resp gA0": "DF EE 5C 04 01 50 00 00",
    "DFEF19 resp gA0": "DF EF 19 04 00 00 00 3C",
    "9C resp gB0": "9C 01 00",
    "5F2A resp gB0": "5F 2A 02 08 40",
    "5F36 resp gB0": "5F 36 01 02",
    "9F02 resp gB0": "9F 02 06 00 00 00 00 02 00",
    "9F03 resp gB0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp gB0": "9F 09 02 01 00",
    "9F1A resp gB0": "9F 1A 02 08 40",
    "9F1B resp gB0": "9F 1B 04 00 00 00 00",
    "9F33 resp gB0": "9F 33 03 00 08 08",
    "9F35 resp gB0": "9F 35 01 25",
    "9F66 resp gB0": "9F 66 04 A0 00 C0 00",
    "DFEE74 resp gB0": "DF EE 74 01 03",
    "DFEE34 resp gB0": "DF EE 34 06 00 00 00 03 00 00",
    "DFEE35 resp gB0": "DF EE 35 03 03 07 01",
    "DF8126 resp gB0": "DF 81 26 06 00 00 00 00 20 00",
    "DF8122 resp gB0": "DF 81 22 05 FC E0 9C F8 00",
    "DF8120 resp gB0": "DF 81 20 05 DC 00 00 20 00",
    "DF8121 resp gB0": "DF 81 21 05 01 10 00 00 00",
    "DF8123 resp gB0": "DF 81 23 06 00 00 00 00 00 00",
    "DF8124 resp gB0": "DF 81 24 06 00 00 00 03 00 00",
    "9C resp gC0": "9C 01 00",
    "5F2A resp gC0": "5F 2A 02 01 24",
    "5F36 resp gC0": "5F 36 01 02",
    "9F02 resp gC0": "9F 02 06 00 00 00 00 02 00",
    "9F03 resp gC0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp gC0": "9F 09 02 00 02",
    "9F1A resp gC0": "9F 1A 02 01 24",
    "9F1B resp gC0": "9F 1B 04 00 00 00 00",
    "9F33 resp gC0": "9F 33 03 00 08 C8",
    "9F35 resp gC0": "9F 35 01 24",
    "9F58 resp gC0": "9F 58 01 03",
    "9F59 resp gC0": "9F 59 03 90 07 00",
    "9F5A resp gC0": "9F 5A 01 00",
    "9F5D resp gC0": "9F 5D 06 00 00 00 00 50 00",
    "9F5E resp gC0": "9F 5E 02 00 00",
    "9F5F resp gC0": "9F 5F 06 00 00 00 00 00 00",
    "DFEE2A resp gC0": "DF EE 2A 06 00 00 00 00 50 00",
    "DFEE2B resp gC0": "DF EE 2B 01 32",
    "DFEE2C resp gC0": "DF EE 2C 01 0A",
    "DFEE34 resp gC0": "DF EE 34 06 00 00 00 01 00 00",
    "DF8126 resp gC0": "DF 81 26 06 00 00 00 00 80 00",
    "DF8122 resp gC0": "DF 81 22 05 00 00 00 00 00",
    "DF8120 resp gC0": "DF 81 20 05 00 00 00 00 00",
    "DF8121 resp gC0": "DF 81 21 05 00 00 00 00 00",
    "DF8124 resp gC0": "DF 81 24 06 00 00 00 00 80 00",
    "DFEF56 resp gC0": "DF EF 56 01 03",
    "DFEE3B resp g8E": "DF EE 3B 04 00 BC 61 4E",
    "DFED02 resp g8E": "DF ED 02 05 00 00 00 00 01",
    "DFED04 resp g8E": "DF ED 04 01 01",
    "DFED05 resp g8E": "DF ED 05 01 01",
    "DFED27 resp g8E": "DF ED 27 01 0D",
    "American Express": "DF EE 2D 01 A0 9F 06 06 A0 00 00 00 25 01 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 06 04 00 A0 04 01 A0 DF EE 59 01 04",
    "MasterCard Credit/Debit (Global)": "DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 4D 01 74 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0C 02 00 80 02 01 80 02 09 80 02 17 80 DF EE 59 01 02",
    "Maestro (Debit)": "DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 30 60 DF EE 4B 01 01 DF EE 4D 01 74 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 80 02 01 80 02 09 80 02 17 80 02 20 80 DF EE 59 01 02",
    "VISA Debit/Credit (Classic)": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 03 00 90 03 01 90 03 20 90 03 09 90 DF EE 59 01 03",
    "VISA Electron": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 20 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10",
    "VISA Interlink": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 30 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10",
    "JCB J Smart Credit": "DF EE 2D 01 D0 9F 06 07 A0 00 00 00 65 10 10 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 05 00 D0 05 01 D0 05 09 D0 05 20 D0 DF EE 59 01 05",
    "Discover Expresspay (ZIP)": "DF EE 2D 01 B0 9F 06 07 A0 00 00 03 24 10 10 DF EE 4B 01 01 DF EE 2E 01 10",
    "INTERAC": "DF EE 2D 01 C0 9F 06 07 A0 00 00 02 77 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02",
    "Discover, Pulse D Pas": "DF EE 2D 01 B0 9F 06 07 A0 00 00 01 52 40 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 54 06 06 00 B0 06 09 B0 DF EE 4D 01 74 DF EE 59 01 06 DF EE 53 01 02",
    "VISA Plus": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 80 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10",
    "AppleVas": "DF EE 2D 01 00 9F 06 0A 4F 53 45 2E 56 41 53 2E 30 31 DF EE 4B 01 00 DF EE 2E 01 10 DF EE 53 01 06",
    "SmartTap": "DF EE 2D 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 DF EE 4B 01 00 DF EE 2E 01 10 DF EE 53 01 04",
}

replies = []         # replies of the last command
quiet_until = 0
received = ""        # everything received since clear_replies()
no_reply_since = None
watch = Stopwatch.StartNew()


GET_ALL_LIMIT_MS = 700   # 03-05 / 03-07: the (first) reply must come in less than 700 ms


def check_get_all_time(command, ms):
    # ms = time from the command to its first reply, None = no reply. Too slow = FAIL, the test goes on.
    text = command.replace(" ", "-") + ": "
    if ms is None:
        if not DL.bIsStopRun:
            fail(text + "no reply, limit: less than %d ms" % GET_ALL_LIMIT_MS)
    elif ms >= GET_ALL_LIMIT_MS:
        fail(text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))
    else:
        DL.SetWindowText("Green", text + "reply after %d ms, limit: less than %d ms" % (ms, GET_ALL_LIMIT_MS))


def send(name, timeout_ms):
    # SendIOCommand is used because SendCommand can fail after a command without reply
    global received, no_reply_since, quiet_until
    start = now_ms()
    DL.SendIOCommand("IDG", COMMANDS[name], timeout_ms, 1)
    del replies[:]
    if now_ms() - start < timeout_ms:       # else: no reply, the slots still hold the previous one
        read_replies()
    if COMMANDS[name] in ("03 05", "03 07"):
        check_get_all_time(COMMANDS[name], answer_time(start, timeout_ms))
    received += " " + " ".join(replies)
    if replies:
        no_reply_since = None
        quiet_until = 0
    else:
        DL.SetWindowText("Orange", "[" + name + "] no response")
        no_reply_since = start
        quiet_until = now_ms() + 3000


def answer_time(start, timeout_ms):
    # Time from the command to its first answer in ms, None = no answer.
    # A display message (61-01) can come first: listen for the answer.
    if [1 for reply in replies if reply[30:35] != "61 01"]:
        return DL.nSpentTime
    while not DL.bIsStopRun and now_ms() - start < timeout_ms:
        reply = poll(100)
        if reply:
            replies.append(reply)
            if reply[30:35] != "61 01":
                return now_ms() - start
        else:
            time.sleep(0.01)
    return None


def wait(name, limit_ms):
    # 1 = expected reply received since clear_replies(), 0 = not.
    # Keeps listening for limit_ms; after a send without reply the time already waited counts.
    global received
    end = (now_ms() if no_reply_since is None else no_reply_since) + limit_ms
    while not matches(received, RX[name]):
        if now_ms() >= end:
            DL.SetWindowText("Orange", "[" + name + "] not received (" + str(limit_ms) + " ms)")
            return 0
        reply = poll(100)
        if reply:
            received += " " + reply
            replies.append(reply)
        else:
            time.sleep(0.01)
    DL.SetWindowText("Green", "[" + name + "] received")
    return 1


def read_replies():
    # Copy the replies of the last command from NGAT
    for i in range(10):
        try:
            reply = str(DL.Get_RXResponse(i) or "")
        except Exception:
            break
        if not reply.strip():
            break
        replies.append(" ".join(reply.upper().split()))


def poll(ms):
    # Read a frame that arrived without a new command (after a message box, a card ...)
    try:
        reply = DL.GetResponse(ms)
    except Exception:
        reply = ""
    reply = spaced(reply) if reply else ""
    if reply:
        DL.SetWindowText("Black", "RX (no command sent): " + reply)
    return reply


def clear_replies():
    # Frames that already arrived do not count any more
    global received
    for i in range(20):
        if not poll(50):
            break
    received = ""


def message(text, title=""):
    global no_reply_since
    left = quiet_until - now_ms()
    if left > 0:
        time.sleep(left / 1000.0)       # NGAT can lose a frame right after "Get Response Failed"
    DL.ShowMessageBox(title, text, 0)
    no_reply_since = None               # the operator did something: listen the full time again
    return 1


def log(text):
    for line in text.splitlines():
        if line.strip():
            DL.SetWindowText("Black", line)


def fail(text):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + text)


def pause(ms):
    time.sleep(ms / 1000.0)


def summary():
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


def spaced(reply):
    # GetResponse gives "5669..." : change it to "56 69 ..."
    return " ".join(re.findall("..", "".join(str(reply).upper().split())))


def now_ms():
    return watch.Elapsed.TotalMilliseconds


def matches(reply, pattern):
    return pattern in reply


def group0():
    global errorCounter, result
    result = wait("9C resp g0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F02 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F53 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F53 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE0C resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE0C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE0F resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE0F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE28 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE28 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE29 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE29 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE64 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE64 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF06 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF06 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF07 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF07 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE68 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE68 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE6A resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE6A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE75 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE75 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE7C resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE7C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE7F resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE7F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE44 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE44 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE35 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8126 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE7E resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE7E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE1C resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE1C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8122 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8120 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8121 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF812D resp g0", 300)
    if not result:
        log("***Parameter Tag DF812D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8130 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8130 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED18 resp g0", 300)
    if not result:
        log("***Parameter Tag DFED18 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE1D resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE1D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE3B resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE3B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF36 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF36 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF4B resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF4B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF3D resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF3D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF29 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF29 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE37 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE37 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE38 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE38 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF04 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF04 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED59 resp g0", 300)
    if not result:
        log("***Parameter Tag DFED59 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED7C resp g0", 300)
    if not result:
        log("***Parameter Tag DFED7C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED46 resp g0", 300)
    if not result:
        log("***Parameter Tag DFED46 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF72 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF72 is missing match.")
        errorCounter = errorCounter + 1


# =====================================================================
#  Converted from GRDP002.pts
# =====================================================================
result = 1
errorCounter = 0
notify = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GRDP002")
try:
    message("Must load F/W via J-Link before running this case. Click OK to start test.")
    notify = 1
    clear_replies()
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", 5000)
    pause(1000)
    group0()
    clear_replies()
    log("--- Get all Groups (03-06) Group 0")
    send("Get all Groups (03-06) Group 0", 5000)
    pause(1000)
    group0()
    clear_replies()
    log("--- Get all Groups (03-06) Group 80")
    send("Get all Groups (03-06) Group 80", 1000)
    pause(1000)
    result = wait("9A resp g80", 300)
    if not result:
        log("***Parameter Tag 9A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9C resp g80", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F2A resp g80", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F36 resp g80", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F57 resp g80", 300)
    if not result:
        log("***Parameter Tag 5F57 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F01 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F01 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F02 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F03 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F09 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F15 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F15 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F16 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F16 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1A resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1C resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1D resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1E resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F35 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F40 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F40 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F4E resp g80", 300)
    if not result:
        log("***Parameter Tag 9F4E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F53 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F53 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F6D resp g80", 300)
    if not result:
        log("***Parameter Tag 9F6D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F7E resp g80", 300)
    if not result:
        log("***Parameter Tag 9F7E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE28 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE28 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE29 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE29 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE60 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE60 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE62 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE62 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE63 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE63 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE34 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE6B resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE6B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8108 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8108 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8109 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8109 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF810A resp g80", 300)
    if not result:
        log("***Parameter Tag DF810A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF810D resp g80", 300)
    if not result:
        log("***Parameter Tag DF810D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8126 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE37 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE37 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE38 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE38 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8122 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8120 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8121 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8117 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8117 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8118 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8118 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8119 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8119 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF811A resp g80", 300)
    if not result:
        log("***Parameter Tag DF811A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF811B resp g80", 300)
    if not result:
        log("***Parameter Tag DF811B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF811C resp g80", 300)
    if not result:
        log("***Parameter Tag DF811C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF811D resp g80", 300)
    if not result:
        log("***Parameter Tag DF811D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF811E resp g80", 300)
    if not result:
        log("***Parameter Tag DF811E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF811F resp g80", 300)
    if not result:
        log("***Parameter Tag DF811F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8123 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8123 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8124 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8124 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8125 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8125 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF812C resp g80", 300)
    if not result:
        log("***Parameter Tag DF812C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE0F resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE0F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF0F resp g80", 300)
    if not result:
        log("***Parameter Tag DFEF0F is missing match.")
        errorCounter = errorCounter + 1
    clear_replies()
    log("--- Get all Groups (03-06) Group 90")
    send("Get all Groups (03-06) Group 90", 1000)
    pause(1000)
    result = wait("9C resp g90", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F2A resp g90", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F36 resp g90", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F02 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F03 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1B resp g90", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F33 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F35 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F66 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F66 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE67 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEE67 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE34 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE35 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8126 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8122 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8120 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8121 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    clear_replies()
    log("--- Get all Groups (03-06) Group A0")
    send("Get all Groups (03-06) Group A0", 1000)
    pause(1000)
    result = wait("9A resp gA0", 300)
    if not result:
        log("***Parameter Tag 9A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9C resp gA0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F2A resp gA0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F36 resp gA0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F02 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F03 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F09 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F15 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F15 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1A resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1B resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F33 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F35 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F4E resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F4E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F6D resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F6D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F6E resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F6E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE34 resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE35 resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8126 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8122 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8120 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8121 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED7F resp gA0", 300)
    if not result:
        log("***Parameter Tag DFED7F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE0F resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEE0F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF53 resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEF53 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE5C resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEE5C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF19 resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEF19 is missing match.")
        errorCounter = errorCounter + 1
    clear_replies()
    log("--- Get all Groups (03-06) Group B0")
    send("Get all Groups (03-06) Group B0", 1000)
    pause(1000)
    result = wait("9C resp gB0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F2A resp gB0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F36 resp gB0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F02 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F03 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F09 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1A resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1B resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F33 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F35 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F66 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F66 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE74 resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEE74 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE34 resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE35 resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8126 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8122 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8120 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8121 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8123 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8123 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8124 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8124 is missing match.")
        errorCounter = errorCounter + 1
    clear_replies()
    log("--- Get all Groups (03-06) Group C0")
    send("Get all Groups (03-06) Group C0", 1000)
    pause(1000)
    result = wait("9C resp gC0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F2A resp gC0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("5F36 resp gC0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F02 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F03 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F09 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1A resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F1B resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F33 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F35 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F58 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F58 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F59 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F59 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F5A resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F5D resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5D is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F5E resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5E is missing match.")
        errorCounter = errorCounter + 1
    result = wait("9F5F resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5F is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE2A resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE2A is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE2B resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE2B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE2C resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE2C is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEE34 resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8126 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8122 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8120 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8121 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DF8124 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8124 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFEF56 resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEF56 is missing match.")
        errorCounter = errorCounter + 1
    clear_replies()
    log("--- Get all Groups (03-06) Group 8E")
    send("Get all Groups (03-06) Group 8E", 1000)
    pause(1000)
    result = wait("DFEE3B resp g8E", 300)
    if not result:
        log("***Parameter Tag DFEE3B is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED02 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED02 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED04 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED04 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED05 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED05 is missing match.")
        errorCounter = errorCounter + 1
    result = wait("DFED27 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED27 is missing match.")
        errorCounter = errorCounter + 1
    clear_replies()
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", 1000)
    pause(1000)
    result = wait("American Express", 500)
    if not result:
        log("***American Express resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("MasterCard Credit/Debit (Global)", 500)
    if not result:
        log("***MasterCard Credit/Debit (Global) resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("Maestro (Debit)", 500)
    if not result:
        log("***Maestro (Debit) resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("VISA Debit/Credit (Classic)", 500)
    if not result:
        log("***VISA Debit/Credit (Classic) resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("VISA Electron", 500)
    if not result:
        log("***VISA Electron resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("VISA Interlink", 500)
    if not result:
        log("***VISA Interlink resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("JCB J Smart Credit", 500)
    if not result:
        log("***JCB J Smart Credit resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("Discover Expresspay (ZIP)", 500)
    if not result:
        log("***Discover Expresspay (ZIP) resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("INTERAC", 500)
    if not result:
        log("***INTERAC resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("Discover, Pulse D Pas", 500)
    if not result:
        log("***Discover, Pulse D Pas resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("VISA Plus", 500)
    if not result:
        log("***VISA Plus resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("AppleVas", 500)
    if not result:
        log("***AppleVas resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("SmartTap", 500)
    if not result:
        log("***SmartTap resp is missing match.")
        errorCounter = errorCounter + 1
    result = wait("Discover, Pulse D Pas", 500)
    if not result:
        log("***Discover, Pulse D Pas resp is missing match.")
        errorCounter = errorCounter + 1
    if errorCounter:
        log("\r\n\r\nFound %s errors in testing. Please check the log file for details." % errorCounter)
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
