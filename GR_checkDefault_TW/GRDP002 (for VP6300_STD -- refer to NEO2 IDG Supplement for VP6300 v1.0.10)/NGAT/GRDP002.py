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
    "Get all Groups (03-06) Group 0": ("Get all Groups (03-06) Group 0", "03 06 DF EE 2D 01 00", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 00 00 00"),
    "Get all Groups (03-06) Group 80": ("Get all Groups (03-06) Group 80", "03 06 DF EE 2D 01 80", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 80 00 00"),
    "Get all Groups (03-06) Group 90": ("Get all Groups (03-06) Group 90", "03 06 DF EE 2D 01 90", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 90 00 00"),
    "Get all Groups (03-06) Group A0": ("Get all Groups (03-06) Group A0", "03 06 DF EE 2D 01 A0", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 A0 00 00"),
    "Get all Groups (03-06) Group B0": ("Get all Groups (03-06) Group B0", "03 06 DF EE 2D 01 B0", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 B0 00 00"),
    "Get all Groups (03-06) Group C0": ("Get all Groups (03-06) Group C0", "03 06 DF EE 2D 01 C0", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 C0 00 00"),
    "Get all Groups (03-06) Group D0": ("Get all Groups (03-06) Group D0", "03 06 DF EE 2D 01 D0", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 D0 00 00"),
    "Get all Groups (03-06) Group 8E": ("Get all Groups (03-06) Group 8E", "03 06 DF EE 2D 01 8E", "56 69 56 4F 74 65 63 68 32 00 03 06 00 05 DF EE 2D 01 8E 00 00"),
    "Get all AIDs (03-05)": ("Get all AIDs (03-05)", "03 05", "56 69 56 4F 74 65 63 68 32 00 03 05 00 00 CB 14"),
}
# Docklight receive sequences: name -> expected response ("??" = any byte, "**" = optional byte)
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
RX_ORDER = ["5F2A resp g0", "5F36 resp g0", "9C resp g0", "9F02 resp g0", "9F03 resp g0", "9F09 resp g0", "9F15 resp g0", "9F1A resp g0", "9F40 resp g0", "9F4E resp g0", "9F53 resp g0", "9F66 resp g0", "9F6D resp g0", "9F7C resp g0", "DF8120 resp g0", "DF8121 resp g0", "DF8122 resp g0", "DFED18 resp g0", "DFEE1C resp g0", "DFEE28 resp g0", "DFEE29 resp g0", "DFEE34 resp g0", "DFEE35 resp g0", "DFEE36 resp g0", "DFEE37 resp g0", "DFEE38 resp g0", "DFEE44 resp g0", "DFEE5C resp g0", "DFEE6B resp g0", "DFEE70 resp g0", "DFEE71 resp g0", "DFEE72 resp g0", "DFEE73 resp g0", "DFEE74 resp g0", "DFEE7E resp g0", "DFEF29 resp g0", "DFEF72 resp g0", "5F57 resp g80", "9F01 resp g80", "9F09 resp g80", "9F15 resp g80", "9F16 resp g80", "9F1A resp g80", "9F1C resp g80", "9F1D resp g80", "9F1E resp g80", "9F33 resp g80", "9F35 resp g80", "9F40 resp g80", "9F4E resp g80", "9F53 resp g80", "9F6D resp g80", "9F7E resp g80", "DF60 resp g80", "DF62 resp g80", "DF63 resp g80", "DF8108 resp g80", "DF8109 resp g80", "DF810A resp g80", "DF810D resp g80", "DF8117 resp g80", "DF8118 resp g80", "DF8119 resp g80", "DF811A resp g80", "DF811B resp g80", "DF811C resp g80", "DF811D resp g80", "DF811E resp g80", "DF811F resp g80", "DF8120 resp g80", "DF8121 resp g80", "DF8122 resp g80", "DF8123 resp g80", "DF8124 resp g80", "DF8125 resp g80", "DF8126 resp g80", "DF812C resp g80", "DFEE0F resp g80", "DFEE37 resp g80", "DFEE38 resp g80", "DFEF46 resp g80", "DFEF4E resp g80", "DFEF4F resp g80", "5F2A resp g90", "5F36 resp g90", "9C resp g90", "9F02 resp g90", "9F03 resp g90", "9F1A resp g90", "9F1B resp g90", "9F1E resp g90", "9F33 resp g90", "9F35 resp g90", "9F41 resp g90", "9F66 resp g90", "DF8120 resp g90", "DF8121 resp g90", "DF8122 resp g90", "DF8126 resp g90", "DFEE34 resp g90", "DFEE35 resp g90", "DFEE67 resp g90", "DFEF46 resp g90", "DFEF4E resp g90", "DFEF4F resp g90", "FFEE13 resp g90", "5F2A resp gA0", "5F36 resp gA0", "9C resp gA0", "9F02 resp gA0", "9F03 resp gA0", "9F09 resp gA0", "9F15 resp gA0", "9F1A resp gA0", "9F1E resp gA0", "9F33 resp gA0", "9F35 resp gA0", "9F40 resp gA0", "9F41 resp gA0", "9F6D resp gA0", "9F6E resp gA0", "DF8120 resp gA0", "DF8121 resp gA0", "DF8122 resp gA0", "DF8123 resp gA0", "DF8126 resp gA0", "DFEE34 resp gA0", "DFEE5C resp gA0", "DFEF46 resp gA0", "DFEF4E resp gA0", "DFEF4F resp gA0", "5F2A resp gB0", "5F36 resp gB0", "9C resp gB0", "9F02 resp gB0", "9F03 resp gB0", "9F09 resp gB0", "9F1A resp gB0", "9F1B resp gB0", "9F1E resp gB0", "9F33 resp gB0", "9F35 resp gB0", "9F41 resp gB0", "9F66 resp gB0", "DF8120 resp gB0", "DF8121 resp gB0", "DF8122 resp gB0", "DF8123 resp gB0", "DF8124 resp gB0", "DF8126 resp gB0", "DFEE35 resp gB0", "DFEF46 resp gB0", "DFEF4E resp gB0", "DFEF4F resp gB0", "5F2A resp gC0", "5F36 resp gC0", "9C resp gC0", "9F02 resp gC0", "9F03 resp gC0", "9F09 resp gC0", "9F1A resp gC0", "9F1B resp gC0", "9F33 resp gC0", "9F35 resp gC0", "9F58 resp gC0", "9F59 resp gC0", "9F5A resp gC0", "9F5D resp gC0", "9F5E resp gC0", "9F5F resp gC0", "DF8120 resp gC0", "DF8121 resp gC0", "DF8122 resp gC0", "DF8124 resp gC0", "DF8126 resp gC0", "DFEE2A resp gC0", "DFEE2B resp gC0", "DFEE2C resp gC0", "DFEE37 resp gC0", "DFEF56 resp gC0", "DFED01 resp g8E", "DFED02 resp g8E", "DFED03 resp g8E", "DFED04 resp g8E", "DFED05 resp g8E", "DFED06 resp g8E", "DFED07 resp g8E", "DFED27 resp g8E", "DFED3F resp g8E", "DFEE3B resp g8E", "DFEE3C resp g8E", "DFEE3D resp g8E", "DFEF25 resp g8E", "DFEF77 resp g8E", "Amex AID (CL) resp", "Mc AID (CL) resp", "Maestro AID (CL) resp", "Visa AID (CL) resp", "Electron AID (CL) resp", "Vintr AID (CL) resp", "Speed AID (CL) resp", "Disc AID (CL) resp", "Interac resp", "Discover AID (CL) resp", "Vplus AID (CL) resp", "CUP AID (CL) resp", "CUP2 AID (CL) resp", "CUP3 AID (CL) resp", "AppleVas AID (CL) resp", "SmartTap AID (CL) resp"]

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

def group0():
    global errorCounter, result
    result = wait("5F2A resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("5F36 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("9C resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("9F02 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("9F03 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("9F09 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("9F15 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("9F1A resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("9F40 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("9F4E resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F4E: PASS"))
    result = wait("9F53 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("9F66 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("9F6D resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6D: PASS"))
    result = wait("9F7C resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7C: PASS"))
    result = wait("DF8120 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8120 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8120: PASS"))
    result = wait("DF8121 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8121 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8121: PASS"))
    result = wait("DF8122 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8122 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8122: PASS"))
    result = wait("DFED18 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED18 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED18: PASS"))
    result = wait("DFEE1C resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE1C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE1C: PASS"))
    result = wait("DFEE28 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE28 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE28: PASS"))
    result = wait("DFEE29 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE29 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE29: PASS"))
    result = wait("DFEE34 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE34 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE34: PASS"))
    result = wait("DFEE35 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE35: PASS"))
    result = wait("DFEE36 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE36: PASS"))
    result = wait("DFEE37 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE37 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE37: PASS"))
    result = wait("DFEE38 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE38 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE38: PASS"))
    result = wait("DFEE44 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE44 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE44: PASS"))
    result = wait("DFEE5C resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE5C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE5C: PASS"))
    result = wait("DFEE6B resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE6B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE6B: PASS"))
    result = wait("DFEE70 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE70 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE70: PASS"))
    result = wait("DFEE71 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE71 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE71: PASS"))
    result = wait("DFEE72 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE72 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE72: PASS"))
    result = wait("DFEE73 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE73 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE73: PASS"))
    result = wait("DFEE74 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE74 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE74: PASS"))
    result = wait("DFEE7E resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE7E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE7E: PASS"))
    result = wait("DFEF29 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF29 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF29: PASS"))
    result = wait("DFEF72 resp g0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF72 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF72: PASS"))

# ---------------- TEST BEGINS ----------------
DL.SetWindowText("Blue", "TEST CASE: GRDP002")
try:
    notify = msgbox("Must load F/W via J-Link before running this case. Click OK to start test.", 0)
    reset()
    log("\r\n")
    log("--- Get Params (03-02)")
    send("Get Params (03-02)")
    pause(1000)
    group0()
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 0")
    send("Get all Groups (03-06) Group 0")
    pause(1000)
    group0()
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 80")
    send("Get all Groups (03-06) Group 80", tmo=300)
    pause(1000)
    result = wait("5F57 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F57 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F57: PASS"))
    result = wait("9F01 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F01 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F01: PASS"))
    result = wait("9F09 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("9F15 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("9F16 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F16 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F16: PASS"))
    result = wait("9F1A resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("9F1C resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1C: PASS"))
    result = wait("9F1D resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1D: PASS"))
    result = wait("9F1E resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1E: PASS"))
    result = wait("9F33 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("9F35 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("9F40 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("9F4E resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F4E: PASS"))
    result = wait("9F53 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F53 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F53: PASS"))
    result = wait("9F6D resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6D: PASS"))
    result = wait("9F7E resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F7E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F7E: PASS"))
    result = wait("DF60 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF60 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF60: PASS"))
    result = wait("DF62 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF62 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF62: PASS"))
    result = wait("DF63 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF63 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF63: PASS"))
    result = wait("DF8108 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8108 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8108: PASS"))
    result = wait("DF8109 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8109 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8109: PASS"))
    result = wait("DF810A resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF810A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF810A: PASS"))
    result = wait("DF810D resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF810D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF810D: PASS"))
    result = wait("DF8117 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8117 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8117: PASS"))
    result = wait("DF8118 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8118 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8118: PASS"))
    result = wait("DF8119 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8119 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8119: PASS"))
    result = wait("DF811A resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811A: PASS"))
    result = wait("DF811B resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811B: PASS"))
    result = wait("DF811C resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811C: PASS"))
    result = wait("DF811D resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811D: PASS"))
    result = wait("DF811E resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811E: PASS"))
    result = wait("DF811F resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF811F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF811F: PASS"))
    result = wait("DF8120 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8120 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8120: PASS"))
    result = wait("DF8121 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8121 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8121: PASS"))
    result = wait("DF8122 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8122 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8122: PASS"))
    result = wait("DF8123 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8123 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8123: PASS"))
    result = wait("DF8124 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8124 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8124: PASS"))
    result = wait("DF8125 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8125 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8125: PASS"))
    result = wait("DF8126 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8126 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8126: PASS"))
    result = wait("DF812C resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF812C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF812C: PASS"))
    result = wait("DFEE0F resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE0F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE0F: PASS"))
    result = wait("DFEE37 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE37 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE37: PASS"))
    result = wait("DFEE38 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE38 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE38: PASS"))
    result = wait("DFEF46 resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF46 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF46: PASS"))
    result = wait("DFEF4E resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4E: PASS"))
    result = wait("DFEF4F resp g80", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4F: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 90")
    send("Get all Groups (03-06) Group 90", tmo=300)
    pause(1000)
    result = wait("5F2A resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("5F36 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("9C resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("9F02 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("9F03 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("9F1A resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("9F1B resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("9F1E resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1E: PASS"))
    result = wait("9F33 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("9F35 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("9F41 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F41 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F41: PASS"))
    result = wait("9F66 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("DF8120 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8120 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8120: PASS"))
    result = wait("DF8121 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8121 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8121: PASS"))
    result = wait("DF8122 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8122 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8122: PASS"))
    result = wait("DF8126 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8126 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8126: PASS"))
    result = wait("DFEE34 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE34 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE34: PASS"))
    result = wait("DFEE35 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE35: PASS"))
    result = wait("DFEE67 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE67 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE67: PASS"))
    result = wait("DFEF46 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF46 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF46: PASS"))
    result = wait("DFEF4E resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4E: PASS"))
    result = wait("DFEF4F resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4F: PASS"))
    result = wait("FFEE13 resp g90", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag FFEE13 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag FFEE13: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group A0")
    send("Get all Groups (03-06) Group A0", tmo=300)
    pause(1000)
    result = wait("5F2A resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("5F36 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("9C resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("9F02 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("9F03 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("9F09 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("9F15 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F15 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F15: PASS"))
    result = wait("9F1A resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("9F1E resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1E: PASS"))
    result = wait("9F33 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("9F35 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("9F40 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F40 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F40: PASS"))
    result = wait("9F41 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F41 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F41: PASS"))
    result = wait("9F6D resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6D: PASS"))
    result = wait("9F6E resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F6E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F6E: PASS"))
    result = wait("DF8120 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8120 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8120: PASS"))
    result = wait("DF8121 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8121 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8121: PASS"))
    result = wait("DF8122 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8122 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8122: PASS"))
    result = wait("DF8123 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8123 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8123: PASS"))
    result = wait("DF8126 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8126 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8126: PASS"))
    result = wait("DFEE34 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE34 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE34: PASS"))
    result = wait("DFEE5C resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE5C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE5C: PASS"))
    result = wait("DFEF46 resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF46 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF46: PASS"))
    result = wait("DFEF4E resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4E: PASS"))
    result = wait("DFEF4F resp gA0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4F : PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group B0")
    send("Get all Groups (03-06) Group B0", tmo=300)
    pause(1000)
    result = wait("5F2A resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("5F36 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("9C resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("9F02 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("9F03 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("9F09 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("9F1A resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("9F1B resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("9F1E resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1E: PASS"))
    result = wait("9F33 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("9F35 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("9F41 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F41 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F41: PASS"))
    result = wait("9F66 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F66 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F66: PASS"))
    result = wait("DF8120 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8120 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8120: PASS"))
    result = wait("DF8121 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8121 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8121: PASS"))
    result = wait("DF8122 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8122 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8122: PASS"))
    result = wait("DF8123 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8123 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8123: PASS"))
    result = wait("DF8124 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8124 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8124: PASS"))
    result = wait("DF8126 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8126 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8126: PASS"))
    result = wait("DFEE35 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE35: PASS"))
    result = wait("DFEF46 resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF46 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF46: PASS"))
    result = wait("DFEF4E resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4E: PASS"))
    result = wait("DFEF4F resp gB0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF4F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF4F: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group C0")
    send("Get all Groups (03-06) Group C0", tmo=300)
    pause(1000)
    result = wait("5F2A resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F2A: PASS"))
    result = wait("5F36 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 5F36 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 5F36: PASS"))
    result = wait("9C resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9C: PASS"))
    result = wait("9F02 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F02: PASS"))
    result = wait("9F03 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F03: PASS"))
    result = wait("9F09 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F09 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F09: PASS"))
    result = wait("9F1A resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1A: PASS"))
    result = wait("9F1B resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F1B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F1B: PASS"))
    result = wait("9F33 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F33 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F33: PASS"))
    result = wait("9F35 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F35 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F35: PASS"))
    result = wait("9F58 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F58 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F58: PASS"))
    result = wait("9F59 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F59 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F59: PASS"))
    result = wait("9F5A resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5A: PASS"))
    result = wait("9F5D resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5D: PASS"))
    result = wait("9F5E resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5E is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5E: PASS"))
    result = wait("9F5F resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag 9F5F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag 9F5F: PASS"))
    result = wait("DF8120 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8120 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8120: PASS"))
    result = wait("DF8121 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8121 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8121: PASS"))
    result = wait("DF8122 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8122 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8122: PASS"))
    result = wait("DF8124 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8124 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8124: PASS"))
    result = wait("DF8126 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DF8126 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DF8126: PASS"))
    result = wait("DFEE2A resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE2A is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE2A: PASS"))
    result = wait("DFEE2B resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE2B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE2B: PASS"))
    result = wait("DFEE2C resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE2C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE2C: PASS"))
    result = wait("DFEE37 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE37 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE37: PASS"))
    result = wait("DFEF56 resp gC0", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF56 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF56: PASS"))
    reset()
    log("\r\n")
    log("--- Get all Groups (03-06) Group 8E")
    send("Get all Groups (03-06) Group 8E", tmo=300)
    pause(1000)
    result = wait("DFED01 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED01 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED01: PASS"))
    result = wait("DFED02 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED02 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED02: PASS"))
    result = wait("DFED03 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED03 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED03: PASS"))
    result = wait("DFED04 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED04 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED04: PASS"))
    result = wait("DFED05 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED05 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED05: PASS"))
    result = wait("DFED06 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED06 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED06: PASS"))
    result = wait("DFED07 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED07 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED07: PASS"))
    result = wait("DFED27 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED27 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED27: PASS"))
    result = wait("DFED3F resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFED3F is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFED3F: PASS"))
    result = wait("DFEE3B resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE3B is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE3B: PASS"))
    result = wait("DFEE3C resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE3C is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE3C: PASS"))
    result = wait("DFEE3D resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEE3D is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEE3D: PASS"))
    result = wait("DFEF25 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF25 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF25: PASS"))
    result = wait("DFEF77 resp g8E", 1, 300)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Parameter Tag DFEF77 is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Tag DFEF77: PASS"))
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
    result = wait("Speed AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Speed AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Speed AID: PASS"))
    result = wait("Disc AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Disc AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Disc AID: PASS"))
    result = wait("Interac resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Interac resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Interac AID: PASS"))
    result = wait("Discover AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Discover AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Discover AID: PASS"))
    result = wait("Vplus AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***Vplus AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "Vplus AID: PASS"))
    result = wait("CUP AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***CUP AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "CUP AID: PASS"))
    result = wait("CUP2 AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***CUP2 AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "CUP2 AID: PASS"))
    result = wait("CUP3 AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***CUP3 AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "CUP3 AID: PASS"))
    result = wait("AppleVas AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***AppleVas AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "AppleVas AID: PASS"))
    result = wait("SmartTap AID (CL) resp", 1, 500)
    if vb_eq(result, 0):
        log(cat("\r\n", "***SmartTap AID (CL) resp is missing match."))
        errorCounter = vb_add(errorCounter, 1)
    else:
        log(cat("\r\n", "SmartTap AID: PASS"))
    if vb_ne(errorCounter, 0):
        log(cat("\r\n", "\r\n", "Found ", errorCounter, " errors in testing. Please check the log file for details."))
        result = 0
except SystemExit:
    pass
if not truthy(result):
    fail("Final result = FAILED")
summary()
