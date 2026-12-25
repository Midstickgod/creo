#This is where the level is stored - I have a very bare bones editorish thing
#Then at the end I have a function to convert the level list into what main.py reads
#I also have a list of "compiled" levels - Not that big rn - In the file helpfully named "compiled"

level = ["""
00100
00000
00010
00000
00000
00100
00000
01001
01000
00010
10000
01000
00000
00001
00000
10010
00000
01000
00000
00000
00000
00010
00000
00000
00011
00100
00010
00000
00000
00001
00000
00001
10010
00000
00110
10010
00101
00000
00001
00000
01001
01001
00101
00100
00010
00011
00001
00101
00000
00000
10000
00010
01000
10010
00010
00100
01001
00000
10000
00100
00000
00000
00000
00001
10111
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
10101
00000
00001
00001
00010
10011
00000
11101
00100
00110
00100
00100
01000
00000
00110
10001
00001
10000
00100
01010
00000
00000
00000
01000
00000
00000
10010
00000
10000
00000
00100
10000
10000
10000
00100
00000
01000
10011
00000
""", "481958_Together.mp3", "#000033", 3]
#For the editor, level[0] is a place where I can add objects
#level[1] is the song
#level[2] is the backgorund colour
#level[3] is the speed of the level (Maybe I'll add player speed but if u wanna mess around I aim for 1.5x speed)


def generateLevel(level):
    main = level[0].split()
    main.reverse()
    output = {
        "len": len(main),
        "objects": [],
        "song": level[1],
        "bgColour": level[2],
        "speed": level[3]
    }
    for y in range(len(main)):
        for x in range(len(main[y])):
            if main[y][x] == "1":
                output["objects"].append({"x": x, "y": y})
    return output

level = generateLevel(level)
print(level)
