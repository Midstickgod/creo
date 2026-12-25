#This is just so I can test it without having to actually make a level myself - Maybe I can js use AI lol

import random

objectChance = 0.2

length = int(input())

for i in range(length):
    rank = ""
    for i in range(5):
        if random.random() < objectChance:
            rank += "1"
        else:
            rank += "0"
    print(rank)
