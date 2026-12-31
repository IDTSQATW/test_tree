# CR814: converted from CR814.pts
# The commands and their timeouts are in CR814.txt.
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Expected replies
RX = {
    "60 00": "56 69 56 4F 74 65 63 68 32 00 60 00 00 00",
    "01 00": "56 69 56 4F 74 65 63 68 32 00 01 00 00 00 12 53",
    "04 00": "56 69 56 4F 74 65 63 68 32 00 04 00 00 00 AE 16",
    "DFEE25": "DF EE 25 02 00 10",
    "Tag 84 = A0000000031010": "84 07 A0 00 00 00 03 10 10",
    "Tag 84 = A00000038410": "84 06 A0 00 00 03 84 10",
}
# Commands and timeouts (same as in CR814.txt), used if SendCommand fails
TID_COMMANDS = {
    "Set default config": ("IDG", "04 09", 10000),
    "Poll on Demand": ("IDG", "01 01 01", 2000),
    "Burst Off": ("IDG", "04 00 FF F7 01 00", 2000),
    "Burst Off (NEO2)": ("IDG", "04 00 DF EE 7E 01 00", 2000),
    "60-03 default": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 2000),
    "60-03 default, priority = FF": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 10 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 DF EC 62 01 FF", 2000),
    "60-03 default, priority = 01": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 10 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 96 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 00 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00 DF EC 62 01 01", 2000),
    "60-06 default": ("IDG", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 25 9F 33 03 60 08 C8 9F 40 05 60 00 F0 50 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 08 65 6E 66 72 65 73 7A 68 DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 D0 9C 20 F0 C2 0E 14 00 DF EE 1F 01 80 DF EE 1B 08 30 30 30 31 30 35 30 30 DF EE 20 01 3C DF EE 21 01 0A DF EE 22 03 32 3C 3C", 2000),
    "60-0A default": ("IDG", "60 0A A0 00 00 99 99 E1 01 01 F8 70 7B 9B ED F0 31 E5 8A 9F 84 36 31 B9 0C 90 D8 0E D6 95 00 00 00 03 70 00 99 C5 B7 0A A6 1B 4F 4C 51 B6 F9 0B 0E 3B FB 7A 3E E0 E7 DB 41 BC 46 68 88 B3 EC 8E 99 77 C7 62 40 7E F1 D7 9E 0A FB 28 23 10 0A 02 0C 3E 80 20 59 3D B5 0E 90 DB EA C1 8B 78 D1 3F 96 BB 2F 57 EE DD C3 0F 25 65 92 41 7C DF 73 9C A6 80 4A 10 A2 9D 28 06 E7 74 BF A7 51 F2 2C F3 B6 5B 38 F3 7F 91 B4 DA F8 AE C9 B8 03 F7 61 0E 06 AC 9E 6B", 2000),
    "60-16 =1C": ("IDG", "60 16 01", 2000),
    "60-06 =1C, DFED48=40": ("IDG", "60 06 19 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C DF ED 48 01 40", 5000),
    "60-06 = 1C": ("IDG", "60 06 18 00 5F 36 01 02 9F 1A 02 08 40 9F 35 01 22 9F 33 03 60 F8 C8 9F 40 05 F0 00 F0 A0 01 9F 1E 08 54 65 72 6D 69 6E 61 6C 9F 15 02 12 34 9F 16 0F 30 30 30 30 30 30 30 30 30 30 30 30 30 30 30 9F 1C 08 38 37 36 35 34 33 32 31 9F 4E 22 31 30 37 32 31 20 57 61 6C 6B 65 72 20 53 74 2E 20 43 79 70 72 65 73 73 2C 20 43 41 20 2C 55 53 41 2E DF 26 01 01 DF 10 02 65 6E DF 11 01 01 DF 27 01 00 DF EE 15 01 01 DF EE 16 01 00 DF EE 17 01 05 DF EE 18 01 80 DF EE 1E 08 F0 DC 3C F0 C2 9E 96 00 DF EE 1F 01 FF DF EE 1B 08 30 30 FF 30 31 FF 35 31 DF EE 20 01 0A DF EE 21 01 0A DF EE 22 03 03 3C 3C", 2000),
    "60-02 Remove Application Data": ("IDG", "60 02", 5000),
    "60-03 Load A0000000031010": ("IDG", "60 03 07 00 A0 00 00 00 03 10 10 0F 00 9F 01 06 56 49 53 41 30 30 5F 57 01 00 5F 2A 02 08 40 9F 09 02 00 8C 5F 36 01 02 9F 1B 04 00 00 3A 98 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF 13 05 00 00 00 00 00 DF 14 05 00 00 00 00 00 DF 15 05 40 00 00 00 00 DF 18 01 00 DF 17 04 00 00 27 10 DF 19 01 00", 5000),
    "60-03 Load A00000038410": ("IDG", "60 03 06 00 A0 00 00 03 84 10 0F 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01", 5000),
    "60-03 Load A00000038410, priority = FF": ("IDG", "60 03 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 FF", 2000),
    "60-03 Load A00000038410, priority = 0A": ("IDG", "60 03 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 0A", 2000),
    "60-03 Load A00000038410, priority = 00": ("IDG", "60 03 06 00 A0 00 00 03 84 10 10 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01 DF EC 62 01 00", 2000),
    "60-03 Load A00000038420": ("IDG", "60 03 06 00 A0 00 00 03 84 20 0F 00 5F 2A 02 00 36 5F 36 01 02 5F 57 01 00 9F 01 06 56 49 53 41 30 30 9F 09 02 00 8C 9F 1B 04 00 00 00 00 DF 13 05 F8 50 AC A0 00 DF 14 05 00 10 00 00 00 DF 15 05 F8 50 AC F8 00 DF 17 04 00 00 27 10 DF 18 01 00 DF 19 01 00 DF 25 03 9F 37 04 DF 28 03 9F 08 02 DF EE 15 01 01", 5000),
    "60-09 Contact Remove CA Public Key (**ALL**)": ("IDG", "60 09", 5000),
    "60-0A A000000384C1": ("IDG", "60 0A A0 00 00 03 84 C1 01 01 BF 08 21 B4 17 74 2A 41 F1 F1 AD 54 B8 BA 56 4E A3 76 DD 3D 00 00 00 03 90 00 AD 6E 00 E5 88 2C EE F5 78 AF B0 02 98 0F BD 90 10 89 10 0B 92 12 00 D6 44 2C 17 6D 93 DA 5C 93 99 B8 42 7C BE 19 C1 B2 E6 38 F5 FC 78 87 5C 82 BE 7C E5 90 16 0D 0E 8A 04 24 23 74 E5 C4 B5 F3 07 E7 41 2C A8 FB 2E 84 BB 4F 42 1D 6B 4C 2E 08 25 5B 25 77 F5 5E 06 67 67 3B D7 D7 A3 D7 4E 08 3D C1 9B 59 7A 76 53 11 35 A7 C3 B1 DB 93 53 40 45 E1 D5 2D DB 51 70 AC FA A6 88 92 2C 18 76 4C FE 59 E3 D0 57 8C 41 A7 BD 60 52 0C AD C5 8D D9", 2000),
    "60-0A A000000384C2": ("IDG", "60 0A A0 00 00 03 84 C2 01 01 C7 93 39 D4 04 DE EC 1D 85 32 A6 44 10 D3 CB 78 6B A1 61 24 00 00 00 03 B0 00 8B FD 70 FC 05 45 67 18 B7 00 2F 1B 88 90 40 78 00 89 D9 59 69 F3 16 0A 39 99 B4 E0 56 D2 CE FC 00 7D 30 33 B0 28 68 67 0C 9E FE 48 62 40 96 C2 FD 0F A7 FD AF DC BB 4A 63 A4 CD 71 06 A9 7B DD 8C E3 F7 1F 21 68 AF CB 42 30 F2 C3 34 92 46 7A 6C 18 2B 4B FA 76 EE 60 5B 2F EC 4B 45 19 B5 A9 27 67 DF 23 80 5E C8 70 89 80 E1 8C B0 89 C0 65 D0 36 AD 57 D1 96 E8 8A C1 55 21 48 FC 3B 62 B7 71 B6 B1 44 D2 8D F5 AE E7 4F C3 15 21 B6 96 89 09 A4 63 EA 01 84 26 1D D7 51 27 8A 10 B7 C7 46 68 52 0B 25 3B 6A 86 0E 54 06 5D 2B 56 77 A7 53", 2000),
    "60-0A A000000384C3": ("IDG", "60 0A A0 00 00 03 84 C3 01 01 6D CF 13 57 57 6D 14 2C 1F 21 7C A5 C8 72 7E E8 92 6F 5F D1 00 00 00 03 F8 00 A1 A6 2B 6A 03 93 DE 4E F4 D9 D5 36 84 C1 4E AE D4 A8 81 A2 6E E6 4D BD 45 50 EB 35 81 E0 03 28 1A 41 17 F7 BF 9E 56 48 FD 5E 38 82 BC 4A B4 6B 0A 5F 48 CD F5 C2 D5 6C 7D 14 A4 CD 69 D3 37 80 00 50 C0 99 49 74 23 76 28 EF 8D 75 1E 1F AB BA AD 73 ED 70 F6 04 86 93 0B 55 A5 F3 C4 AE BB 2B B1 AD AA AE 3A 37 4D 02 F1 94 20 BD 52 8A B1 9C 9D 09 FC 41 BB 81 40 C4 04 43 AE 2C 5A 24 59 3C 21 6E 96 04 BE 0D C6 9B BB 1D 1F 98 CA 76 21 2D 5D 1B 59 DB B9 07 39 14 5C 5F 98 C7 DE FE CB E9 1D A4 C5 9F B4 0F 15 9A 26 0A 0B 05 88 61 A2 5D 0B 88 D0 B3 FF D8 7C EE 52 DD 28 C7 B1 FF E5 0A 49 B6 61 16 61 5D C4 56 96 B4 A6 1E 56 3B 3C DD 36 E3 F2 AD CF FB 50 DB C3 E8 28 04 12 76 9D 00 66 29 17 09 68 93 B1 C3 19 E8 13 3A 04 3D DF 05 AE 82 A5 5F AE FE C1 DF", 2000),
    "60-0A A00000038402": ("IDG", "60 0A A0 00 00 03 84 02 01 01 2C 6A 8B 3D 04 4A 85 E3 93 1D 2C AF 4B C0 AA F7 93 7F 97 1A 00 00 00 03 B0 00 B6 74 6F FF C2 59 14 F4 E4 88 E3 0F A5 01 DB 96 40 9D BC 8E D2 68 62 B9 FE C8 6F 42 EB 2B 49 8F 05 96 95 C9 A5 9F 53 D9 10 65 54 49 6B E3 BB 0E 89 2A 8E 9F A8 25 33 41 22 C9 32 1E 9A 6F 56 C9 0F A4 28 E2 BC 23 BE 7F 47 B9 72 89 06 28 F8 47 54 CA 96 63 FD 2A 8E 27 1B D5 3B 7B 48 02 54 CE AA 37 C1 28 05 45 79 BF C9 12 B7 62 E0 49 5C 15 62 16 51 8D 27 56 46 8E DE 20 D5 12 99 C9 49 7E E8 33 B3 50 F5 0B 87 33 2C F6 50 03 E9 C7 FB 94 FB A4 36 F5 D9 A5 F4 4B 01 BF FA B0 1B A0 D9 C1 91 43 68 E0 B9 74 58 5C D8 EF D5 5B 0A B2 20 E1", 2000),
    "60-0A A00000038403": ("IDG", "60 0A A0 00 00 03 84 03 01 01 35 A0 5D 60 1A 8F 3B A5 1A 33 0A 13 DB 92 A9 11 BE 5B 58 92 00 00 00 03 F8 00 C7 82 C2 A3 02 A0 3B 97 5F 52 6C 0D 94 43 D6 78 71 A1 EC 98 46 26 C9 AE 53 C3 44 57 33 4D 69 34 95 F1 08 4A 63 6F 2F AB E4 7F 01 65 E7 8C 19 40 ED 5B 66 79 EB E9 E5 19 B2 93 07 06 0E CC DE AC 56 61 A1 2D 1F 13 28 82 C5 A0 9C D7 B7 FA 14 00 42 C0 06 30 CD 23 AC A8 6B A7 BD 1A F1 1B 90 41 84 35 E0 00 90 25 31 DB 33 99 82 01 5D 27 4C C0 60 56 C3 6B 10 CA 44 64 4B 0D B3 C4 CD 22 5B 21 FC 49 CE F4 02 78 34 93 17 38 30 FC 22 DB F3 AD 43 F5 F1 3A 45 B3 4C 19 CB C0 8F AC 3C B5 FA EC 84 FC A5 39 68 E6 76 49 F8 8F 04 F6 75 BC 53 AC 4D 9D 4B A5 5C 76 DA 84 71 32 15 B2 18 8B 72 EA ED 04 42 2B C2 39 4D A9 2E 36 F1 14 4D FD EE F1 AF 6B 57 B6 E6 A4 04 9B 2D AB 3B CF D0 08 51 C2 53 C6 51 1F E1 54 67 5F 73 08 BE 33 63 D7 BB 9F E9 C3 FB B0 97 A9 20 13", 2000),
    "60-10": ("IDG", "60 10 01 00 0A 00 0A 9C 01 00 9F 02 06 00 00 00 00 15 00 9F 03 06 00 00 00 00 00 00", 10000),
    "60-11": ("IDG", "60 11 00 00 78", 10000),
    "05-01": ("IDG", "05 01", 5000),
    "60-16 Contact Set ICS Identification (04)": ("IDG", "60 16 04", 2000),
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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)


def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"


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

def CTTranEFTPOS():
    global result
    if result:
        message("Click OK --> Insert Card #69 card")
        log("--- 60-10")
        send("60-10")
        result = wait("DFEE25", 10000)

        if result:
            result = wait("Tag 84 = A00000038410", 10000)
        pause(200)
        log("--- 60-11")
        send("60-11")
        result = wait("Tag 84 = A00000038410", 10000)
        pause(200)
        send("05-01")
        pause(2000)
        message("Remove card --> Click OK")


def CTTranVISA():
    global result
    if result:
        message("Click OK --> Insert Card #69 card")
        log("--- 60-10")
        send("60-10")
        result = wait("DFEE25", 10000)

        if result:
            result = wait("Tag 84 = A0000000031010", 10000)
        pause(200)
        log("--- 60-11")
        send("60-11")
        result = wait("Tag 84 = A0000000031010", 10000)
        pause(200)
        send("05-01")
        pause(2000)
        message("Remove card --> Click OK")


# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: CR814")
readerType = ask_reader_type()
log("readerType = %s" % readerType)

if result:
    log("--- Set default config")
    send("Set default config")
    result = wait("04 00", 10000)
    pause(200)

if result:
    log("--- Poll on Demand")
    send("Poll on Demand")
    result = wait("01 00", 2000)
    pause(200)

if result:
    log("--- Burst Off")

    if readerType != "NEO2":
        send("Burst Off")

    if readerType == "NEO2":
        send("Burst Off (NEO2)")
    result = wait("04 00", 2000)
    pause(200)

if result:
    log("--- 60-16 =1C")
    send("60-16 =1C")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-06 = 1C")
    send("60-06 = 1C")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-02 Remove Application Data")
    send("60-02 Remove Application Data")
    pause(200)

if result:
    log("--- 60-09 Contact Remove CA Public Key (**ALL**)")
    send("60-09 Contact Remove CA Public Key (**ALL**)")
    pause(200)

if result:
    log("--- 60-0A A000000384C1")
    send("60-0A A000000384C1")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A000000384C2")
    send("60-0A A000000384C2")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A000000384C3")
    send("60-0A A000000384C3")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A00000038402")
    send("60-0A A00000038402")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A A00000038403")
    send("60-0A A00000038403")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-0A default")
    send("60-0A default")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 default")
    send("60-03 default")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 Load A00000038410, priority = 00")
    send("60-03 Load A00000038410, priority = 00")
    result = wait("60 00", 2000)
    pause(200)
    CTTranEFTPOS()

if result:
    log("--- 60-03 default, priority = 01")
    send("60-03 default, priority = 01")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 Load A00000038410, priority = 0A")
    send("60-03 Load A00000038410, priority = 0A")
    result = wait("60 00", 2000)
    pause(200)
    CTTranEFTPOS()

if result:
    log("--- 60-16 Contact Set ICS Identification (04)")
    send("60-16 Contact Set ICS Identification (04)")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-06 default")
    send("60-06 default")
    result = wait("60 00", 2000)
    pause(200)

if result:
    log("--- 60-03 default, priority = FF")
    send("60-03 default, priority = FF")
    result = wait("60 00", 2000)
    pause(200)
    CTTranVISA()

if result:
    log("--- 60-03 Load A00000038410, priority = FF")
    send("60-03 Load A00000038410, priority = FF")
    result = wait("60 00", 2000)
    pause(200)
    CTTranVISA()

if not result:
    fail("Final result = FAILED")
summary()
