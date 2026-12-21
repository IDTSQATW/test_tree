import sys
import time
RetOfStep = True
Result= True

Key='0123456789abcdeffedcba9876543210'
MacKey='0123456789abcdeffedcba9876543210'
PAN=''
strKey = '0123456789ABCDEFFEDCBA9876543210'

MIN_TIMEOUT = 1000
# Docklight send sequences:  name -> (TID in GRDP002.txt, command body, original frame)
SEQ = {
    "Get Params (03-02)": ("Get Params (03-02)", "03 02", "56 69 56 4F 74 65 63 68 32 00 03 02 00 00 5B 91"),
    "Get all Groups (03-06) Group0": ("Get all Groups (03-06) Group0", "03 06 FF E4 01 00", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 00 B7 52"),
    "Get all Groups (03-06) Group1": ("Get all Groups (03-06) Group1", "03 06 FF E4 01 01", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 01 96 42"),
    "Get all Groups (03-06) Group2": ("Get all Groups (03-06) Group2", "03 06 FF E4 01 02", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 02 F5 72"),
    "Get all Groups (03-06) Group3": ("Get all Groups (03-06) Group3", "03 06 FF E4 01 03", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 03 00 00"),
    "Get all Groups (03-06) Group4": ("Get all Groups (03-06) Group4", "03 06 FF E4 01 04", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 04 00 00"),
    "Get all Groups (03-06) Group5": ("Get all Groups (03-06) Group5", "03 06 FF E4 01 05", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 05 00 00"),
    "Get all Groups (03-06) Group6": ("Get all Groups (03-06) Group6", "03 06 FF E4 01 06", "56 69 56 4F 74 65 63 68 32 00 03 06 00 04 FF E4 01 06 00 00"),
    "Get all AIDs (03-05)": ("Get all AIDs (03-05)", "03 05", "56 69 56 4F 74 65 63 68 32 00 03 05 00 00 CB 14"),
    "Get all Groups (03-07)": ("Get all Groups (03-07)", "03 07", "56 69 56 4F 74 65 63 68 32 00 03 07 00 00 AB 7A"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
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
    "Tag 5F2A resp": "5F 2A 02 08 40",
    "Tag 5F36 resp": "5F 36 01 02",
    "Tag 9C resp": "9C 01 00",
    "Tag 9F02 resp": "9F 02 06 00 00 00 00 00 01",
    "Tag 9F03 resp": "9F 03 06 00 00 00 00 00 00",
    "Tag 9F09 resp": "9F 09 02 00 02",
    "Tag 9F1A resp": "9F 1A 02 08 40",
    "Tag 9F1B resp": "9F 1B 04 00 00 17 70",
    "Tag 9F33 resp": "9F 33 03 00 08 E8",
    "Tag 9F35 resp": "9F 35 01 22",
    "Tag 9F66 resp": "9F 66 04 80 00 40 00",
    "Tag DF64 resp": "DF 64 01 00",
    "Tag DFEF4B resp": "DF EF 4B 03 12 B6 00",
    "Tag DFEE3A resp": "DF EE 3A 02 00 00",
    "Tag DFEF6E resp": "DF EF 6E 02 0D 0D",
    "Tag DFEF6F resp": "DF EF 6F 01 30",
    "Tag DFED3F resp": "DF ED 3F 01 00",
    "Tag DFED49 resp": "DF ED 49 01 00",
    "Tag DFEF72 resp": "DF EF 72 01 00",
    "Tag FFF0 resp": "FF F0 03 02 00 00",
    "Tag FFF1 resp": "FF F1 06 00 00 00 01 00 00",
    "Tag FFF4 resp": "FF F4 03 01 00 01",
    "Tag FFF5 resp": "FF F5 06 00 00 00 00 80 00",
    "Tag FFFD resp": "FF FD 05 F8 50 AC F8 00",
    "Tag FFFE resp": "FF FE 05 F8 50 AC A0 00",
    "Tag FFFF resp": "FF FF 05 00 00 00 00 00",
    "Tag FFEE1D resp": "FF EE 1D 05 04 04 2A 0C 31",
    "Tag FFEE20 resp": "FF EE 20 02 05 DC",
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
RX_ORDER = ["===== Global TLVs ==========", "Tag 9A resp", "Tag 9F21 resp", "Tag 9F15 resp", "Tag 9F16 resp", "Tag 9F1C resp", "Tag 9F40 resp", "Tag 9F4E resp", "Tag 9F7C resp", "Tag 9F53 resp", "Tag DF65 resp", "Tag DF66 resp", "Tag DF68 resp", "Tag DF6A resp", "Tag DF75 resp", "Tag DF7C resp", "Tag DF7D resp", "Tag DF7F resp", "Tag FFF2 resp", "Tag FFF3 resp", "Tag FFF7 resp", "Tag FFF8 resp", "Tag FFF9 resp", "Tag FFFA resp", "Tag FFFB resp", "Tag DF891B resp", "Tag FFEE20 resp", "Tag 9C resp", "Tag 5F2A resp", "Tag 5F36 resp", "Tag 9F02 resp", "Tag 9F03 resp", "Tag 9F09 resp", "Tag 9F1A resp", "Tag 9F1B resp", "Tag 9F33 resp", "Tag 9F35 resp", "Tag 9F66 resp", "Tag DF64 resp", "Tag FFF0 resp", "Tag FFF1 resp", "Tag FFF4 resp", "Tag FFF5 resp", "Tag FFFD resp", "Tag FFFE resp", "Tag FFFF resp", "Tag DFED3F resp", "Tag DFED49 resp", "Tag FFEE1D resp", "Tag DFEF4B resp", "Tag DFEE3A resp", "Tag DFEF6E resp", "Tag DFEF6F resp", "Tag DFEF72 resp", "===== Group 0 TLVs ==========", "Tag 5F2A resp", "Tag 5F36 resp", "Tag 9C resp", "Tag 9F02 resp", "Tag 9F03 resp", "Tag 9F09 resp", "Tag 9F1A resp", "Tag 9F1B resp", "Tag 9F33 resp", "Tag 9F35 resp", "Tag 9F66 resp", "Tag DF64 resp", "Tag DFEF4B resp", "Tag DFEE3A resp", "Tag DFEF6E resp", "Tag DFEF6F resp", "Tag DFED3F resp", "Tag DFED49 resp", "Tag DFEF72 resp", "Tag FFF0 resp", "Tag FFF1 resp", "Tag FFF4 resp", "Tag FFF5 resp", "Tag FFFD resp", "Tag FFFE resp", "Tag FFFF resp", "Tag FFEE1D resp", "Tag FFEE20 resp", "===== Group 1 TLVs ==========", "Tag 5F2A Grp1 resp", "Tag 5F36 Grp1 resp", "Tag 9A Grp1 resp", "Tag 9C Grp1 resp", "Tag 9F03 Grp1 resp", "Tag 9F09 Grp1 resp", "Tag 9F15 Grp1 resp", "Tag 9F1A Grp1 resp", "Tag 9F1C Grp1 resp", "Tag 9F21 Grp1 resp", "Tag 9F33 Grp1 resp", "Tag 9F35 Grp1 resp", "Tag 9F39 Grp1 resp", "Tag 9F40 Grp1 resp", "Tag 9F53 Grp1 resp", "Tag 9F6D Grp1 resp", "Tag 9F7C Grp1 resp", "Tag 9F7E Grp1 resp", "Tag DF8119 Grp1 resp", "Tag DF8118 Grp1 resp", "Tag DF811A Grp1 resp", "Tag DF811E Grp1 resp", "Tag DF8123 Grp1 resp", "Tag DF8124 Grp1 resp", "Tag DF8125 Grp1 resp", "Tag DF812C Grp1 resp", "Tag FFF1 Grp1 resp", "Tag FFF2 Grp1 resp", "Tag FFF5 Grp1 resp", "Tag FFFC Grp1 resp", "Tag FFFD Grp1 resp", "Tag FFFE Grp1 resp", "Tag FFFF Grp1 resp", "===== Group 2 TLVs ==========", "Tag 5F2A Grp2 resp", "Tag 9A Grp2 resp", "Tag 9C Grp2 resp", "Tag 9F03 Grp2 resp", "Tag 9F09 Grp2 resp", "Tag 9F1A Grp2 resp", "Tag 9F1B Grp2 resp", "Tag 9F21 Grp2 resp", "Tag 9F33 Grp2 resp", "Tag 9F35 Grp2 resp", "Tag 9F6E Grp2 resp", "Tag 9F6D Grp2 resp", "Tag FFF1 Grp2 resp", "Tag FFF5 Grp2 resp", "Tag FFFD Grp2 resp", "Tag FFFE Grp2 resp", "Tag FFFF Grp2 resp", "Tag DFEE5C Grp2 resp", "===== Group 3 TLVs ==========", "Tag 9F15 Grp3 resp", "Tag 9F16 Grp3 resp", "Tag 9F1C Grp3 resp", "Tag 9F40 Grp3 resp", "Tag 9F4E Grp3 resp", "Tag 9F53 Grp3 resp", "Tag 9C Grp3 resp", "Tag 5F2A Grp3 resp", "Tag 5F36 Grp3 resp", "Tag 9F02 Grp3 resp", "Tag 9F03 Grp3 resp", "Tag 9F09 Grp3 resp", "Tag 9F1A Grp3 resp", "Tag 9F33 Grp3 resp", "Tag 9F35 Grp3 resp", "Tag 9F66 Grp3 resp", "Tag FFF1 Grp3 resp", "Tag FFF5 Grp3 resp", "Tag FFFD Grp3 resp", "Tag FFFE Grp3 resp", "Tag FFFF Grp3 resp", "Tag 5F2A Grp4 resp", "Tag 9F09 Grp4 resp", "Tag 9F1A Grp4 resp", "Tag 9F35 Grp4 resp", "Tag 9F58 Grp4 resp", "Tag 9F59 Grp4 resp", "Tag 9F5A Grp4 resp", "Tag 9F5D Grp4 resp", "Tag 9F5E Grp4 resp", "Tag 9F5F Grp4 resp", "Tag FFFD Grp4 resp", "Tag FFFE Grp4 resp", "Tag DF891C Grp4 resp", "Tag 9F1B Grp4 resp", "Tag DF2B Grp4 resp", "Tag DF2C Grp4 resp", "Tag DF2A Grp4 resp", "Tag 9F02 Grp4 resp", "Tag 9F03 Grp4 resp", "Tag 5F36 Grp4 resp", "Tag 9C Grp4 resp", "Tag FFF5 Grp4 resp", "Tag FFFF Grp4 resp", "Tag 9F33 Grp4 resp", "Tag 9F40 Grp4 resp", "===== Group 5 TLVs ==========", "Tag 5F2A Grp5 resp", "Tag 5F36 Grp5 resp", "Tag 9A Grp5 resp", "Tag 9C Grp5 resp", "Tag 9F03 Grp5 resp", "Tag 9F09 Grp5 resp", "Tag 9F15 Grp5 resp", "Tag 9F1A Grp5 resp", "Tag 9F1B Grp5 resp", "Tag 9F1C Grp5 resp", "Tag 9F21 Grp5 resp", "Tag 9F33 Grp5 resp", "Tag 9F35 Grp5 resp", "Tag 9F39 Grp5 resp", "Tag 9F40 Grp5 resp", "Tag 9F53 Grp5 resp", "Tag 9F6D Grp5 resp", "Tag 9F7C Grp5 resp", "Tag 9F7E Grp5 resp", "Tag DF28 Grp5 resp", "Tag DF29 Grp5 resp", "Tag DF811A Grp5 resp", "Tag DF811E Grp5 resp", "Tag DF8124 Grp5 resp", "Tag DF8125 Grp5 resp", "Tag DF812C Grp5 resp", "Tag FFF1 Grp5 resp", "Tag FFF2 Grp5 resp", "Tag FFF5 Grp5 resp", "Tag FFFC Grp5 resp", "Tag FFFD Grp5 resp", "Tag FFFE Grp5 resp", "Tag FFFF Grp5 resp", "===== Group 6 TLVs ==========", "Tag 9F15 Grp6 resp", "Tag 9F16 Grp6 resp", "Tag 9F1C Grp6 resp", "Tag 9F40 Grp6 resp", "Tag 9F4E Grp6 resp", "Tag FFF2 Grp6 resp", "Tag 9F53 Grp6 resp", "Tag 9C Grp6 resp", "Tag 5F2A Grp6 resp", "Tag 5F36 Grp6 resp", "Tag 9F02 Grp6 resp", "Tag 9F03 Grp6 resp", "Tag 9F09 Grp6 resp", "Tag 9F1A Grp6 resp", "Tag 9F1B Grp6 resp", "Tag 9F33 Grp6 resp", "Tag 9F35 Grp6 resp", "Tag 9F66 Grp6 resp", "Tag DF64 Grp6 resp", "Tag FFF0 Grp6 resp", "Tag FFF1 Grp6 resp", "Tag FFF4 Grp6 resp", "Tag FFF5 Grp6 resp", "===== System AID", "Amex AID (CL) resp", "Mc AID (CL) resp", "QuicPay (JCB App) resp", "Maestro AID (CL) resp", "Visa AID (CL) resp", "Electron AID (CL) resp", "Vintr AID (CL) resp", "Vplus AID (CL) resp", "Speed AID (CL) resp", "MIX App AID (CL) resp", "Disc AID (CL) resp", "Discover AID (CL) resp", "Star AID (CL) resp", "Interac AID (CL) resp", "SmartTap AID (CL) resp", "MasterCard US Maestro"]

# =====================================================================
#  Docklight -> NGAT helper functions (auto generated, do not edit)
# =====================================================================
class _EmptyT(object):
    def __str__(self): return ""
    def __repr__(self): return "Empty"
    def __nonzero__(self): return False
    def __bool__(self): return False
    def __int__(self): return 0
    def __float__(self): return 0.0
EMPTY = _EmptyT()

def vb_isempty(x): return x is EMPTY

def vb_num(x):
    if x is EMPTY or x is None or x == "": return 0
    if x is True: return -1
    if x is False: return 0
    if isinstance(x, (int, long, float)): return x
    s = str(x).strip()
    try:
        if s.lower().startswith("&h"): return int(s[2:], 16)
        if "." in s: return float(s)
        return int(s)
    except Exception:
        return x

def _isnum(x):
    if isinstance(x, bool): return True
    if isinstance(x, (int, long, float)): return True
    return False

def _cmpv(a, b):
    if a is EMPTY: a = 0 if _isnum(b) else ""
    if b is EMPTY: b = 0 if _isnum(a) else ""
    if _isnum(a) and not _isnum(b):
        try: b = float(str(b))
        except Exception: a = str(a)
    elif _isnum(b) and not _isnum(a):
        try: a = float(str(a))
        except Exception: b = str(b)
    if a is True: a = -1
    if b is True: b = -1
    if a is False: a = 0
    if b is False: b = 0
    return a, b

def vb_eq(a, b): a, b = _cmpv(a, b); return a == b
def vb_ne(a, b): a, b = _cmpv(a, b); return a != b
def vb_lt(a, b): a, b = _cmpv(a, b); return a < b
def vb_gt(a, b): a, b = _cmpv(a, b); return a > b
def vb_le(a, b): a, b = _cmpv(a, b); return a <= b
def vb_ge(a, b): a, b = _cmpv(a, b); return a >= b

def truthy(x):
    if x is EMPTY or x is None: return False
    if isinstance(x, basestring):
        n = vb_num(x)
        if isinstance(n, basestring): return len(n) > 0
        return n != 0
    return bool(x)

def vb_and(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) and truthy(b)
    try: return int(vb_num(a)) & int(vb_num(b))
    except Exception: return truthy(a) and truthy(b)

def vb_or(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is EMPTY or b is EMPTY: return truthy(a) or truthy(b)
    try: return int(vb_num(a)) | int(vb_num(b))
    except Exception: return truthy(a) or truthy(b)

def vb_add(a, b):
    if isinstance(a, basestring) and isinstance(b, basestring): return a + b
    return vb_num(a) + vb_num(b)

def vb_sub(a, b): return vb_num(a) - vb_num(b)

def vb_str(x):
    if x is True: return "True"
    if x is False: return "False"
    if isinstance(x, float) and x == int(x): return str(int(x))
    return str(x)

def cat(*a): return "".join(vb_str(x) for x in a)
def vb_int(x): return int(vb_num(x))
def vb_fix(x): return int(vb_num(x))
def vb_float(x): return float(vb_num(x))
def vb_asc(x): return ord(str(x)[0])
def vb_len(x): return len(vb_str(x))
def vb_left(s, n): return vb_str(s)[:int(vb_num(n))]
def vb_right(s, n):
    n = int(vb_num(n)); s = vb_str(s)
    return s[-n:] if n > 0 else ""
def vb_mid(s, st, n=None):
    s = vb_str(s); st = int(vb_num(st)) - 1
    return s[st:] if n is None else s[st:st + int(vb_num(n))]
def vb_hex(x): return "%X" % int(vb_num(x))
def vb_trim(x): return vb_str(x).strip()
def vb_ltrim(x): return vb_str(x).lstrip()
def vb_rtrim(x): return vb_str(x).rstrip()
def vb_ucase(x): return vb_str(x).upper()
def vb_lcase(x): return vb_str(x).lower()
def vb_instr(a, b, c=None):
    if c is None: return vb_str(a).find(vb_str(b)) + 1
    return vb_str(b).find(vb_str(c), int(vb_num(a)) - 1) + 1
def vb_replace(s, a, b): return vb_str(s).replace(vb_str(a), vb_str(b))
def vb_split(s, d=" "): return vb_str(s).split(vb_str(d))
def vb_join(a, d=" "): return vb_str(d).join(vb_str(x) for x in a)
def vb_isnumeric(x): return not isinstance(vb_num(x), basestring)
def vb_rnd(*a):
    import random
    return random.random()
def vb_noop(*a): return None
def vb_timer():
    t = time.localtime()
    return t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec + (time.time() % 1)
def vb_array(*a): return list(a)
def vb_ubound(a): return len(a) - 1
def vb_lbound(a): return 0
def vb_space(n): return " " * int(vb_num(n))
def vb_now(): return time.strftime("%Y/%m/%d %H:%M:%S")
def vb_sqr(x): return vb_num(x) ** 0.5
def vb_strreverse(x): return vb_str(x)[::-1]
def vb_dim(*n):
    if not n: return []
    if len(n) == 1: return [EMPTY] * (int(vb_num(n[0])) + 1)
    return [vb_dim(*n[1:]) for i in range(int(vb_num(n[0])) + 1)]
def vb_quit(*a): raise SystemExit()
def vb_unsupported(txt):
    warn("Docklight statement not converted: " + txt)
    return 0

# ---------------- log / dialogs ----------------
def log(*a):
    txt = "".join(vb_str(x) for x in a)
    for ln in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if ln.strip():
            DL.SetWindowText("Black", ln)

def fail(msg):
    DL.fails = DL.fails + 1
    DL.SetWindowText("Red", "***** FAIL ***** " + vb_str(msg))

def warn(msg):
    DL.warnings = DL.warnings + 1
    DL.SetWindowText("Orange", "Warning: " + vb_str(msg))

def pause(ms=0):
    time.sleep(vb_num(ms) / 1000.0)

def msgbox(text, flags=0, title=""):
    flags = int(vb_num(flags)) & 7
    text = vb_str(text)
    r = DL.ShowMessageBox(vb_str(title), text, 0)
    ok = (r == 1)
    if flags == 0: return 1
    if flags == 1: return 1 if ok else 2
    if flags in (3, 4): return 6 if ok else 7
    if flags == 5: return 4 if ok else 2
    return 1 if ok else 2

def inputbox(prompt, title="", default=""):
    try:
        import clr
        clr.AddReference("Microsoft.VisualBasic")
        from Microsoft.VisualBasic import Interaction
        return Interaction.InputBox(vb_str(prompt), vb_str(title), vb_str(default), -1, -1)
    except Exception as e:
        warn("InputBox not available (" + str(e) + "), default value used: " + vb_str(default))
        return default

def StepPrompt(txt):
    log(txt)
    msgbox(txt, 0, "Test Step")

def MyDebug(txt):
    log(txt, " = ", result)

def ReverseResult(x):
    global result
    if vb_eq(x, 1): result = 0
    elif vb_eq(x, 0): result = 1

_step = [0]
def PrintMyResult(x):
    _step[0] = _step[0] + 1
    if (not truthy(x)) or vb_ne(errCnt, 0):
        fail("Result = FAILED (check point %d)" % _step[0])
    else:
        log("Result = PASSED (check point %d)" % _step[0])

def summary():
    if (0 < (DL.fails + DL.warnings)):
        DL.setText("RED", "[Test Result] - Fail\r\n Warning:" + str(DL.warnings) + "\r\n Fail:" + str(DL.fails))
    else:
        DL.setText("GREEN", "[Test Result] - PASS\r\n Warning:0\r\n Fail:0")

# ---------------- Docklight send / receive emulation ----------------
_last = {"tid": None, "name": "", "rsp": [], "tx": [], "rxname": "", "rx": [], "ms": None}

try:
    import clr
    from System.Diagnostics import Stopwatch as _SW
    _sw = _SW.StartNew()
    def _now_ms(): return _sw.Elapsed.TotalMilliseconds
except Exception:
    def _now_ms(): return time.time() * 1000.0

def _norm(name):
    return " ".join(vb_str(name).split()).lower()

def _find_seq(name):
    name = vb_str(name)
    if name in SEQ: return name
    n = _norm(name)
    for k in SEQ:
        if _norm(k) == n: return k
    return None

def _find_rx(name):
    name = vb_str(name)
    if name in RX: return name
    n = _norm(name)
    for k in RX:
        if _norm(k) == n: return k
    return None

def _param_bytes(param, fmt):
    fmt = vb_str(fmt).upper() if fmt is not None else "A"
    p = vb_str(param)
    if fmt == "D":
        return ["%02X" % (int(x) & 0xFF) for x in p.split()]
    if fmt == "H":
        return [x.upper().zfill(2) for x in p.split()]
    return ["%02X" % ord(c) for c in p]

def _resp_list():
    out = []
    for i in range(10):
        try:
            r = DL.Get_RXResponse(i)
        except Exception:
            break
        if r is None or vb_str(r).strip() == "":
            break
        out.append(" ".join(vb_str(r).upper().split()))
    return out

def _bytes(r):
    h = "".join(vb_str(r).split())
    return [h[i:i + 2] for i in range(0, len(h), 2)]

def _match(resp, pat):
    import re
    rx = ""
    for tk in pat.split():
        if tk == "??": rx += "[0-9A-F]{2} ?"
        elif tk == "**": rx += "(?:[0-9A-F]{2} ?)?"
        else: rx += re.escape(tk) + " ?"
    return re.search(rx, resp + " ") is not None

def send(name, param=None, fmt=None, tmo=None):
    """DL.SendSequence replacement: runs the TID of the .txt file"""
    key = None
    if (name is None or vb_str(name).strip() == "") and param is not None:
        key = "RAW " + " ".join(vb_str(param).upper().split())
        if key not in SEQ: key = None
    else:
        key = _find_seq(name)
    if key is None:
        warn("Send sequence not found: [" + vb_str(name) + "]")
        _last.update(tid=None, name=vb_str(name), rsp=[])
        return False
    tid, tmpl, frame = SEQ[key]
    body = tmpl
    if "??" in tmpl and key[:4] != "RAW ":
        pb = _param_bytes(param, fmt) if param is not None else []
        out = []
        for b in tmpl.split():
            if b == "??":
                out.append(pb.pop(0) if pb else "00")
            else:
                out.append(b)
        body = " ".join(out)
    hdr = "56 69 56 4F 74 65 63 68 32 00".split()
    bb = body.split()
    ln = len(bb) - 2
    _last["tx"] = hdr + bb[:2] + ["%02X" % (ln >> 8), "%02X" % (ln & 0xFF)] + bb[2:] + ["00", "00"]
    _last["txname"] = key
    if "DL_OnSend" in globals():
        try: DL_OnSend()
        except Exception as e: warn("DL_OnSend: " + str(e))
    t0 = _now_ms()
    if body != tmpl:
        # parameterised command (?? filled at run time): raw IDG send, 1 response
        io_tmo = max(int(vb_num(tmo)), MIN_TIMEOUT) if tmo is not None else 5000
        ok = DL.SendIOCommand("IDG", body, io_tmo, 1)
        ok = len(_resp_list()) > 0   # SendIOCommand does not return True even when the reply came
    else:
        # timeout comes from the TIMEOUT: line of the TID in the .txt
        ok = DL.SendCommand(tid)
    ms = _now_ms() - t0
    rsp = _resp_list()
    if not ok:
        # no response: do not use the reply of the previous command (still in the RX slots)
        DL.SetWindowText("Orange", "[" + key + "] no response")
        rsp = []
    _last.update(tid=tid, name=key, rsp=rsp, ok=ok, ms=ms)
    if "DL_OnReceive" in globals():
        for r in rsp:
            nm = ""
            for k in RX_ORDER:
                if _match(r, RX[k]):
                    nm = k
                    break
            if nm:
                _last["rxname"] = nm
                _last["rx"] = _bytes(r)
                try: DL_OnReceive()
                except Exception as e: warn("DL_OnReceive: " + str(e))
    return ok

def wait(name, count=1, tmo=None):
    """DL.WaitForSequence replacement: checks the responses of the last sent TID"""
    key = _find_rx(name)
    if key is None:
        warn("Receive sequence not found: [" + vb_str(name) + "]")
        return 0
    pat = RX[key]
    if _last["tid"] is None:
        DL.SetWindowText("Orange", "No command sent before waiting for [" + key + "]")
        return 0
    rsp = _last["rsp"]
    hit = [i for i, r in enumerate(rsp) if _match(r, pat)]
    idx = hit[0] if hit else 0
    ok = DL.Check_RXResponse(idx, pat, False)
    if ok and len(hit) >= int(vb_num(count)):
        # response time is NOT enforced (only the data is checked)
        DL.SetWindowText("Green", "[" + key + "] received")
        return 1
    DL.SetWindowText("Orange", "[" + key + "] not received")
    return 0

def reset(*a):
    return None

def rx_peek(pos, fmt=None):
    b = _last.get("rx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0

def rx_name(): return _last.get("rxname", "")
def rx_data(fmt=None): return " ".join(_last.get("rx", []))
def tx_peek(pos, fmt=None):
    b = _last.get("tx", [])
    pos = int(vb_num(pos))
    if 1 <= pos <= len(b): return int(b[pos - 1], 16)
    return 0
def tx_name(): return _last.get("txname", "")
def tx_data(fmt=None): return " ".join(_last.get("tx", []))
def rx_count(*a): return len(_last.get("rsp", []))

def ask_reader_type():
    if DL.ShowMessageBox("", "Is this NEO2 platform or later (NEO2/ NEO3/ NEO4)?", 0) == 1:
        return "NEO2"
    if DL.ShowMessageBox("", "Is this GR reader?\r\nYes = GR, No = NEO1", 0) == 1:
        return "GR"
    return "NEO1"

# =====================================================================
#  Converted from GRDP002.pts
# =====================================================================
result = 1
errCnt = 0
Prompting = ["OFF", "ON"]
authn = 1
authnMsg = ""
ProjectName = "GRDP002"
errorCounter = EMPTY
notify = EMPTY

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GRDP002")
try:
    notify = msgbox("Must load F/W via J-Link before running this case. Click OK to start test.", 0)
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)", tmo=300)
    pause(1000)
    result = wait("Tag 9A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9A: PASS"))
    result = wait("Tag 9F21 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F21 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F21: PASS"))
    result = wait("Tag 9F15 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("Tag 9F16 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F16 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F16: PASS"))
    result = wait("Tag 9F1C resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1C: PASS"))
    result = wait("Tag 9F40 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("Tag 9F4E resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F4E: PASS"))
    result = wait("Tag 9F7C resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7C: PASS"))
    result = wait("Tag 9F53 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("Tag DF65 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF65 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF65: PASS"))
    result = wait("Tag DF66 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF66 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF66: PASS"))
    result = wait("Tag DF68 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF68 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF68: PASS"))
    result = wait("Tag DF6A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF6A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF6A: PASS"))
    result = wait("Tag DF75 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF75 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF75: PASS"))
    result = wait("Tag DF7C resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF7C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF7C: PASS"))
    result = wait("Tag DF7D resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF7D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF7D: PASS"))
    result = wait("Tag DF7F resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF7F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF7F: PASS"))
    result = wait("Tag FFF2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF2: PASS"))
    result = wait("Tag FFF3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF3: PASS"))
    result = wait("Tag FFF7 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF7 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF7: PASS"))
    result = wait("Tag FFF8 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF8 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF8: PASS"))
    result = wait("Tag FFF9 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF9 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF9: PASS"))
    result = wait("Tag FFFA resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFA is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFA: PASS"))
    result = wait("Tag FFFB resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFB is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFB: PASS"))
    result = wait("Tag DF891B resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF891B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF891B: PASS"))
    result = wait("Tag FFEE20 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFEE20 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFEE20: PASS"))
    result = wait("Tag 9C resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 5F2A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 5F36 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9F02 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("Tag 9F03 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F1A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F1B resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("Tag 9F33 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F66 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("Tag DF64 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF64 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF64: PASS"))
    result = wait("Tag FFF0 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF0 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF0: PASS"))
    result = wait("Tag FFF1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF4: PASS"))
    result = wait("Tag FFF5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFD resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag FFFF resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    result = wait("Tag DFED3F resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED3F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED3F: PASS"))
    result = wait("Tag DFED49 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED49 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED49: PASS"))
    result = wait("Tag FFEE1D resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFEE1D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFEE1D: PASS"))
    result = wait("Tag DFEF4B resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4B: PASS"))
    result = wait("Tag DFEE3A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE3A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE3A: PASS"))
    result = wait("Tag DFEF6E resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF6E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF6E: PASS"))
    result = wait("Tag DFEF6F resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF6F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF6F: PASS"))
    result = wait("Tag DFEF72 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF72 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF72: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 0")
    send("Get all Groups (03-06) Group0", tmo=300)
    pause(1000)
    result = wait("Tag 5F2A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 5F36 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9C resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 9F02 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("Tag 9F03 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F1A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F1B resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("Tag 9F33 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F66 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("Tag DF64 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF64 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF64: PASS"))
    result = wait("Tag DFEF4B resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4B: PASS"))
    result = wait("Tag DFEE3A resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE3A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE3A: PASS"))
    result = wait("Tag DFEF6E resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF6E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF6E: PASS"))
    result = wait("Tag DFEF6F resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF6F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF6F: PASS"))
    result = wait("Tag DFED3F resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED3F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED3F: PASS"))
    result = wait("Tag DFED49 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED49 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED49: PASS"))
    result = wait("Tag DFEF72 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF72 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF72: PASS"))
    result = wait("Tag FFF0 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF0 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF0: PASS"))
    result = wait("Tag FFF1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF4: PASS"))
    result = wait("Tag FFF5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFD resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag FFFF resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    result = wait("Tag FFEE1D resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFEE1D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFEE1D : PASS"))
    result = wait("Tag FFEE20 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFEE20 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFEE20 : PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 1")
    send("Get all Groups (03-06) Group1", tmo=300)
    pause(1000)
    result = wait("Tag 5F2A Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 5F36 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9A Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9A in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9A: PASS"))
    result = wait("Tag 9C Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 9F03 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F15 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("Tag 9F1A Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F1C Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1C in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1C: PASS"))
    result = wait("Tag 9F21 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F21 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F21: PASS"))
    result = wait("Tag 9F33 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F39 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F39 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F39: PASS"))
    result = wait("Tag 9F40 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("Tag 9F53 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("Tag 9F6D Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6D in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6D: PASS"))
    result = wait("Tag 9F7C Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7C in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7C: PASS"))
    result = wait("Tag 9F7E Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7E in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7E: PASS"))
    result = wait("Tag DF8119 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8119 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8119: PASS"))
    result = wait("Tag DF8118 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8118 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8118: PASS"))
    result = wait("Tag DF811A Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811A in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811A: PASS"))
    result = wait("Tag DF811E Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811E in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811E: PASS"))
    result = wait("Tag DF8123 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8123 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8123: PASS"))
    result = wait("Tag DF8124 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8124 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8124: PASS"))
    result = wait("Tag DF8125 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8125 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8125: PASS"))
    result = wait("Tag DF812C Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF812C in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF812C: PASS"))
    result = wait("Tag FFF1 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF2 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF2 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF2: PASS"))
    result = wait("Tag FFF5 Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFC Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFC in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFC: PASS"))
    result = wait("Tag FFFD Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag FFFF Grp1 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF in group 1 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 2")
    send("Get all Groups (03-06) Group2", tmo=300)
    pause(1000)
    result = wait("Tag 5F2A Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 9A Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9A in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9A: PASS"))
    result = wait("Tag 9C Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 9F03 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F1A Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F1B Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("Tag 9F21 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F21 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F21: PASS"))
    result = wait("Tag 9F33 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F6E Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6E in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6E: PASS"))
    result = wait("Tag 9F6D Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6D in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6D: PASS"))
    result = wait("Tag FFF1 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF5 Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFD Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag FFFF Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    result = wait("Tag DFEE5C Grp2 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE5C in group 2 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE5C: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 3")
    send("Get all Groups (03-06) Group3", tmo=300)
    pause(1000)
    result = wait("Tag 9F15 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("Tag 9F16 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F16 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F16: PASS"))
    result = wait("Tag 9F1C Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1C in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1C: PASS"))
    result = wait("Tag 9F40 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("Tag 9F4E Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F4E in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F4E: PASS"))
    result = wait("Tag 9F53 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("Tag 9C Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 5F2A Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 5F36 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9F02 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("Tag 9F03 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F1A Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F33 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F66 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("Tag FFF1 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF5 Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFD Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag FFFF Grp3 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF in group 3 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 4")
    send("Get all Groups (03-06) Group4", tmo=300)
    pause(1000)
    result = wait("Tag 5F2A Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 9F09 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F1A Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F35 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F58 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F58 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F58: PASS"))
    result = wait("Tag 9F59 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F59 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F59: PASS"))
    result = wait("Tag 9F5A Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5A in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5A: PASS"))
    result = wait("Tag 9F5D Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5D in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5D: PASS"))
    result = wait("Tag 9F5E Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5E in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5E: PASS"))
    result = wait("Tag 9F5F Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5F in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5F: PASS"))
    result = wait("Tag FFFD Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag DF891C Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF891C in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF891C: PASS"))
    result = wait("Tag 9F1B Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("Tag DF2B Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF2B in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF2B: PASS"))
    result = wait("Tag DF2C Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF2C in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF2C: PASS"))
    result = wait("Tag DF2A Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF2A in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF2A: PASS"))
    result = wait("Tag 9F02 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02 : PASS"))
    result = wait("Tag 9F03 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 5F36 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9C Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag FFF5 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFF Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    result = wait("Tag 9F33 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F40 Grp4 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 in group 4 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 5")
    send("Get all Groups (03-06) Group5", tmo=300)
    pause(1000)
    result = wait("Tag 5F2A Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 5F36 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9A Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9A in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9A: PASS"))
    result = wait("Tag 9C Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 9F03 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F15 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("Tag 9F1A Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F1B Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("Tag 9F1C Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1C in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1C: PASS"))
    result = wait("Tag 9F21 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F21 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F21: PASS"))
    result = wait("Tag 9F33 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F39 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F39 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F39: PASS"))
    result = wait("Tag 9F40 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("Tag 9F53 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("Tag 9F6D Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6D in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6D: PASS"))
    result = wait("Tag 9F7C Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7C in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7C: PASS"))
    result = wait("Tag 9F7E Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7E in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7E: PASS"))
    result = wait("Tag DF28 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF28 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF28: PASS"))
    result = wait("Tag DF29 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF29 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF29: PASS"))
    result = wait("Tag DF811A Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811A in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811A: PASS"))
    result = wait("Tag DF811E Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811E in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811E: PASS"))
    result = wait("Tag DF8124 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8124 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8124: PASS"))
    result = wait("Tag DF8125 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8125 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8125: PASS"))
    result = wait("Tag DF812C Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF812C in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF812C: PASS"))
    result = wait("Tag FFF1 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF2 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF2 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF2: PASS"))
    result = wait("Tag FFF5 Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    result = wait("Tag FFFC Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFC in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFC: PASS"))
    result = wait("Tag FFFD Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFD in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFD: PASS"))
    result = wait("Tag FFFE Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFE in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFE: PASS"))
    result = wait("Tag FFFF Grp5 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFFF in group 5 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFFF: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 6")
    send("Get all Groups (03-06) Group6", tmo=300)
    pause(1000)
    result = wait("Tag 9F15 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("Tag 9F16 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F16 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F16: PASS"))
    result = wait("Tag 9F1C Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1C in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1C: PASS"))
    result = wait("Tag 9F40 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("Tag 9F4E Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F4E in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F4E: PASS"))
    result = wait("Tag FFF2 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF2 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF2: PASS"))
    result = wait("Tag 9F53 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("Tag 9C Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("Tag 5F2A Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("Tag 5F36 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("Tag 9F02 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("Tag 9F03 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("Tag 9F09 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("Tag 9F1A Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("Tag 9F1B Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("Tag 9F33 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("Tag 9F35 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("Tag 9F66 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("Tag DF64 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF64 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF64: PASS"))
    result = wait("Tag FFF0 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF0 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF0: PASS"))
    result = wait("Tag FFF1 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF1 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF1: PASS"))
    result = wait("Tag FFF4 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF4 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF4: PASS"))
    result = wait("Tag FFF5 Grp6 resp", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFF5 in group 6 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFF5: PASS"))
    reset()
    log("\r\n")
    log("--- Get all AIDs (03-05)")
    send("Get all AIDs (03-05)", tmo=500)
    pause(1000)
    result = wait("Amex AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Amex AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Amex AID: PASS"))
    result = wait("Mc AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Mc AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Mc AID: PASS"))
    result = wait("QuicPay (JCB App) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***QuicPay (JCB App) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "QuicPay AID: PASS"))
    result = wait("Maestro AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Maestro AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Maestro AID: PASS"))
    result = wait("Visa AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Visa AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Visa AID: PASS"))
    result = wait("Electron AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Electron AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Electron AID: PASS"))
    result = wait("Vintr AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Vintr AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Vintr AID: PASS"))
    result = wait("Vplus AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Vplus AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Vplus AID: PASS"))
    result = wait("Speed AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Speed AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Speed AID: PASS"))
    result = wait("MIX App AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***MIX App AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "MIX AID: PASS"))
    result = wait("Disc AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Disc AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Disc AID: PASS"))
    result = wait("Discover AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Discover AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Discover AID: PASS"))
    result = wait("Star AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Star AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Star AID: PASS"))
    result = wait("Interac AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Interac AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Interac AID: PASS"))
    result = wait("SmartTap AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***SmartTap AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "SmartTap AID: PASS"))
    result = wait("MasterCard US Maestro", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***MasterCard US Maestro is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "MasterCard US AID: PASS"))
    if vb_ne(errorCounter, 0):
        log(cat("\r\n", "\r\n", "Found ", errorCounter, " errors in testing. Please check the log file for details."))
        result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
