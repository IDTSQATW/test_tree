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
    "Get all Groups (03-06) Group 80": "03 06 DF EE 2D 01 80",
    "Get all Groups (03-06) Group 90": "03 06 DF EE 2D 01 90",
    "Get all Groups (03-06) Group A0": "03 06 DF EE 2D 01 A0",
    "Get all Groups (03-06) Group B0": "03 06 DF EE 2D 01 B0",
    "Get all Groups (03-06) Group C0": "03 06 DF EE 2D 01 C0",
    "Get all Groups (03-06) Group 8E": "03 06 DF EE 2D 01 8E",
    "Get all AIDs (03-05)": "03 05",
}

# Expected replies
RX = {
    "5F2A resp g0": "5F 2A 02 08 40",
    "5F36 resp g0": "5F 36 01 02",
    "9C resp g0": "9C 01 00",
    "9F02 resp g0": "9F 02 06 00 00 00 00 00 01",
    "9F03 resp g0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp g0": "9F 09 02 00 02",
    "9F15 resp g0": "9F 15 02 00 00",
    "9F1A resp g0": "9F 1A 02 08 40",
    "9F40 resp g0": "9F 40 05 60 00 00 30 00",
    "9F4E resp g0": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "9F53 resp g0": "9F 53 01 00",
    "9F66 resp g0": "9F 66 04 30 00 40 00",
    "9F6D resp g0": "9F 6D 02 00 01",
    "9F7C resp g0": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "DF8120 resp g0": "DF 81 20 05 F8 50 AC A0 00",
    "DF8121 resp g0": "DF 81 21 05 00 00 00 00 00",
    "DF8122 resp g0": "DF 81 22 05 F8 50 AC F8 00",
    "DFED18 resp g0": "DF ED 18 01 01",
    "DFEE1C resp g0": "DF EE 1C 01 03",
    "DFEE28 resp g0": "DF EE 28 03 00 08 E8",
    "DFEE29 resp g0": "DF EE 29 03 00 68 E8",
    "DFEE34 resp g0": "DF EE 34 06 00 00 00 01 00 00",
    "DFEE35 resp g0": "DF EE 35 03 00 06 01",
    "DFEE36 resp g0": "DF EE 36 06 00 00 00 00 80 00",
    "DFEE37 resp g0": "DF EE 37 01 03",
    "DFEE38 resp g0": "DF EE 38 01 00",
    "DFEE44 resp g0": "DF EE 44 02 9D FF",
    "DFEE5C resp g0": "DF EE 5C 04 01 50 00 00",
    "DFEE6B resp g0": "DF EE 6B 08 00 00 00 00 00 00 00 00",
    "DFEE70 resp g0": "DF EE 70 01 00",
    "DFEE71 resp g0": "DF EE 71 02 00 00",
    "DFEE72 resp g0": "DF EE 72 02 00 00",
    "DFEE73 resp g0": "DF EE 73 02 00 00",
    "DFEE74 resp g0": "DF EE 74 01 00",
    "DFEE7E resp g0": "DF EE 7E 01 00",
    "DFEF29 resp g0": "DF EF 29 02 00 00",
    "DFEF72 resp g0": "DF EF 72 01 00",
    "5F57 resp g80": "5F 57 00",
    "9F01 resp g80": "9F 01 00",
    "9F09 resp g80": "9F 09 02 00 02",
    "9F15 resp g80": "9F 15 02 11 11",
    "9F16 resp g80": "9F 16 00",
    "9F1A resp g80": "9F 1A 02 08 40",
    "9F1C resp g80": "9F 1C 00",
    "9F1D resp g80": "9F 1D 08 6C FF 00 00 00 00 00 00",
    "9F1E resp g80": "9F 1E 08 30 30 30 30 30 30 30 30",
    "9F33 resp g80": "9F 33 00",
    "9F35 resp g80": "9F 35 01 22",
    "9F40 resp g80": "9F 40 05 00 00 00 00 00",
    "9F4E resp g80": "9F 4E 00",
    "9F53 resp g80": "9F 53 01 00",
    "9F6D resp g80": "9F 6D 02 00 01",
    "9F7E resp g80": "9F 7E 00",
    "DF60 resp g80": "DF 60 00",
    "DF62 resp g80": "DF 62 00",
    "DF63 resp g80": "DF 63 00",
    "DF8108 resp g80": "DF 81 08 00",
    "DF8109 resp g80": "DF 81 09 00",
    "DF810A resp g80": "DF 81 0A 00",
    "DF810D resp g80": "DF 81 0D 00",
    "DF8117 resp g80": "DF 81 17 01 00",
    "DF8118 resp g80": "DF 81 18 01 60",
    "DF8119 resp g80": "DF 81 19 01 08",
    "DF811A resp g80": "DF 81 1A 03 9F 6A 04",
    "DF811B resp g80": "DF 81 1B 01 20",
    "DF811C resp g80": "DF 81 1C 02 00 00",
    "DF811D resp g80": "DF 81 1D 01 00",
    "DF811E resp g80": "DF 81 1E 01 10",
    "DF811F resp g80": "DF 81 1F 01 08",
    "DF8120 resp g80": "DF 81 20 05 00 00 00 00 00",
    "DF8121 resp g80": "DF 81 21 05 00 00 00 00 00",
    "DF8122 resp g80": "DF 81 22 05 00 00 00 00 00",
    "DF8123 resp g80": "DF 81 23 06 00 00 00 01 00 00",
    "DF8124 resp g80": "DF 81 24 06 00 00 00 03 00 00",
    "DF8125 resp g80": "DF 81 25 06 00 00 00 05 00 00",
    "DF8126 resp g80": "DF 81 26 06 00 00 00 00 10 00",
    "DF812C resp g80": "DF 81 2C 01 00",
    "DFEE0F resp g80": "DF EE 0F 01 01",
    "DFEE37 resp g80": "DF EE 37 01 03",
    "DFEE38 resp g80": "DF EE 38 01 00",
    "DFEF46 resp g80": "DF EF 46 02 9F 41",
    "DFEF4E resp g80": "DF EF 4E 02 9F 41",
    "DFEF4F resp g80": "DF EF 4F 02 9F 41",
    "5F2A resp g90": "5F 2A 02 08 40",
    "5F36 resp g90": "5F 36 01 02",
    "9C resp g90": "9C 01 00",
    "9F02 resp g90": "9F 02 06 00 00 00 00 01 00",
    "9F03 resp g90": "9F 03 06 00 00 00 00 00 00",
    "9F1A resp g90": "9F 1A 02 08 40",
    "9F1B resp g90": "9F 1B 04 00 00 17 70",
    "9F1E resp g90": "9F 1E 08 00 00 00 00 00 00 00 00",
    "9F33 resp g90": "9F 33 03 00 08 E8",
    "9F35 resp g90": "9F 35 01 25",
    "9F41 resp g90": "9F 41 04 00 00 00 00",
    "9F66 resp g90": "9F 66 04 30 00 40 00",
    "DF8120 resp g90": "DF 81 20 05 F8 50 AC A0 00",
    "DF8121 resp g90": "DF 81 21 05 F8 50 AC F8 00",
    "DF8122 resp g90": "DF 81 22 05 F8 50 AC F8 00",
    "DF8126 resp g90": "DF 81 26 06 00 00 00 00 80 00",
    "DFEE34 resp g90": "DF EE 34 06 00 00 00 01 00 00",
    "DFEE35 resp g90": "DF EE 35 03 01 00 01",
    "DFEE67 resp g90": "DF EE 67 03 02 00 00",
    "DFEF46 resp g90": "DF EF 46 06 5F 30 9F 19 9F 41",
    "DFEF4E resp g90": "DF EF 4E 0A 5F 30 9F 19 9F 41 9F 6E 9F 7C",
    "DFEF4F resp g90": "DF EF 4F 06 5F 30 9F 19 9F 41",
    "FFEE13 resp g90": "FF EE 13 29 9F 1B 04 00 00 05 DC 9F 66 04 30 00 40 00 DF EE 34 06 00 00 00 00 20 00 DF EE 35 03 00 D7 00 DF 81 26 06 00 00 00 00 10 00",
    "5F2A resp gA0": "5F 2A 02 08 40",
    "5F36 resp gA0": "5F 36 01 02",
    "9C resp gA0": "9C 01 00",
    "9F02 resp gA0": "9F 02 06 00 00 00 00 00 01",
    "9F03 resp gA0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp gA0": "9F 09 02 00 02",
    "9F15 resp gA0": "9F 15 02 00 00",
    "9F1A resp gA0": "9F 1A 02 08 40",
    "9F1E resp gA0": "9F 1E 08 00 00 00 00 00 00 00 00",
    "9F33 resp gA0": "9F 33 03 00 08 E8",
    "9F35 resp gA0": "9F 35 01 25",
    "9F40 resp gA0": "9F 40 05 60 00 00 30 00",
    "9F41 resp gA0": "9F 41 04 00 00 00 00",
    "9F6D resp gA0": "9F 6D 01 C0",
    "9F6E resp gA0": "9F 6E 04 58 80 00 00",
    "DF8120 resp gA0": "DF 81 20 05 F8 50 AC A0 00",
    "DF8121 resp gA0": "DF 81 21 05 00 00 00 00 00",
    "DF8122 resp gA0": "DF 81 22 05 F8 50 AC F8 00",
    "DF8123 resp gA0": "DF 81 23 06 00 00 00 00 60 00",
    "DF8126 resp gA0": "DF 81 26 06 00 00 00 00 80 00",
    "DFEE34 resp gA0": "DF EE 34 06 00 00 00 01 00 00",
    "DFEE5C resp gA0": "DF EE 5C 04 01 50 00 00",
    "DFEF46 resp gA0": "DF EF 46 08 5F 24 5F 30 9F 41 9F 6E",
    "DFEF4E resp gA0": "DF EF 4E 08 5F 24 5F 30 9F 41 9F 6E",
    "DFEF4F resp gA0": "DF EF 4F 04 5F 30 9F 41",
    "5F2A resp gB0": "5F 2A 02 08 40",
    "5F36 resp gB0": "5F 36 01 02",
    "9C resp gB0": "9C 01 00",
    "9F02 resp gB0": "9F 02 06 00 00 00 00 00 01",
    "9F03 resp gB0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp gB0": "9F 09 02 01 00",
    "9F1A resp gB0": "9F 1A 02 08 40",
    "9F1B resp gB0": "9F 1B 04 00 00 17 70",
    "9F1E resp gB0": "9F 1E 08 00 00 00 00 00 00 00 00",
    "9F33 resp gB0": "9F 33 03 00 08 E8",
    "9F35 resp gB0": "9F 35 01 25",
    "9F41 resp gB0": "9F 41 04 00 00 00 00",
    "9F66 resp gB0": "9F 66 04 80 00 40 00",
    "DF8120 resp gB0": "DF 81 20 05 00 00 00 00 00",
    "DF8121 resp gB0": "DF 81 21 05 00 00 00 00 00",
    "DF8122 resp gB0": "DF 81 22 05 00 00 00 00 00",
    "DF8123 resp gB0": "DF 81 23 06 00 00 00 01 50 00",
    "DF8124 resp gB0": "DF 81 24 06 00 00 00 03 00 00",
    "DF8126 resp gB0": "DF 81 26 06 00 00 00 00 20 00",
    "DFEE35 resp gB0": "DF EE 35 03 01 00 01",
    "DFEF46 resp gB0": "DF EF 46 0E 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 34 9F 21",
    "DFEF4E resp gB0": "DF EF 4E 0F 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 34 84 9F 21",
    "DFEF4F resp gB0": "DF EF 4F 0C 9F 19 9F 1E 9F 41 5F 24 9F 6E 9F 21",
    "5F2A resp gC0": "5F 2A 02 01 24",
    "5F36 resp gC0": "5F 36 01 02",
    "9C resp gC0": "9C 01 00",
    "9F02 resp gC0": "9F 02 06 00 00 00 00 15 00",
    "9F03 resp gC0": "9F 03 06 00 00 00 00 00 00",
    "9F09 resp gC0": "9F 09 02 00 02",
    "9F1A resp gC0": "9F 1A 02 01 24",
    "9F1B resp gC0": "9F 1B 04 00 00 00 00",
    "9F33 resp gC0": "9F 33 03 00 48 E8",
    "9F35 resp gC0": "9F 35 01 22",
    "9F58 resp gC0": "9F 58 01 03",
    "9F59 resp gC0": "9F 59 03 DC 87 00",
    "9F5A resp gC0": "9F 5A 01 00",
    "9F5D resp gC0": "9F 5D 06 00 00 00 00 50 00",
    "9F5E resp gC0": "9F 5E 02 E0 00",
    "9F5F resp gC0": "9F 5F 06 00 00 00 00 50 00",
    "DF8120 resp gC0": "DF 81 20 05 00 00 00 00 00",
    "DF8121 resp gC0": "DF 81 21 05 00 00 00 00 00",
    "DF8122 resp gC0": "DF 81 22 05 00 00 00 00 00",
    "DF8124 resp gC0": "DF 81 24 06 00 00 00 01 00 00",
    "DF8126 resp gC0": "DF 81 26 06 00 00 00 00 60 00",
    "DFEE2A resp gC0": "DF EE 2A 06 00 00 00 00 50 00",
    "DFEE2B resp gC0": "DF EE 2B 01 32",
    "DFEE2C resp gC0": "DF EE 2C 01 0A",
    "DFEE37 resp gC0": "DF EE 37 01 03",
    "DFEF56 resp gC0": "DF EF 56 01 03",
    "DFED01 resp g8E": "DF ED 01 00",
    "DFED02 resp g8E": "DF ED 02 05 00 00 00 00 01",
    "DFED03 resp g8E": "DF ED 03 01 01",
    "DFED04 resp g8E": "DF ED 04 01 01",
    "DFED05 resp g8E": "DF ED 05 01 01",
    "DFED06 resp g8E": "DF ED 06 01 00",
    "DFED07 resp g8E": "DF ED 07 01 00",
    "DFED27 resp g8E": "DF ED 27 01 0D",
    "DFED3F resp g8E": "DF ED 3F 01 00",
    "DFEE3B resp g8E": "DF EE 3B 00",
    "DFEE3C resp g8E": "DF EE 3C 00",
    "DFEE3D resp g8E": "DF EE 3D 00",
    "DFEF25 resp g8E": "DF EF 25 00",
    "DFEF77 resp g8E": "DF EF 77 01 00",
    "Amex AID (CL) resp": "DF EE 2D 01 A0 9F 06 06 A0 00 00 00 25 01 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 04 00 A0 04 01 A0 04 09 A0 04 20 A0 DF EE 59 01 04 DF EE 4C 01 02",
    "Mc AID (CL) resp": "DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 10 10 DF EE 4B 01 01 DF EE 4D 01 74 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 80 02 01 80 02 09 80 02 17 80 02 20 80 DF EE 59 01 02 DF EE 4C 01 03",
    "Maestro AID (CL) resp": "DF EE 2D 01 80 9F 06 07 A0 00 00 00 04 30 60 DF EE 4B 01 01 DF EE 4D 01 74 DF EE 2E 01 10 DF EE 53 01 02 DF EE 54 0F 02 00 80 02 01 80 02 09 80 02 17 80 02 20 80 DF EE 59 01 02 DF EE 4C 01 03",
    "Visa AID (CL) resp": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 10 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10 DF EE 4C 01 06",
    "Electron AID (CL) resp": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 20 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10 DF EE 4C 01 06",
    "Vintr AID (CL) resp": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 30 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10 DF EE 4C 01 06",
    "Speed AID (CL) resp": "DF EE 2D 01 D0 9F 06 07 A0 00 00 00 65 10 10 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 05 00 D0 05 01 D0 05 09 D0 05 20 D0 DF EE 59 01 05 DF EE 4C 01 0E",
    "Disc AID (CL) resp": "DF EE 2D 01 B0 9F 06 07 A0 00 00 03 24 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 4C 01 0D",
    "Interac resp": "DF EE 2D 01 C0 9F 06 07 A0 00 00 02 77 10 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 53 01 02 DF EE 4C 01 15",
    "Discover AID (CL) resp": "DF EE 2D 01 B0 9F 06 07 A0 00 00 01 52 30 10 DF EE 4B 01 01 DF EE 2E 01 10 DF EE 4C 01 0D",
    "Vplus AID (CL) resp": "DF EE 2D 01 90 9F 06 07 A0 00 00 00 03 80 10 DF EE 4B 01 01 DF EE 4D 01 14 DF EE 2E 01 10 DF EE 4C 01 06",
    "CUP AID (CL) resp": "DF EE 2D 01 E0 9F 06 07 A0 00 00 03 33 01 01 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 07 00 E0 07 01 E0 07 09 E0 07 20 E0 DF EE 59 01 07 DF EE 4C 01 11",
    "CUP2 AID (CL) resp": "DF EE 2D 01 E0 9F 06 08 A0 00 00 03 33 01 01 01 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 07 00 E0 07 01 E0 07 09 E0 07 20 E0 DF EE 59 01 07 DF EE 4C 01 11",
    "CUP3 AID (CL) resp": "DF EE 2D 01 E0 9F 06 08 A0 00 00 03 33 01 01 02 DF EE 4B 01 01 DF EE 4D 01 54 DF EE 2E 01 10 DF EE 54 0C 07 00 E0 07 01 E0 07 09 E0 07 20 E0 DF EE 59 01 07 DF EE 4C 01 11",
    "AppleVas AID (CL) resp": "DF EE 2D 01 00 9F 06 0A 4F 53 45 2E 56 41 53 2E 30 31 DF EE 4B 01 00 DF EE 2E 01 10 DF EE 53 01 06 DF EE 4C 01 18",
    "SmartTap AID (CL) resp": "DF EE 2D 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 DF EE 4B 01 00 DF EE 2E 01 10 DF EE 53 01 04 DF EE 4C 01 17",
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
    result = wait("5F2A resp g0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F2A: PASS")
    result = wait("5F36 resp g0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F36: PASS")
    result = wait("9C resp g0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9C: PASS")
    result = wait("9F02 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F02: PASS")
    result = wait("9F03 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F03: PASS")
    result = wait("9F09 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F09: PASS")
    result = wait("9F15 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F15 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F15: PASS")
    result = wait("9F1A resp g0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1A: PASS")
    result = wait("9F40 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F40 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F40: PASS")
    result = wait("9F4E resp g0", 300)
    if not result:
        log("***Parameter Tag 9F4E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F4E: PASS")
    result = wait("9F53 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F53 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F53: PASS")
    result = wait("9F66 resp g0", 300)
    if not result:
        log("***Parameter Tag 9F66 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F66: PASS")
    result = wait("9F6D resp g0", 300)
    if not result:
        log("***Parameter Tag 9F6D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F6D: PASS")
    result = wait("9F7C resp g0", 300)
    if not result:
        log("***Parameter Tag 9F7C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F7C: PASS")
    result = wait("DF8120 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8120: PASS")
    result = wait("DF8121 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8121: PASS")
    result = wait("DF8122 resp g0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8122: PASS")
    result = wait("DFED18 resp g0", 300)
    if not result:
        log("***Parameter Tag DFED18 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED18: PASS")
    result = wait("DFEE1C resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE1C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE1C: PASS")
    result = wait("DFEE28 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE28 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE28: PASS")
    result = wait("DFEE29 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE29 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE29: PASS")
    result = wait("DFEE34 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE34: PASS")
    result = wait("DFEE35 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE35: PASS")
    result = wait("DFEE36 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE36 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE36: PASS")
    result = wait("DFEE37 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE37 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE37: PASS")
    result = wait("DFEE38 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE38 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE38: PASS")
    result = wait("DFEE44 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE44 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE44: PASS")
    result = wait("DFEE5C resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE5C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE5C: PASS")
    result = wait("DFEE6B resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE6B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE6B: PASS")
    result = wait("DFEE70 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE70 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE70: PASS")
    result = wait("DFEE71 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE71 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE71: PASS")
    result = wait("DFEE72 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE72 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE72: PASS")
    result = wait("DFEE73 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE73 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE73: PASS")
    result = wait("DFEE74 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE74 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE74: PASS")
    result = wait("DFEE7E resp g0", 300)
    if not result:
        log("***Parameter Tag DFEE7E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE7E: PASS")
    result = wait("DFEF29 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF29 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF29: PASS")
    result = wait("DFEF72 resp g0", 300)
    if not result:
        log("***Parameter Tag DFEF72 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF72: PASS")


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
    result = wait("5F57 resp g80", 300)
    if not result:
        log("***Parameter Tag 5F57 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F57: PASS")
    result = wait("9F01 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F01 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F01: PASS")
    result = wait("9F09 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F09: PASS")
    result = wait("9F15 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F15 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F15: PASS")
    result = wait("9F16 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F16 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F16: PASS")
    result = wait("9F1A resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1A: PASS")
    result = wait("9F1C resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1C: PASS")
    result = wait("9F1D resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1D: PASS")
    result = wait("9F1E resp g80", 300)
    if not result:
        log("***Parameter Tag 9F1E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1E: PASS")
    result = wait("9F33 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F33: PASS")
    result = wait("9F35 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F35: PASS")
    result = wait("9F40 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F40 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F40: PASS")
    result = wait("9F4E resp g80", 300)
    if not result:
        log("***Parameter Tag 9F4E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F4E: PASS")
    result = wait("9F53 resp g80", 300)
    if not result:
        log("***Parameter Tag 9F53 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F53: PASS")
    result = wait("9F6D resp g80", 300)
    if not result:
        log("***Parameter Tag 9F6D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F6D: PASS")
    result = wait("9F7E resp g80", 300)
    if not result:
        log("***Parameter Tag 9F7E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F7E: PASS")
    result = wait("DF60 resp g80", 300)
    if not result:
        log("***Parameter Tag DF60 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF60: PASS")
    result = wait("DF62 resp g80", 300)
    if not result:
        log("***Parameter Tag DF62 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF62: PASS")
    result = wait("DF63 resp g80", 300)
    if not result:
        log("***Parameter Tag DF63 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF63: PASS")
    result = wait("DF8108 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8108 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8108: PASS")
    result = wait("DF8109 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8109 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8109: PASS")
    result = wait("DF810A resp g80", 300)
    if not result:
        log("***Parameter Tag DF810A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF810A: PASS")
    result = wait("DF810D resp g80", 300)
    if not result:
        log("***Parameter Tag DF810D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF810D: PASS")
    result = wait("DF8117 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8117 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8117: PASS")
    result = wait("DF8118 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8118 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8118: PASS")
    result = wait("DF8119 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8119 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8119: PASS")
    result = wait("DF811A resp g80", 300)
    if not result:
        log("***Parameter Tag DF811A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF811A: PASS")
    result = wait("DF811B resp g80", 300)
    if not result:
        log("***Parameter Tag DF811B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF811B: PASS")
    result = wait("DF811C resp g80", 300)
    if not result:
        log("***Parameter Tag DF811C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF811C: PASS")
    result = wait("DF811D resp g80", 300)
    if not result:
        log("***Parameter Tag DF811D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF811D: PASS")
    result = wait("DF811E resp g80", 300)
    if not result:
        log("***Parameter Tag DF811E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF811E: PASS")
    result = wait("DF811F resp g80", 300)
    if not result:
        log("***Parameter Tag DF811F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF811F: PASS")
    result = wait("DF8120 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8120: PASS")
    result = wait("DF8121 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8121: PASS")
    result = wait("DF8122 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8122: PASS")
    result = wait("DF8123 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8123 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8123: PASS")
    result = wait("DF8124 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8124 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8124: PASS")
    result = wait("DF8125 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8125 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8125: PASS")
    result = wait("DF8126 resp g80", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8126: PASS")
    result = wait("DF812C resp g80", 300)
    if not result:
        log("***Parameter Tag DF812C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF812C: PASS")
    result = wait("DFEE0F resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE0F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE0F: PASS")
    result = wait("DFEE37 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE37 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE37: PASS")
    result = wait("DFEE38 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEE38 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE38: PASS")
    result = wait("DFEF46 resp g80", 300)
    if not result:
        log("***Parameter Tag DFEF46 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF46: PASS")
    result = wait("DFEF4E resp g80", 300)
    if not result:
        log("***Parameter Tag DFEF4E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4E: PASS")
    result = wait("DFEF4F resp g80", 300)
    if not result:
        log("***Parameter Tag DFEF4F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4F: PASS")
    clear_replies()
    log("--- Get all Groups (03-06) Group 90")
    send("Get all Groups (03-06) Group 90", 1000)
    pause(1000)
    result = wait("5F2A resp g90", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F2A: PASS")
    result = wait("5F36 resp g90", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F36: PASS")
    result = wait("9C resp g90", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9C: PASS")
    result = wait("9F02 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F02: PASS")
    result = wait("9F03 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F03: PASS")
    result = wait("9F1A resp g90", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1A: PASS")
    result = wait("9F1B resp g90", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1B: PASS")
    result = wait("9F1E resp g90", 300)
    if not result:
        log("***Parameter Tag 9F1E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1E: PASS")
    result = wait("9F33 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F33: PASS")
    result = wait("9F35 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F35: PASS")
    result = wait("9F41 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F41 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F41: PASS")
    result = wait("9F66 resp g90", 300)
    if not result:
        log("***Parameter Tag 9F66 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F66: PASS")
    result = wait("DF8120 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8120: PASS")
    result = wait("DF8121 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8121: PASS")
    result = wait("DF8122 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8122: PASS")
    result = wait("DF8126 resp g90", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8126: PASS")
    result = wait("DFEE34 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE34: PASS")
    result = wait("DFEE35 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE35: PASS")
    result = wait("DFEE67 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEE67 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE67: PASS")
    result = wait("DFEF46 resp g90", 300)
    if not result:
        log("***Parameter Tag DFEF46 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF46: PASS")
    result = wait("DFEF4E resp g90", 300)
    if not result:
        log("***Parameter Tag DFEF4E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4E: PASS")
    result = wait("DFEF4F resp g90", 300)
    if not result:
        log("***Parameter Tag DFEF4F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4F: PASS")
    result = wait("FFEE13 resp g90", 300)
    if not result:
        log("***Parameter Tag FFEE13 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag FFEE13: PASS")
    clear_replies()
    log("--- Get all Groups (03-06) Group A0")
    send("Get all Groups (03-06) Group A0", 1000)
    pause(1000)
    result = wait("5F2A resp gA0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F2A: PASS")
    result = wait("5F36 resp gA0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F36: PASS")
    result = wait("9C resp gA0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9C: PASS")
    result = wait("9F02 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F02: PASS")
    result = wait("9F03 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F03: PASS")
    result = wait("9F09 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F09: PASS")
    result = wait("9F15 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F15 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F15: PASS")
    result = wait("9F1A resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1A: PASS")
    result = wait("9F1E resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F1E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1E: PASS")
    result = wait("9F33 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F33: PASS")
    result = wait("9F35 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F35: PASS")
    result = wait("9F40 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F40 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F40: PASS")
    result = wait("9F41 resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F41 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F41: PASS")
    result = wait("9F6D resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F6D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F6D: PASS")
    result = wait("9F6E resp gA0", 300)
    if not result:
        log("***Parameter Tag 9F6E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F6E: PASS")
    result = wait("DF8120 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8120: PASS")
    result = wait("DF8121 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8121: PASS")
    result = wait("DF8122 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8122: PASS")
    result = wait("DF8123 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8123 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8123: PASS")
    result = wait("DF8126 resp gA0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8126: PASS")
    result = wait("DFEE34 resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEE34 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE34: PASS")
    result = wait("DFEE5C resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEE5C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE5C: PASS")
    result = wait("DFEF46 resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEF46 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF46: PASS")
    result = wait("DFEF4E resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEF4E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4E: PASS")
    result = wait("DFEF4F resp gA0", 300)
    if not result:
        log("***Parameter Tag DFEF4F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4F : PASS")
    clear_replies()
    log("--- Get all Groups (03-06) Group B0")
    send("Get all Groups (03-06) Group B0", 1000)
    pause(1000)
    result = wait("5F2A resp gB0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F2A: PASS")
    result = wait("5F36 resp gB0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F36: PASS")
    result = wait("9C resp gB0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9C: PASS")
    result = wait("9F02 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F02: PASS")
    result = wait("9F03 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F03: PASS")
    result = wait("9F09 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F09: PASS")
    result = wait("9F1A resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1A: PASS")
    result = wait("9F1B resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1B: PASS")
    result = wait("9F1E resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F1E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1E: PASS")
    result = wait("9F33 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F33: PASS")
    result = wait("9F35 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F35: PASS")
    result = wait("9F41 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F41 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F41: PASS")
    result = wait("9F66 resp gB0", 300)
    if not result:
        log("***Parameter Tag 9F66 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F66: PASS")
    result = wait("DF8120 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8120: PASS")
    result = wait("DF8121 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8121: PASS")
    result = wait("DF8122 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8122: PASS")
    result = wait("DF8123 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8123 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8123: PASS")
    result = wait("DF8124 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8124 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8124: PASS")
    result = wait("DF8126 resp gB0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8126: PASS")
    result = wait("DFEE35 resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEE35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE35: PASS")
    result = wait("DFEF46 resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEF46 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF46: PASS")
    result = wait("DFEF4E resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEF4E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4E: PASS")
    result = wait("DFEF4F resp gB0", 300)
    if not result:
        log("***Parameter Tag DFEF4F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF4F: PASS")
    clear_replies()
    log("--- Get all Groups (03-06) Group C0")
    send("Get all Groups (03-06) Group C0", 1000)
    pause(1000)
    result = wait("5F2A resp gC0", 300)
    if not result:
        log("***Parameter Tag 5F2A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F2A: PASS")
    result = wait("5F36 resp gC0", 300)
    if not result:
        log("***Parameter Tag 5F36 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 5F36: PASS")
    result = wait("9C resp gC0", 300)
    if not result:
        log("***Parameter Tag 9C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9C: PASS")
    result = wait("9F02 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F02 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F02: PASS")
    result = wait("9F03 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F03 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F03: PASS")
    result = wait("9F09 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F09 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F09: PASS")
    result = wait("9F1A resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F1A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1A: PASS")
    result = wait("9F1B resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F1B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F1B: PASS")
    result = wait("9F33 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F33 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F33: PASS")
    result = wait("9F35 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F35 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F35: PASS")
    result = wait("9F58 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F58 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F58: PASS")
    result = wait("9F59 resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F59 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F59: PASS")
    result = wait("9F5A resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F5A: PASS")
    result = wait("9F5D resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F5D: PASS")
    result = wait("9F5E resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5E is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F5E: PASS")
    result = wait("9F5F resp gC0", 300)
    if not result:
        log("***Parameter Tag 9F5F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag 9F5F: PASS")
    result = wait("DF8120 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8120 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8120: PASS")
    result = wait("DF8121 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8121 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8121: PASS")
    result = wait("DF8122 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8122 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8122: PASS")
    result = wait("DF8124 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8124 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8124: PASS")
    result = wait("DF8126 resp gC0", 300)
    if not result:
        log("***Parameter Tag DF8126 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DF8126: PASS")
    result = wait("DFEE2A resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE2A is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE2A: PASS")
    result = wait("DFEE2B resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE2B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE2B: PASS")
    result = wait("DFEE2C resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE2C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE2C: PASS")
    result = wait("DFEE37 resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEE37 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE37: PASS")
    result = wait("DFEF56 resp gC0", 300)
    if not result:
        log("***Parameter Tag DFEF56 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF56: PASS")
    clear_replies()
    log("--- Get all Groups (03-06) Group 8E")
    send("Get all Groups (03-06) Group 8E", 1000)
    pause(1000)
    result = wait("DFED01 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED01 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED01: PASS")
    result = wait("DFED02 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED02 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED02: PASS")
    result = wait("DFED03 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED03 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED03: PASS")
    result = wait("DFED04 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED04 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED04: PASS")
    result = wait("DFED05 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED05 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED05: PASS")
    result = wait("DFED06 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED06 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED06: PASS")
    result = wait("DFED07 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED07 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED07: PASS")
    result = wait("DFED27 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED27 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED27: PASS")
    result = wait("DFED3F resp g8E", 300)
    if not result:
        log("***Parameter Tag DFED3F is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFED3F: PASS")
    result = wait("DFEE3B resp g8E", 300)
    if not result:
        log("***Parameter Tag DFEE3B is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE3B: PASS")
    result = wait("DFEE3C resp g8E", 300)
    if not result:
        log("***Parameter Tag DFEE3C is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE3C: PASS")
    result = wait("DFEE3D resp g8E", 300)
    if not result:
        log("***Parameter Tag DFEE3D is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEE3D: PASS")
    result = wait("DFEF25 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFEF25 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF25: PASS")
    result = wait("DFEF77 resp g8E", 300)
    if not result:
        log("***Parameter Tag DFEF77 is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Tag DFEF77: PASS")
    clear_replies()
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", 1000)
    pause(1000)
    result = wait("Amex AID (CL) resp", 500)
    if not result:
        log("***Amex AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Amex AID: PASS")
    result = wait("Mc AID (CL) resp", 500)
    if not result:
        log("***Mc AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Mc AID: PASS")
    result = wait("Maestro AID (CL) resp", 500)
    if not result:
        log("***Maestro AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Maestro AID: PASS")
    result = wait("Visa AID (CL) resp", 500)
    if not result:
        log("***Visa AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Visa AID: PASS")
    result = wait("Electron AID (CL) resp", 500)
    if not result:
        log("***Electron AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Electron AID: PASS")
    result = wait("Vintr AID (CL) resp", 500)
    if not result:
        log("***Vintr AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Vintr AID: PASS")
    result = wait("Speed AID (CL) resp", 500)
    if not result:
        log("***Speed AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Speed AID: PASS")
    result = wait("Disc AID (CL) resp", 500)
    if not result:
        log("***Disc AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Disc AID: PASS")
    result = wait("Interac resp", 500)
    if not result:
        log("***Interac resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Interac AID: PASS")
    result = wait("Discover AID (CL) resp", 500)
    if not result:
        log("***Discover AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Discover AID: PASS")
    result = wait("Vplus AID (CL) resp", 500)
    if not result:
        log("***Vplus AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("Vplus AID: PASS")
    result = wait("CUP AID (CL) resp", 500)
    if not result:
        log("***CUP AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("CUP AID: PASS")
    result = wait("CUP2 AID (CL) resp", 500)
    if not result:
        log("***CUP2 AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("CUP2 AID: PASS")
    result = wait("CUP3 AID (CL) resp", 500)
    if not result:
        log("***CUP3 AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("CUP3 AID: PASS")
    result = wait("AppleVas AID (CL) resp", 500)
    if not result:
        log("***AppleVas AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("AppleVas AID: PASS")
    result = wait("SmartTap AID (CL) resp", 500)
    if not result:
        log("***SmartTap AID (CL) resp is missing match.")
        errorCounter = errorCounter + 1
    else:
        log("SmartTap AID: PASS")
    if errorCounter:
        log("\r\n\r\nFound %s errors in testing. Please check the log file for details." % errorCounter)
        result = 0
except SystemExit:
    pass
if not result:
    fail("Final result = FAILED")
summary()
