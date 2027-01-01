import json

#This is where the level is stored - I have a very bare bones editorish thing
#Then at the end I have a function to convert the level list into what main.py reads
#I also have a list of "compiled" levels - Not that big rn - In the file helpfully named "compiled"

level = ["""
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
000003
0000006
00000
00000
00000
00000
00000
000002
00000
00000
00000
00000
00000
0000003
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
00000
0000005
00000
00000
00000
0000003
00000
00000
00000
00000
00000
00000
0000010,5
0000005
00000
00000
0000011,4
0000003
00000
00000
00000
00000
00000
00000
00000
1101105
0000003
00000
00000
00000
00000
00000
00000
00000
00000
00000
0000004
00300
00111
01000
00010
11100
00200
0000010,5
0000003
00000
00300
20000
00003
02000
00000
0000011,4
0000005
01111
00000
1110010,5
0000003
00000
00000
20003
00000
00000
20003
0000011,4
0000005
00000
00000
0000010,5
0000003
000005-1
00000
00110
00000
00000
01010
00000
00000
01100
00000
00000
00010
00000
00000
00000
00110
00000
00000
00000
01000
00000
00000
00000
00000
00000
00000
01010
00000
00000
00000
00000
00000
01100
00000
00000
00000
00000
00000
00000
00110
00000
00000
00000
00000
00000
01100
00000
00000
00000
00000
0000011,4
0000010,5
00000
00000
000001-1,6
1010051
0111005
10000
00100
10010
00101
01100
01001
01110
00010
00110
10000
01000
00110
01010
00000
01001
01101
00010
11000
01100
00010
01000
11010
00010
00001
10000
00001
00010
01010
00100
00000
00000
00000
00000
00000
00000
00000
""", "481958_Together.mp3", "#000033", 3, ["#ee00aa", 3], [0, 5], ["#ffffcc", "#ffeecc"]]
#For the editor, level[0] is a place where I can add objects
#When things are longer than 5 lines, these a triggers - 0 is speed, 1 is xRange, 2 is push and 3 is pull
#4 is colour change - transition in ms
#level[1] is the song
#level[2] is the backgorund colour
#level[3] is the speed of the level (Maybe I'll add player speed but if u wanna mess around I aim for 1.5x speed)
#level[4] is the audio visualiser settings (colour, enabled, mode[0=Disabled, 1=Overlay, 2=Underlay, 3=Other thing]
#level[5] is the range for what the level can be (from 0 to 5 by default)
#level[6] is the grid colour


def generateLevel(level):
    main = level[0].split()
    main.reverse()
    output = {
        "len": len(main),
        "song": level[1],
        "bgColour": level[2],
        "speed": level[3],
        "xRange": (level[5][0], level[5][1]),
        "audioVisualiser": {
            "colour": level[4][0],
            "mode": level[4][1]
        },
        "gridColours": level[6],
        "triggers": [],
        "objects": [],
    }
    for y in range(len(main)):
        for x in range(len(main[y])):
            if x >= 5:
                if main[y][x] == "0":
                    output["triggers"].append({"x": -1, "y": y, "type": 0, "touch": False, "typeData": {"speed": float(main[y][6:])}})
                elif main[y][x] == "1":
                    output["triggers"].append({"x": -1, "y": y, "type": 1, "typeData": {"xRange": [int(main[y][6:].split(",")[i]) for i in [0, 1]]}})
                elif main[y][x] == "2":
                    output["triggers"].append({"x": -1, "y": y, "type": 2, "touch": True, "typeData": {}})
                elif main[y][x] == "3":
                    output["triggers"].append({"x": -1, "y": y, "type": 3, "touch": True, "typeData": {}})
                elif main[y][x] == "4": 
                    output["triggers"].append({"x": -1, "y": y, "type": 4, "touch": False, "typeData": {"colour": main[y][6:], "transition": 500}})
                elif main[y][x] == "5":
                    output["triggers"].append({"x": -1, "y": y, "type": 5, "touch": True, "typeData": {"newMode": int(main[y][6:])}})
                else:
                    output["triggers"].append({"x": -1, "y": y, "type": int(main[y][x]), "touch": False, "typeData": {}})
                break
            elif main[y][x] != "0":
                if main[y][x] == "1":
                    output["objects"].append({"x": x, "y": y})
                elif main[y][x] == "2":
                    output["objects"].append({"x": x, "y": y, "type": 2, "typeData": {}})
                elif main[y][x] == "3":
                    for i in range(len(output["objects"]) - 1, -1, -1):
                        if not "type" in output["objects"][i].keys():
                            continue
                        elif output["objects"][i]["type"] != 2:
                            continue
                        output["objects"][i]["typeData"]["x2"] = x
                        output["objects"][i]["typeData"]["y2"] = y
                        output["objects"][i]["typeData"]["speed"] = 1
                        break
                else:
                    output["objects"].append({"x": x, "y": y, "type": int(main[y][x]), "typeData": {}})
    return output

level = generateLevel(level)
print(level)
jsonLevel = json.dumps(level, indent=4)
with open("level.json", "w") as f:
    f.write(jsonLevel)
"""with open("compiled", "w") as f:
    f.write(json.dumps(level, indent=None))"""
