# GRDP002: converted from GRDP002.pts
import re
import time
from System.Diagnostics import Stopwatch

RetOfStep = True
Result = True

# Command name -> TID in GRDP002.txt
TIDS = {
    "Get Params (03-02)": "Get Params (03-02)",
    "Get all Groups (03-06) Group0": "Get all Groups (03-06) Group0",
    "Get all Groups (03-06) Group1": "Get all Groups (03-06) Group1",
    "Get all Groups (03-06) Group2": "Get all Groups (03-06) Group2",
    "Get all Groups (03-06) Group3": "Get all Groups (03-06) Group3",
    "Get all Groups (03-06) Group4": "Get all Groups (03-06) Group4",
    "Get all Groups (03-06) Group5": "Get all Groups (03-06) Group5",
    "Get all Groups (03-06) Group6": "Get all Groups (03-06) Group6",
    "Get all AIDs (03-05)": "Get all AIDs (03-05)",
    "Get all Groups (03-07)": "Get all Groups (03-07)",
}

# Expected replies
RX = {
    "===== Global TLVs ==========": "00",
    "Tag 9A resp": "9A 03",
    "Tag 9F21 resp": "9F 21 03",
    "Tag 9F15 resp": "9F 15 02 00 00",
    "Tag 9F16 resp": "9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F1C resp": "9F 1C 08 00 00 00 00 00 00 00 00",
    "Tag 9F40 resp": "9F 40 05 60 00 00 10 01",
    "Tag 9F4E resp": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F7C resp": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F53 resp": "9F 53 01 00",
    "Tag DF65 resp": "DF 65 01 00",
    "Tag DF66 resp": "DF 66 01 00",
    "Tag DF68 resp": "DF 68 01 00",
    "Tag DF6A resp": "DF 6A 01 01",
    "Tag DF75 resp": "DF 75 03 00 00 00",
    "Tag DF7C resp": "DF 7C 01 00",
    "Tag DF7D resp": "DF 7D 01 01",
    "Tag DF7F resp": "DF 7F 01 00",
    "Tag FFF2 resp": "9F 1E 08",
    "Tag FFF3 resp": "FF F3 02 07 FF",
    "Tag FFF7 resp": "FF F7 01 00",
    "Tag FFF8 resp": "FF F8 01 03",
    "Tag FFF9 resp": "FF F9 01 03",
    "Tag FFFA resp": "FF FA 02 00 00",
    "Tag FFFB resp": "FF FB 01 00",
    "Tag DF891B resp": "DF 89 1B 01 01",
    "Tag FFEE20 resp": "FF EE 20 02 05 DC",
    "Tag 9C resp": "9C 01 00",
    "Tag 5F2A resp": "5F 2A 02 08 40",
    "Tag 5F36 resp": "5F 36 01 02",
    "Tag 9F02 resp": "9F 02 06 00 00 00 00 00 01",
    "Tag 9F03 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 resp": "9F 09 02 00 02",
    "Tag 9F1A resp": "9F 1A 02 08 40",
    "Tag 9F1B resp": "9F 1B 04 00 00 17 70",
    "Tag 9F33 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 resp": "9F 35 01 22",
    "Tag 9F66 resp": "9F 66 04 80 00 40 00",
    "Tag DF64 resp": "DF 64 01 00",
    "Tag FFF0 resp": "FF F0 03 02 00 00",
    "Tag FFF1 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF4 resp": "FF F4 03 01 00 01",
    "Tag FFF5 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFFD resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF resp": "FF FF 05 00 00 00 00 00",
    "Tag DFED3F resp": "DF ED 3F 01 00",
    "Tag DFED49 resp": "DF ED 49 01 00",
    "Tag FFEE1D resp": "FF EE 1D 05 04 04 2A 0C 31",
    "Tag DFEF4B resp": "DF EF 4B 03 12 B6 00",
    "Tag DFEE3A resp": "DF EE 3A 02 00 00",
    "Tag DFEF6E resp": "DF EF 6E 02 0D 0D",
    "Tag DFEF6F resp": "DF EF 6F 01 30",
    "Tag DFEF72 resp": "DF EF 72 01 00",
    "===== Group 0 TLVs ==========": "00",
    "===== Group 1 TLVs ==========": "00",
    "Tag 5F2A Grp1 resp": "5F 2A 02 08 40",
    "Tag 5F36 Grp1 resp": "5F 36 01 02",
    "Tag 9A Grp1 resp": "9A 03",
    "Tag 9C Grp1 resp": "9C 01 00",
    "Tag 9F03 Grp1 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 Grp1 resp": "9F 09 02 00 02",
    "Tag 9F15 Grp1 resp": "9F 15 02 11 11",
    "Tag 9F1A Grp1 resp": "9F 1A 02 08 40",
    "Tag 9F1C Grp1 resp": "9F 1C 08 00 00 00 00 00 00 00 00",
    "Tag 9F21 Grp1 resp": "9F 21 03",
    "Tag 9F33 Grp1 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 Grp1 resp": "9F 35 01 22",
    "Tag 9F39 Grp1 resp": "9F 39 01 91",
    "Tag 9F40 Grp1 resp": "9F 40 05 60 00 00 10 01",
    "Tag 9F53 Grp1 resp": "9F 53 01 00",
    "Tag 9F6D Grp1 resp": "9F 6D 02 00 01",
    "Tag 9F7C Grp1 resp": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F7E Grp1 resp": "9F 7E 01 00",
    "Tag DF8119 Grp1 resp": "DF 81 19 01 08",
    "Tag DF8118 Grp1 resp": "DF 81 18 01 60",
    "Tag DF811A Grp1 resp": "DF 81 1A 03 9F 6A 04",
    "Tag DF811E Grp1 resp": "DF 81 1E 01 10",
    "Tag DF8123 Grp1 resp": "DF 81 23 06 00 00 00 00 60 00",
    "Tag DF8124 Grp1 resp": "DF 81 24 06 00 00 00 03 00 00",
    "Tag DF8125 Grp1 resp": "DF 81 25 06 00 00 00 03 00 00",
    "Tag DF812C Grp1 resp": "DF 81 2C 01 00",
    "Tag FFF1 Grp1 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF2 Grp1 resp": "9F 1E 08",
    "Tag FFF5 Grp1 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFFC Grp1 resp": "FF FC 01 01",
    "Tag FFFD Grp1 resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE Grp1 resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF Grp1 resp": "FF FF 05 00 00 00 00 00",
    "===== Group 2 TLVs ==========": "00",
    "Tag 5F2A Grp2 resp": "5F 2A 02 08 40",
    "Tag 9A Grp2 resp": "9A 03 FF FF FF",
    "Tag 9C Grp2 resp": "9C 01 00",
    "Tag 9F03 Grp2 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 Grp2 resp": "9F 09 02 00 01",
    "Tag 9F1A Grp2 resp": "9F 1A 02 08 40",
    "Tag 9F1B Grp2 resp": "9F 1B 04 00 00 17 70",
    "Tag 9F21 Grp2 resp": "9F 21 03 FF FF FF",
    "Tag 9F33 Grp2 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 Grp2 resp": "9F 35 01 22",
    "Tag 9F6E Grp2 resp": "9F 6E 04 D8 E0 00 00",
    "Tag 9F6D Grp2 resp": "9F 6D 01 C0",
    "Tag FFF1 Grp2 resp": "FF F1 06 00 00 00 01 50 00",
    "Tag FFF5 Grp2 resp": "FF F5 06 00 00 00 00 50 00",
    "Tag FFFD Grp2 resp": "FF FD 05 00 00 00 00 00",
    "Tag FFFE Grp2 resp": "FF FE 05 00 00 00 00 00",
    "Tag FFFF Grp2 resp": "FF FF 05 00 00 00 00 00",
    "Tag DFEE5C Grp2 resp": "DF EE 5C 04 00 00 00 3C",
    "===== Group 3 TLVs ==========": "00",
    "Tag 9F15 Grp3 resp": "9F 15 02 00 00",
    "Tag 9F16 Grp3 resp": "9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F1C Grp3 resp": "9F 1C 08 00 00 00 00 00 00 00 00",
    "Tag 9F40 Grp3 resp": "9F 40 05 60 00 00 10 01",
    "Tag 9F4E Grp3 resp": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F53 Grp3 resp": "9F 53 01 00",
    "Tag 9C Grp3 resp": "9C 01 00",
    "Tag 5F2A Grp3 resp": "5F 2A 02 08 40",
    "Tag 5F36 Grp3 resp": "5F 36 01 02",
    "Tag 9F02 Grp3 resp": "9F 02 06 00 00 00 00 00 01",
    "Tag 9F03 Grp3 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 Grp3 resp": "9F 09 02 00 02",
    "Tag 9F1A Grp3 resp": "9F 1A 02 08 40",
    "Tag 9F33 Grp3 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 Grp3 resp": "9F 35 01 22",
    "Tag 9F66 Grp3 resp": "9F 66 04 80 00 40 00",
    "Tag FFF1 Grp3 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF5 Grp3 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFFD Grp3 resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE Grp3 resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF Grp3 resp": "FF FF 05 00 00 00 00 00",
    "Tag 5F2A Grp4 resp": "5F 2A 02 01 24",
    "Tag 9F09 Grp4 resp": "9F 09 02 00 02",
    "Tag 9F1A Grp4 resp": "9F 1A 02 01 24",
    "Tag 9F35 Grp4 resp": "9F 35 01 24",
    "Tag 9F58 Grp4 resp": "9F 58 01 03",
    "Tag 9F59 Grp4 resp": "9F 59 03 90 07 00",
    "Tag 9F5A Grp4 resp": "9F 5A 01 00",
    "Tag 9F5D Grp4 resp": "9F 5D 06 00 00 00 00 50 00",
    "Tag 9F5E Grp4 resp": "9F 5E 02 00 00",
    "Tag 9F5F Grp4 resp": "9F 5F 06 00 00 00 00 00 00",
    "Tag FFFD Grp4 resp": "FF FD 05 00 00 00 00 00",
    "Tag FFFE Grp4 resp": "FF FE 05 00 00 00 00 00",
    "Tag DF891C Grp4 resp": "DF 89 1C 01 03",
    "Tag 9F1B Grp4 resp": "9F 1B 04 00 00 00 00",
    "Tag DF2B Grp4 resp": "DF 2B 01 32",
    "Tag DF2C Grp4 resp": "DF 2C 01 0A",
    "Tag DF2A Grp4 resp": "DF 2A 06 00 00 00 00 50 00",
    "Tag 9F02 Grp4 resp": "9F 02 06 00 00 00 00 02 00",
    "Tag 9F03 Grp4 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 5F36 Grp4 resp": "5F 36 01 02",
    "Tag 9C Grp4 resp": "9C 01 00",
    "Tag FFF5 Grp4 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFFF Grp4 resp": "FF FF 05 00 00 00 00 00",
    "Tag 9F33 Grp4 resp": "9F 33 03 00 08 C8",
    "Tag 9F40 Grp4 resp": "9F 40 05 60 00 00 10 01",
    "===== Group 5 TLVs ==========": "00",
    "Tag 5F2A Grp5 resp": "5F 2A 02 08 40",
    "Tag 5F36 Grp5 resp": "5F 36 01 02",
    "Tag 9A Grp5 resp": "9A 03",
    "Tag 9C Grp5 resp": "9C 01 00",
    "Tag 9F03 Grp5 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 Grp5 resp": "9F 09 02 00 02",
    "Tag 9F15 Grp5 resp": "9F 15 02 11 11",
    "Tag 9F1A Grp5 resp": "9F 1A 02 08 40",
    "Tag 9F1B Grp5 resp": "9F 1B 04 00 00 17 70",
    "Tag 9F1C Grp5 resp": "9F 1C 08 00 00 00 00 00 00 00 00",
    "Tag 9F21 Grp5 resp": "9F 21 03",
    "Tag 9F33 Grp5 resp": "9F 33 03 60 08 08",
    "Tag 9F35 Grp5 resp": "9F 35 01 22",
    "Tag 9F39 Grp5 resp": "9F 39 01 91",
    "Tag 9F40 Grp5 resp": "9F 40 05 60 00 00 10 01",
    "Tag 9F53 Grp5 resp": "9F 53 01 01",
    "Tag 9F6D Grp5 resp": "9F 6D 02 00 01",
    "Tag 9F7C Grp5 resp": "9F 7C 14 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F7E Grp5 resp": "9F 7E 01 00",
    "Tag DF28 Grp5 resp": "DF 28 03 60 08 C8",
    "Tag DF29 Grp5 resp": "DF 29 03 60 08 C8",
    "Tag DF811A Grp5 resp": "DF 81 1A 03 9F 6A 04",
    "Tag DF811E Grp5 resp": "DF 81 1E 01 10",
    "Tag DF8124 Grp5 resp": "DF 81 24 06 00 00 00 03 00 00",
    "Tag DF8125 Grp5 resp": "DF 81 25 06 00 00 00 03 00 00",
    "Tag DF812C Grp5 resp": "DF 81 2C 01 00",
    "Tag FFF1 Grp5 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF2 Grp5 resp": "9F 1E 08",
    "Tag FFF5 Grp5 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFFC Grp5 resp": "FF FC 01 02",
    "Tag FFFD Grp5 resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE Grp5 resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF Grp5 resp": "FF FF 05 00 00 00 00 00",
    "===== Group 6 TLVs ==========": "00",
    "Tag 9F15 Grp6 resp": "9F 15 02 00 00",
    "Tag 9F16 Grp6 resp": "9F 16 0F 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag 9F1C Grp6 resp": "9F 1C 08 00 00 00 00 00 00 00 00",
    "Tag 9F40 Grp6 resp": "9F 40 05 60 00 00 10 01",
    "Tag 9F4E Grp6 resp": "9F 4E 1E 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",
    "Tag FFF2 Grp6 resp": "9F 1E 08",
    "Tag 9F53 Grp6 resp": "9F 53 01 00",
    "Tag 9C Grp6 resp": "9C 01 00",
    "Tag 5F2A Grp6 resp": "5F 2A 02 08 40",
    "Tag 5F36 Grp6 resp": "5F 36 01 02",
    "Tag 9F02 Grp6 resp": "9F 02 06 00 00 00 00 00 01",
    "Tag 9F03 Grp6 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 Grp6 resp": "9F 09 02 00 02",
    "Tag 9F1A Grp6 resp": "9F 1A 02 08 40",
    "Tag 9F1B Grp6 resp": "9F 1B 04 00 00 17 70",
    "Tag 9F33 Grp6 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 Grp6 resp": "9F 35 01 22",
    "Tag 9F66 Grp6 resp": "9F 66 04 80 00 40 00",
    "Tag DF64 Grp6 resp": "DF 64 01 00",
    "Tag FFF0 Grp6 resp": "FF F0 03 02 00 00",
    "Tag FFF1 Grp6 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF4 Grp6 resp": "FF F4 03 01 00 01",
    "Tag FFF5 Grp6 resp": "FF F5 06 00 00 00 00 80 00",
    "===== System AID": "00",
    "Amex AID (CL) resp": "FF E4 01 02 9F 06 06 A0 00 00 00 25 01 FF E1 01 01 FF E5 01 10 FF E9 06 04 00 02 04 01 02 DF EF 2C 01 01 FF E2 01 02",
    "Mc AID (CL) resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 10 10 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 01 02 20 01 02 01 01 02 09 01 FF EA 01 02 FF E2 01 03",
    "QuicPay (JCB App) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 65 90 01 FF E1 01 01 FF E3 01 14 FF E5 01 08 FF E6 01 80 FF E2 01 0E",
    "Maestro AID (CL) resp": "FF E4 01 01 9F 06 07 A0 00 00 00 04 30 60 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 01 02 20 01 02 01 01 02 09 01 FF EA 01 02 FF E2 01 03",
    "Visa AID (CL) resp": "FF E4 01 06 9F 06 07 A0 00 00 00 03 10 10 FF E1 01 01 FF E3 01 14 FF E5 01 10 FF E2 01 06",
    "Electron AID (CL) resp": "FF E4 01 06 9F 06 07 A0 00 00 00 03 20 10 FF E1 01 01 FF E3 01 14 FF E5 01 10 FF E2 01 06",
    "Vintr AID (CL) resp": "FF E4 01 06 9F 06 07 A0 00 00 00 03 30 10 FF E1 01 01 FF E3 01 14 FF E5 01 10 FF E2 01 06",
    "Vplus AID (CL) resp": "FF E4 01 06 9F 06 07 A0 00 00 00 03 80 10 FF E1 01 01 FF E3 01 14 FF E5 01 10 FF E2 01 06",
    "Speed AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 00 65 10 10 FF E1 01 01 FF E3 01 14 FF E5 01 10 FF E2 01 06",
    "MIX App AID (CL) resp": "FF E4 01 00 9F 06 0A A0 00 00 00 02 30 60 D1 58 00 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E2 01 10",
    "Disc AID (CL) resp": "FF E4 01 03 9F 06 07 A0 00 00 03 24 10 10 FF E1 01 01 FF E5 01 10 FF E2 01 0D",
    "Discover AID (CL) resp": "FF E4 01 03 9F 06 07 A0 00 00 01 52 30 10 FF E1 01 01 FF E5 01 10 FF E2 01 0D",
    "Star AID (CL) resp": "FF E4 01 00 9F 06 07 A0 00 00 04 17 01 01 FF E1 01 01 FF E3 01 08 FF E5 01 08 FF E2 01 0F",
    "Interac AID (CL) resp": "FF E4 01 04 9F 06 07 A0 00 00 02 77 10 10 FF E1 01 01 FF E5 01 10 FF E2 01 15",
    "SmartTap AID (CL) resp": "FF E4 01 8E 9F 06 09 A0 00 00 04 76 D0 00 01 11 FF E1 01 01 FF E5 01 10 FF E2 01 17",
    "MasterCard US Maestro": "FF E4 01 05 9F 06 07 A0 00 00 00 04 22 03 FF E1 01 01 FF E3 01 74 FF E5 01 10 FF E9 0C 02 00 05 02 20 05 02 01 05 02 09 05 FF EA 01 02 FF E2 01 03",
}
# Commands and timeouts (same as in GRDP002.txt), used if SendCommand fails
TID_COMMANDS = {
    "Get Params (03-02)": ("IDG", "03 02", 1000),
    "Get all Groups (03-06) Group0": ("IDG", "03 06 FF E4 01 00", 1000),
    "Get all Groups (03-06) Group1": ("IDG", "03 06 FF E4 01 01", 1000),
    "Get all Groups (03-06) Group2": ("IDG", "03 06 FF E4 01 02", 1000),
    "Get all Groups (03-06) Group3": ("IDG", "03 06 FF E4 01 03", 1000),
    "Get all Groups (03-06) Group4": ("IDG", "03 06 FF E4 01 04", 1000),
    "Get all Groups (03-06) Group5": ("IDG", "03 06 FF E4 01 05", 1000),
    "Get all Groups (03-06) Group6": ("IDG", "03 06 FF E4 01 06", 1000),
    "Get all AIDs (03-05)": ("IDG", "03 05", 1000),
    "Get all Groups (03-07)": ("IDG", "03 07", 5000),
}

replies = []         # replies of the last command
sent_at = 0          # when the last command was sent, in ms
paused_ms = 0        # pause() time since the last command
reply_timeout_ms = 0 # timeout of the last command (TIMEOUT: in the .txt file)
watch = Stopwatch.StartNew()


def log(text):
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line.strip():
            DL.SetWindowText("Black", line)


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


def summary():
    if DL.bIsStopRun and DL.fails == 0:
        fail("Stopped by the user")
    if DL.fails + DL.warnings > 0:
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")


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
    reply_ms = None
    if ok:
        read_replies(elapsed)
        if replies:
            reply_ms = elapsed
    listen_for_answer()
    if replies and reply_ms is None:
        reply_ms = watch.Elapsed.TotalMilliseconds - sent_at
    if not replies:
        DL.SetWindowText("Orange", "[" + name + "] no response")
    if body in ("03 05", "03 07"):
        check_get_all_time(body, reply_ms)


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


def message(text, title=""):
    DL.ShowMessageBox(title, text, 0)
    return 1


def find(name, table):
    # Find a name in a table; upper/lower case and extra spaces do not matter
    if name in table:
        return name
    for key in table:
        if " ".join(key.split()).lower() == " ".join(name.split()).lower():
            return key
    return None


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


result = 1
errCnt = 0
errorCounter = 0
notify = 0

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GRDP002")
notify = message("Must load F/W via J-Link before running this case. Click OK to start test.")
log("--- Get Params (03-02)")
send("Get Params (03-02)")
pause(1000)
result = wait("Tag 9A resp", 300)

if not result:
    log("***Parameter Tag 9A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9A: PASS")
result = wait("Tag 9F21 resp", 300)

if not result:
    log("***Parameter Tag 9F21 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F21: PASS")
result = wait("Tag 9F15 resp", 300)

if not result:
    log("***Parameter Tag 9F15 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F15: PASS")
result = wait("Tag 9F16 resp", 300)

if not result:
    log("***Parameter Tag 9F16 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F16: PASS")
result = wait("Tag 9F1C resp", 300)

if not result:
    log("***Parameter Tag 9F1C is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1C: PASS")
result = wait("Tag 9F40 resp", 300)

if not result:
    log("***Parameter Tag 9F40 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F40: PASS")
result = wait("Tag 9F4E resp", 300)

if not result:
    log("***Parameter Tag 9F4E is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F4E: PASS")
result = wait("Tag 9F7C resp", 300)

if not result:
    log("***Parameter Tag 9F7C is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F7C: PASS")
result = wait("Tag 9F53 resp", 300)

if not result:
    log("***Parameter Tag 9F53 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F53: PASS")
result = wait("Tag DF65 resp", 300)

if not result:
    log("***Parameter Tag DF65 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF65: PASS")
result = wait("Tag DF66 resp", 300)

if not result:
    log("***Parameter Tag DF66 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF66: PASS")
result = wait("Tag DF68 resp", 300)

if not result:
    log("***Parameter Tag DF68 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF68: PASS")
result = wait("Tag DF6A resp", 300)

if not result:
    log("***Parameter Tag DF6A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF6A: PASS")
result = wait("Tag DF75 resp", 300)

if not result:
    log("***Parameter Tag DF75 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF75: PASS")
result = wait("Tag DF7C resp", 300)

if not result:
    log("***Parameter Tag DF7C is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF7C: PASS")
result = wait("Tag DF7D resp", 300)

if not result:
    log("***Parameter Tag DF7D is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF7D: PASS")
result = wait("Tag DF7F resp", 300)

if not result:
    log("***Parameter Tag DF7F is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF7F: PASS")
result = wait("Tag FFF2 resp", 300)

if not result:
    log("***Parameter Tag FFF2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF2: PASS")
result = wait("Tag FFF3 resp", 300)

if not result:
    log("***Parameter Tag FFF3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF3: PASS")
result = wait("Tag FFF7 resp", 300)

if not result:
    log("***Parameter Tag FFF7 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF7: PASS")
result = wait("Tag FFF8 resp", 300)

if not result:
    log("***Parameter Tag FFF8 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF8: PASS")
result = wait("Tag FFF9 resp", 300)

if not result:
    log("***Parameter Tag FFF9 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF9: PASS")
result = wait("Tag FFFA resp", 300)

if not result:
    log("***Parameter Tag FFFA is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFA: PASS")
result = wait("Tag FFFB resp", 300)

if not result:
    log("***Parameter Tag FFFB is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFB: PASS")
result = wait("Tag DF891B resp", 300)

if not result:
    log("***Parameter Tag DF891B is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF891B: PASS")
result = wait("Tag FFEE20 resp", 300)

if not result:
    log("***Parameter Tag FFEE20 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFEE20: PASS")
result = wait("Tag 9C resp", 300)

if not result:
    log("***Parameter Tag 9C is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 5F2A resp", 300)

if not result:
    log("***Parameter Tag 5F2A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 5F36 resp", 300)

if not result:
    log("***Parameter Tag 5F36 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9F02 resp", 300)

if not result:
    log("***Parameter Tag 9F02 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F02: PASS")
result = wait("Tag 9F03 resp", 300)

if not result:
    log("***Parameter Tag 9F03 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 resp", 300)

if not result:
    log("***Parameter Tag 9F09 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F1A resp", 300)

if not result:
    log("***Parameter Tag 9F1A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F1B resp", 300)

if not result:
    log("***Parameter Tag 9F1B is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1B: PASS")
result = wait("Tag 9F33 resp", 300)

if not result:
    log("***Parameter Tag 9F33 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 resp", 300)

if not result:
    log("***Parameter Tag 9F35 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F66 resp", 300)

if not result:
    log("***Parameter Tag 9F66 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F66: PASS")
result = wait("Tag DF64 resp", 300)

if not result:
    log("***Parameter Tag DF64 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF64: PASS")
result = wait("Tag FFF0 resp", 300)

if not result:
    log("***Parameter Tag FFF0 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF0: PASS")
result = wait("Tag FFF1 resp", 300)

if not result:
    log("***Parameter Tag FFF1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF4 resp", 300)

if not result:
    log("***Parameter Tag FFF4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF4: PASS")
result = wait("Tag FFF5 resp", 300)

if not result:
    log("***Parameter Tag FFF5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFD resp", 300)

if not result:
    log("***Parameter Tag FFFD is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE resp", 300)

if not result:
    log("***Parameter Tag FFFE is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag FFFF resp", 300)

if not result:
    log("***Parameter Tag FFFF is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
result = wait("Tag DFED3F resp", 300)

if not result:
    log("***Parameter Tag DFED3F is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFED3F: PASS")
result = wait("Tag DFED49 resp", 300)

if not result:
    log("***Parameter Tag DFED49 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFED49: PASS")
result = wait("Tag FFEE1D resp", 300)

if not result:
    log("***Parameter Tag FFEE1D is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFEE1D: PASS")
result = wait("Tag DFEF4B resp", 300)

if not result:
    log("***Parameter Tag DFEF4B is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF4B: PASS")
result = wait("Tag DFEE3A resp", 300)

if not result:
    log("***Parameter Tag DFEE3A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEE3A: PASS")
result = wait("Tag DFEF6E resp", 300)

if not result:
    log("***Parameter Tag DFEF6E is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF6E: PASS")
result = wait("Tag DFEF6F resp", 300)

if not result:
    log("***Parameter Tag DFEF6F is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF6F: PASS")
result = wait("Tag DFEF72 resp", 300)

if not result:
    log("***Parameter Tag DFEF72 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF72: PASS")
log("--- Get all Groups (03-06) Group 0")
send("Get all Groups (03-06) Group0")
pause(1000)
result = wait("Tag 5F2A resp", 300)

if not result:
    log("***Parameter Tag 5F2A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 5F36 resp", 300)

if not result:
    log("***Parameter Tag 5F36 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9C resp", 300)

if not result:
    log("***Parameter Tag 9C is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 9F02 resp", 300)

if not result:
    log("***Parameter Tag 9F02 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F02: PASS")
result = wait("Tag 9F03 resp", 300)

if not result:
    log("***Parameter Tag 9F03 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 resp", 300)

if not result:
    log("***Parameter Tag 9F09 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F1A resp", 300)

if not result:
    log("***Parameter Tag 9F1A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F1B resp", 300)

if not result:
    log("***Parameter Tag 9F1B is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1B: PASS")
result = wait("Tag 9F33 resp", 300)

if not result:
    log("***Parameter Tag 9F33 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 resp", 300)

if not result:
    log("***Parameter Tag 9F35 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F66 resp", 300)

if not result:
    log("***Parameter Tag 9F66 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F66: PASS")
result = wait("Tag DF64 resp", 300)

if not result:
    log("***Parameter Tag DF64 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF64: PASS")
result = wait("Tag DFEF4B resp", 300)

if not result:
    log("***Parameter Tag DFEF4B is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF4B: PASS")
result = wait("Tag DFEE3A resp", 300)

if not result:
    log("***Parameter Tag DFEE3A is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEE3A: PASS")
result = wait("Tag DFEF6E resp", 300)

if not result:
    log("***Parameter Tag DFEF6E is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF6E: PASS")
result = wait("Tag DFEF6F resp", 300)

if not result:
    log("***Parameter Tag DFEF6F is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF6F: PASS")
result = wait("Tag DFED3F resp", 300)

if not result:
    log("***Parameter Tag DFED3F is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFED3F: PASS")
result = wait("Tag DFED49 resp", 300)

if not result:
    log("***Parameter Tag DFED49 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFED49: PASS")
result = wait("Tag DFEF72 resp", 300)

if not result:
    log("***Parameter Tag DFEF72 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEF72: PASS")
result = wait("Tag FFF0 resp", 300)

if not result:
    log("***Parameter Tag FFF0 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF0: PASS")
result = wait("Tag FFF1 resp", 300)

if not result:
    log("***Parameter Tag FFF1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF4 resp", 300)

if not result:
    log("***Parameter Tag FFF4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF4: PASS")
result = wait("Tag FFF5 resp", 300)

if not result:
    log("***Parameter Tag FFF5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFD resp", 300)

if not result:
    log("***Parameter Tag FFFD is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE resp", 300)

if not result:
    log("***Parameter Tag FFFE is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag FFFF resp", 300)

if not result:
    log("***Parameter Tag FFFF is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
result = wait("Tag FFEE1D resp", 300)

if not result:
    log("***Parameter Tag FFEE1D is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFEE1D : PASS")
result = wait("Tag FFEE20 resp", 300)

if not result:
    log("***Parameter Tag FFEE20 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFEE20 : PASS")
log("--- Get all Groups (03-06) Group 1")
send("Get all Groups (03-06) Group1")
pause(1000)
result = wait("Tag 5F2A Grp1 resp", 300)

if not result:
    log("***Parameter Tag 5F2A in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 5F36 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 5F36 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9A Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9A in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9A: PASS")
result = wait("Tag 9C Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9C in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 9F03 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F03 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F09 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F15 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F15 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F15: PASS")
result = wait("Tag 9F1A Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F1A in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F1C Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F1C in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1C: PASS")
result = wait("Tag 9F21 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F21 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F21: PASS")
result = wait("Tag 9F33 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F33 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F35 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F39 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F39 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F39: PASS")
result = wait("Tag 9F40 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F40 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F40: PASS")
result = wait("Tag 9F53 Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F53 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F53: PASS")
result = wait("Tag 9F6D Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F6D in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F6D: PASS")
result = wait("Tag 9F7C Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F7C in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F7C: PASS")
result = wait("Tag 9F7E Grp1 resp", 300)

if not result:
    log("***Parameter Tag 9F7E in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F7E: PASS")
result = wait("Tag DF8119 Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF8119 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8119: PASS")
result = wait("Tag DF8118 Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF8118 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8118: PASS")
result = wait("Tag DF811A Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF811A in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF811A: PASS")
result = wait("Tag DF811E Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF811E in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF811E: PASS")
result = wait("Tag DF8123 Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF8123 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8123: PASS")
result = wait("Tag DF8124 Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF8124 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8124: PASS")
result = wait("Tag DF8125 Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF8125 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8125: PASS")
result = wait("Tag DF812C Grp1 resp", 300)

if not result:
    log("***Parameter Tag DF812C in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF812C: PASS")
result = wait("Tag FFF1 Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFF1 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF2 Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFF2 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF2: PASS")
result = wait("Tag FFF5 Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFF5 in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFC Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFFC in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFC: PASS")
result = wait("Tag FFFD Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFFD in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFFE in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag FFFF Grp1 resp", 300)

if not result:
    log("***Parameter Tag FFFF in group 1 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
log("--- Get all Groups (03-06) Group 2")
send("Get all Groups (03-06) Group2")
pause(1000)
result = wait("Tag 5F2A Grp2 resp", 300)

if not result:
    log("***Parameter Tag 5F2A in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 9A Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9A in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9A: PASS")
result = wait("Tag 9C Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9C in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 9F03 Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F03 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F09 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F1A Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F1A in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F1B Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F1B in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1B: PASS")
result = wait("Tag 9F21 Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F21 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F21: PASS")
result = wait("Tag 9F33 Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F33 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F35 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F6E Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F6E in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F6E: PASS")
result = wait("Tag 9F6D Grp2 resp", 300)

if not result:
    log("***Parameter Tag 9F6D in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F6D: PASS")
result = wait("Tag FFF1 Grp2 resp", 300)

if not result:
    log("***Parameter Tag FFF1 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF5 Grp2 resp", 300)

if not result:
    log("***Parameter Tag FFF5 in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFD Grp2 resp", 300)

if not result:
    log("***Parameter Tag FFFD in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE Grp2 resp", 300)

if not result:
    log("***Parameter Tag FFFE in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag FFFF Grp2 resp", 300)

if not result:
    log("***Parameter Tag FFFF in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
result = wait("Tag DFEE5C Grp2 resp", 300)

if not result:
    log("***Parameter Tag DFEE5C in group 2 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DFEE5C: PASS")
log("--- Get all Groups (03-06) Group 3")
send("Get all Groups (03-06) Group3")
pause(1000)
result = wait("Tag 9F15 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F15 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F15: PASS")
result = wait("Tag 9F16 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F16 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F16: PASS")
result = wait("Tag 9F1C Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F1C in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1C: PASS")
result = wait("Tag 9F40 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F40 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F40: PASS")
result = wait("Tag 9F4E Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F4E in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F4E: PASS")
result = wait("Tag 9F53 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F53 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F53: PASS")
result = wait("Tag 9C Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9C in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 5F2A Grp3 resp", 300)

if not result:
    log("***Parameter Tag 5F2A in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 5F36 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 5F36 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9F02 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F02 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F02: PASS")
result = wait("Tag 9F03 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F03 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F09 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F1A Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F1A in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F33 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F33 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F35 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F66 Grp3 resp", 300)

if not result:
    log("***Parameter Tag 9F66 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F66: PASS")
result = wait("Tag FFF1 Grp3 resp", 300)

if not result:
    log("***Parameter Tag FFF1 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF5 Grp3 resp", 300)

if not result:
    log("***Parameter Tag FFF5 in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFD Grp3 resp", 300)

if not result:
    log("***Parameter Tag FFFD in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE Grp3 resp", 300)

if not result:
    log("***Parameter Tag FFFE in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag FFFF Grp3 resp", 300)

if not result:
    log("***Parameter Tag FFFF in group 3 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
log("--- Get all Groups (03-06) Group 4")
send("Get all Groups (03-06) Group4")
pause(1000)
result = wait("Tag 5F2A Grp4 resp", 300)

if not result:
    log("***Parameter Tag 5F2A in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 9F09 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F09 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F1A Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F1A in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F35 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F35 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F58 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F58 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F58: PASS")
result = wait("Tag 9F59 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F59 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F59: PASS")
result = wait("Tag 9F5A Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F5A in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F5A: PASS")
result = wait("Tag 9F5D Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F5D in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F5D: PASS")
result = wait("Tag 9F5E Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F5E in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F5E: PASS")
result = wait("Tag 9F5F Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F5F in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F5F: PASS")
result = wait("Tag FFFD Grp4 resp", 300)

if not result:
    log("***Parameter Tag FFFD in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE Grp4 resp", 300)

if not result:
    log("***Parameter Tag FFFE in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag DF891C Grp4 resp", 300)

if not result:
    log("***Parameter Tag DF891C in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF891C: PASS")
result = wait("Tag 9F1B Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F1B in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1B: PASS")
result = wait("Tag DF2B Grp4 resp", 300)

if not result:
    log("***Parameter Tag DF2B in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF2B: PASS")
result = wait("Tag DF2C Grp4 resp", 300)

if not result:
    log("***Parameter Tag DF2C in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF2C: PASS")
result = wait("Tag DF2A Grp4 resp", 300)

if not result:
    log("***Parameter Tag DF2A in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF2A: PASS")
result = wait("Tag 9F02 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F02 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F02 : PASS")
result = wait("Tag 9F03 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F03 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 5F36 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 5F36 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9C Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9C in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag FFF5 Grp4 resp", 300)

if not result:
    log("***Parameter Tag FFF5 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFF Grp4 resp", 300)

if not result:
    log("***Parameter Tag FFFF in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
result = wait("Tag 9F33 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F33 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F40 Grp4 resp", 300)

if not result:
    log("***Parameter Tag 9F40 in group 4 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F40: PASS")
log("--- Get all Groups (03-06) Group 5")
send("Get all Groups (03-06) Group5")
pause(1000)
result = wait("Tag 5F2A Grp5 resp", 300)

if not result:
    log("***Parameter Tag 5F2A in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 5F36 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 5F36 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9A Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9A in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9A: PASS")
result = wait("Tag 9C Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9C in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 9F03 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F03 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F09 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F15 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F15 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F15: PASS")
result = wait("Tag 9F1A Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F1A in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F1B Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F1B in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1B: PASS")
result = wait("Tag 9F1C Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F1C in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1C: PASS")
result = wait("Tag 9F21 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F21 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F21: PASS")
result = wait("Tag 9F33 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F33 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F35 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F39 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F39 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F39: PASS")
result = wait("Tag 9F40 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F40 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F40: PASS")
result = wait("Tag 9F53 Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F53 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F53: PASS")
result = wait("Tag 9F6D Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F6D in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F6D: PASS")
result = wait("Tag 9F7C Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F7C in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F7C: PASS")
result = wait("Tag 9F7E Grp5 resp", 300)

if not result:
    log("***Parameter Tag 9F7E in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F7E: PASS")
result = wait("Tag DF28 Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF28 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF28: PASS")
result = wait("Tag DF29 Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF29 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF29: PASS")
result = wait("Tag DF811A Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF811A in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF811A: PASS")
result = wait("Tag DF811E Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF811E in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF811E: PASS")
result = wait("Tag DF8124 Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF8124 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8124: PASS")
result = wait("Tag DF8125 Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF8125 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF8125: PASS")
result = wait("Tag DF812C Grp5 resp", 300)

if not result:
    log("***Parameter Tag DF812C in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF812C: PASS")
result = wait("Tag FFF1 Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFF1 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF2 Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFF2 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF2: PASS")
result = wait("Tag FFF5 Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFF5 in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
result = wait("Tag FFFC Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFFC in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFC: PASS")
result = wait("Tag FFFD Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFFD in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFD: PASS")
result = wait("Tag FFFE Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFFE in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFE: PASS")
result = wait("Tag FFFF Grp5 resp", 300)

if not result:
    log("***Parameter Tag FFFF in group 5 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFFF: PASS")
log("--- Get all Groups (03-06) Group 6")
send("Get all Groups (03-06) Group6")
pause(1000)
result = wait("Tag 9F15 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F15 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F15: PASS")
result = wait("Tag 9F16 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F16 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F16: PASS")
result = wait("Tag 9F1C Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F1C in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1C: PASS")
result = wait("Tag 9F40 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F40 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F40: PASS")
result = wait("Tag 9F4E Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F4E in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F4E: PASS")
result = wait("Tag FFF2 Grp6 resp", 300)

if not result:
    log("***Parameter Tag FFF2 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF2: PASS")
result = wait("Tag 9F53 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F53 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F53: PASS")
result = wait("Tag 9C Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9C in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9C: PASS")
result = wait("Tag 5F2A Grp6 resp", 300)

if not result:
    log("***Parameter Tag 5F2A in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F2A: PASS")
result = wait("Tag 5F36 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 5F36 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 5F36: PASS")
result = wait("Tag 9F02 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F02 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F02: PASS")
result = wait("Tag 9F03 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F03 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F03: PASS")
result = wait("Tag 9F09 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F09 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F09: PASS")
result = wait("Tag 9F1A Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F1A in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1A: PASS")
result = wait("Tag 9F1B Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F1B in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F1B: PASS")
result = wait("Tag 9F33 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F33 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F33: PASS")
result = wait("Tag 9F35 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F35 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F35: PASS")
result = wait("Tag 9F66 Grp6 resp", 300)

if not result:
    log("***Parameter Tag 9F66 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag 9F66: PASS")
result = wait("Tag DF64 Grp6 resp", 300)

if not result:
    log("***Parameter Tag DF64 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag DF64: PASS")
result = wait("Tag FFF0 Grp6 resp", 300)

if not result:
    log("***Parameter Tag FFF0 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF0: PASS")
result = wait("Tag FFF1 Grp6 resp", 300)

if not result:
    log("***Parameter Tag FFF1 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF1: PASS")
result = wait("Tag FFF4 Grp6 resp", 300)

if not result:
    log("***Parameter Tag FFF4 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF4: PASS")
result = wait("Tag FFF5 Grp6 resp", 300)

if not result:
    log("***Parameter Tag FFF5 in group 6 is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Tag FFF5: PASS")
log("--- Get all AIDs (03-05)")
send("Get all AIDs (03-05)")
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
result = wait("QuicPay (JCB App) resp", 500)

if not result:
    log("***QuicPay (JCB App) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("QuicPay AID: PASS")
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
result = wait("Vplus AID (CL) resp", 500)

if not result:
    log("***Vplus AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Vplus AID: PASS")
result = wait("Speed AID (CL) resp", 500)

if not result:
    log("***Speed AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Speed AID: PASS")
result = wait("MIX App AID (CL) resp", 500)

if not result:
    log("***MIX App AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("MIX AID: PASS")
result = wait("Disc AID (CL) resp", 500)

if not result:
    log("***Disc AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Disc AID: PASS")
result = wait("Discover AID (CL) resp", 500)

if not result:
    log("***Discover AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Discover AID: PASS")
result = wait("Star AID (CL) resp", 500)

if not result:
    log("***Star AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Star AID: PASS")
result = wait("Interac AID (CL) resp", 500)

if not result:
    log("***Interac AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("Interac AID: PASS")
result = wait("SmartTap AID (CL) resp", 500)

if not result:
    log("***SmartTap AID (CL) resp is missing match.")
    errorCounter = errorCounter + 1
else:
    log("SmartTap AID: PASS")
result = wait("MasterCard US Maestro", 500)

if not result:
    log("***MasterCard US Maestro is missing match.")
    errorCounter = errorCounter + 1
else:
    log("MasterCard US AID: PASS")

if errorCounter:
    log("Found %s errors in testing. Please check the log file for details." % errorCounter)
    result = 0

if not result:
    fail("Final result = FAILED")
summary()
