import pygame
import lvl #Compiled level goes to level.json which is compiled at lvl.py - If you want to play the same level than you can comment this out to make the startup faster
import json
with open("level.json", "r") as level:
    level = json.load(level)
import screens
import math
import numpy as np
import soundcard
pygame.init()
PYGAME_DETECT_AVX2=1
defaultSettings = { # The * means you can change it in game
    "windowSize": (1600, 900), #Window is resizeable - This is just the default
    "FPS": 30,
    "debug": False, #* f3
    "gameSize": 3, #Grid thing takes up a third of the screen,
    "playerColours": ["red", "green"],
    "show%": True, #* %
    "playerSpeed": 5,
    "objectColours": ["black", "white", "purple"],
    "triggerColours": ["red", "yellow", "purple", "magenta", "white", "green"],
    "defaultColour": "white",
    "noclip": False, #Quite easy to make this changeable in game but icba (Tortoised?)
    "audioVisualiser": {
        "chunk": 1024,
        "bars": 64,
        "rate": 44100,
        "attack": 50.0,
        "decay": 0.15,
        "gain": 50.0,
    },
    "muted": False,
    "fullscreen": True #* f or f4
}
start = 0 #Start the level at the y-level
settingsOverride = False
with open("settings.json", "r") as settings:
    try:
        settings = json.load(settings)
    except:
        settings = defaultSettings
    if settingsOverride:
        settings = defaultSettings
with open("settings.json", "w") as f:
    f.write(json.dumps(settings, indent=4))

squareWidth = (settings["windowSize"][0] // settings["gameSize"]) // 5
gridXoffset = settings["windowSize"][0] * (settings["gameSize"] - 1) / settings["gameSize"] / 2
playerRank = settings["windowSize"][1] // squareWidth - 1
lineHeight = (playerRank - 2) * squareWidth
playerSpeed = settings["playerSpeed"] / settings["FPS"]
if settings["fullscreen"]:
    surface = pygame.display.set_mode(settings["windowSize"], pygame.FULLSCREEN)
else:
    surface = pygame.display.set_mode(settings["windowSize"], pygame.RESIZABLE)

pygame.display.set_caption("Creo - Speed")
calibriSmall = pygame.font.SysFont("Calibri", 15)
calibriLarge = pygame.font.SysFont("Calibri", 30)

#Audio visualiser
if level["audioVisualiser"]["mode"] == 3:
    settings["audioVisualiser"]["bars"] = settings["audioVisualiser"]["bars"] // 2
defaultSpeaker = soundcard.default_speaker()
loopbackMic = soundcard.get_microphone(id = str(defaultSpeaker.name), include_loopback = True)
mic = loopbackMic.recorder(samplerate = settings["audioVisualiser"]["rate"], blocksize = settings["audioVisualiser"]["chunk"])
mic.__enter__()
currentHeights = np.zeros(settings["audioVisualiser"]["bars"])
barWidth = settings["windowSize"][0] / settings["audioVisualiser"]["bars"]
if level["audioVisualiser"]["mode"] == 3:
    barWidth *= (1 / settings["gameSize"]) * (settings["gameSize"] - 1) / 2

#===CLASSES===#

class Player:
    def __init__(self):
        self.name = "Archie"
        self.coords = [2.5, start + 0.5]
        self.controls = [["w", "up"], ["a", "left"], ["s", "down"], ["d", "right"]]
        self.dead = False
        self.hitbox = (self.coords[0] + 0.25, self.coords[1] + 0.25, 0.5, 0.5)
        self.finished = False
        self.noclip = settings["noclip"]
        self.pushed = False
        self.mode = 0
        self.modeLocked = False
    def tick(self):
        if not self.modeLocked:
            if "left shift" in keysDown:
                self.mode = 1
            else:
                if self.mode == 1:
                    self.coords[0] = math.floor(self.coords[0]) + 0.5
                    self.coords[1] = math.floor(self.coords[1]) + 0.5#Rounds it to nearest square if your not aligned
                    if self.coords[0] < levelxRanges[int(self.coords[1])][0]:#Generosity
                        self.coords[0] += 1
                    if self.coords[0] > levelxRanges[int(self.coords[1])][1]:
                        self.coords[0]
                    if levelRank - self.coords[1] < playerRank and self.coords[1] < levelRank:
                        self.coords[1] += 1
                self.mode = 0
        if self.mode == 1:
            for key in keysDown:
                if key in self.controls[0]: #Up - W
                    self.coords[1] += playerSpeed
                    if self.coords[1] >= level["len"]:
                        self.finished = True
                        self.finalCoords = translateCoords(self.coords)
                        return
                    if self.coords[1] - levelRank > playerRank:
                        self.coords[1] -= playerSpeed
                if key in self.controls[1]: #Left - A
                    self.coords[0] -= playerSpeed
                if key in self.controls[2]: #Down - S
                    self.coords[1] -= playerSpeed
                if key in self.controls[3]: # Right - D
                    self.coords[0] += playerSpeed
        elif self.mode == 0:
            for key in keyPresses:
                if key in self.controls[0]: #Up - W
                    self.coords[1] += 1
                    if self.coords[1] >= level["len"]:
                        self.finished = True
                        self.finalCoords = translateCoords(self.coords)
                        return
                    if self.coords[1] - levelRank > playerRank:
                        self.coords[1] -= 1
                if key in self.controls[1]: #Left - A
                    self.coords[0] -= 1
                if key in self.controls[2]: #Down - S
                    self.coords[1] -= 1
                if key in self.controls[3]: # Right - D
                    self.coords[0] += 1
        self.coords[1] %= level["len"]
        self.hitbox = (self.coords[0] - 0.25, self.coords[1] + 0.25, 0.5, 0.5)
        
        #Death checks
        if self.coords[0] < levelxRanges[int(self.coords[1])][0] or self.coords[0] > levelxRanges[int(self.coords[1])][1]:
            self.dead = True
        if levelRank - self.coords[1] < playerRank and self.coords[1] < levelRank:
            self.dead = True
        
        for object in objects:
            if self.hitbox[0] < object.coords[0] + object.dimensions[0] and self.hitbox[0] + self.hitbox[2] > object.coords[0]:
                if self.hitbox[1] > object.coords[1] - object.dimensions[1] and self.hitbox[1] - self.hitbox[3] < object.coords[1]:
                    self.dead = True
                    break
        
        if self.noclip:
            self.dead = False

class Object:
    def __init__(self, data):
        self.data = data
        self.type = data["type"] if "type" in data.keys() else 0 #0 is normal (The black ones) and 2 is moving (Purple)
        self.typeData = data["typeData"] if "typeData" in data.keys() else {}
        self.coords = [data["x"], data["y"]]
        self.dimensions = [1, 1]
        self.colour = settings["objectColours"][self.type] if self.type <= len(settings["objectColours"]) - 1 else settings["defaultColour"]
        if self.type == 2:
            self.coordsFrom = self.coords.copy()
            self.coordsTo = (self.typeData["x2"], self.typeData["y2"])
            distance = math.sqrt((self.coordsTo[0] - self.coords[0]) ** 2 + (self.coordsTo[1] - self.coords[1]) ** 2)
            self.speed = ((self.coordsTo[0] - self.coords[0]) / self.typeData["speed"] / settings["FPS"], (self.coordsTo[1] - self.coords[1]) / self.typeData["speed"] / settings["FPS"]) #Per frame movement (in the game not screen movement)
            self.onReturn = False
    def tick(self):
        if self.type == 2:
            if self.onReturn:
                self.coords[0] -= self.speed[0]
                self.coords[1] -= self.speed[1]
                if (self.speed[0] >= 0) == (self.coords[0] <= self.coordsFrom[0]):
                    if (self.speed[1] >= 0) == (self.coords[1] <= self.coordsFrom[1]):
                        self.onReturn = False
            else:
                self.coords[0] += self.speed[0]
                self.coords[1] += self.speed[1]
                if (self.speed[0] >= 0) == (self.coords[0] >= self.coordsTo[0]):
                    if (self.speed[1] >= 0) == (self.coords[1] >= self.coordsTo[1]):
                        self.onReturn = True

class Trigger:
    def __init__(self, data):
        self.data = data
        self.type = data["type"]
        self.touch = data["touch"] if "touch" in data.keys() else False
        self.typeData = data["typeData"]
        self.coords = (data["x"], data["y"])
        self.passed = False
        self.colour = settings["triggerColours"][self.type] if self.type <= len(settings["triggerColours"]) - 1 else settings["defaultColour"]
        if self.type == 0:
            self.newSpeed = self.typeData["speed"]
        if self.type == 1:
            self.newxRange = self.typeData["xRange"]
        if self.type == 4:
            self.newColour = self.typeData["colour"]
            self.colour = self.typeData["colour"]
        if self.type == 5:
            self.newMode = self.typeData["newMode"]
                
#===FUNCTIONS===#

def translateCoords(coords): #This converts the coords relative to the game grid to windowCoords that pygame can use
    screenX = coords[0] * squareWidth + gridXoffset
    screenY = (playerRank - coords[1] + levelRank) * squareWidth + tileOffset
    if screenY > settings["windowSize"][1]:
        screenY -= level["len"] * squareWidth
    return (screenX, screenY)

#===START===#

tileOffset = 0
levelRank = start
paused = False

player = Player()

objects = []
for object in level["objects"]:
    objects.append(Object(object))
triggers = []
for trigger in level["triggers"]:
    triggers.append(Trigger(trigger))
song = pygame.mixer.music.load(level["song"])
if settings["muted"]:
    pygame.mixer.music.set_volume(0)

#Annoying algorithm to calculate the length of time to get to a specific point in the level
orderedSpeeds = triggers.copy()
orderedSpeeds = list(filter(lambda i: i.type == 0, orderedSpeeds))
orderedSpeeds = [[i.newSpeed, i.coords[1]] for i in orderedSpeeds] #first element is speed second element is y level
orderedSpeeds.append([level["speed"], 0])
orderedSpeeds.append([level["speed"], level["len"]])
orderedSpeeds.sort(key=lambda element: element[1])
levelLen = 0
totalTime = 0
flag = True
for i in range(len(orderedSpeeds)):
    if not i == len(orderedSpeeds) - 1:
        totalTime += (orderedSpeeds[i + 1][1] - orderedSpeeds[i][1]) / orderedSpeeds[i][0]
        if orderedSpeeds[i + 1][1] > start and flag:
            flag = False
            group = orderedSpeeds[i]
            startTime = totalTime - ((orderedSpeeds[i + 1][1] - orderedSpeeds[i][1]) / orderedSpeeds[i][0])
startTime = startTime + (start - group[1]) / group[0]
print("Level length: " + str(int(totalTime)) + "s")
pygame.mixer.music.play(-1, startTime)
bgColour = level["bgColour"]
speed = group[0] #Tiles per second
speed = (speed * squareWidth) / settings["FPS"] #Tiles per frame
xRange = level["xRange"]
levelxRanges = [[-128, 127]] * level["len"]
levelxRanges[0] = level["xRange"]
for trigger in triggers:
    if trigger.type == 1:
        levelxRanges[trigger.coords[1]] = trigger.newxRange
for i in range(1, len(levelxRanges)):
    if levelxRanges[i] == [-128, 127]:
        levelxRanges[i] = levelxRanges[i-1]
gridColLen = len(level["gridColours"])
darken = 0.3
darkenedGrid = [pygame.Color(i).lerp("black", darken) for i in level["gridColours"]]

#===MAIN LOOP===#

flag = True
clock = pygame.time.Clock()
keysDown = {}
keyPresses = {}
while flag == True:
    pygame.display.flip()
    surface.fill(bgColour)

    if not paused and not player.dead: # This single if statement has all of the tick-logic lol - The rest is basically just graphics
        tileOffset += speed
        if tileOffset >= squareWidth:
            levelRank += 1
            tileOffset -= squareWidth
        levelRank %= level["len"]
        if not (player.finished or player.pushed):
            player.tick()
        if player.pushed:
            if player.coords[1] > levelRank + 2 + tileOffset / squareWidth:
                player.coords[1] -= 0.1
                if player.coords[1] < levelRank + 2:
                    player.coords[1] = levelRank + 2 + tileOffset / squareWidth
            else:
                player.coords[1] = levelRank + 2 + tileOffset / squareWidth
        for object in objects:
            object.tick()

        #Audio visualiser
        samples = mic.record(numframes=settings["audioVisualiser"]["chunk"])
        samples.flatten()
        fftMagnitudes = np.abs(np.fft.rfft(samples))
        usableBins = fftMagnitudes[:len(fftMagnitudes) // 2]
        binsPerBar = len(usableBins) // settings["audioVisualiser"]["bars"]
        barValues = [np.mean(usableBins[i*binsPerBar:(i+1)*binsPerBar]) for i in range(settings["audioVisualiser"]["bars"])]
        
    #Audio visualiser (Graphics)
    if level["audioVisualiser"]["mode"] == 2 or level["audioVisualiser"]["mode"] == 3:
        for i, val in enumerate(barValues):
            targetHeight = np.sqrt(val) * settings["audioVisualiser"]["gain"]
            if targetHeight > currentHeights[i]:
                currentHeights[i] += (targetHeight - currentHeights[i]) * settings["audioVisualiser"]["attack"]
            else:
                currentHeights[i] += (targetHeight - currentHeights[i]) * settings["audioVisualiser"]["decay"]
            barHeight = int(currentHeights[i])
            x = i * barWidth
            y = settings["windowSize"][1] - barHeight
            pygame.draw.rect(surface, level["audioVisualiser"]["colour"], (x + 2, y, barWidth - 4, barHeight))
            if level["audioVisualiser"]["mode"] == 3:
                x2 = (settings["windowSize"][0]) - (i + 1) * barWidth
                pygame.draw.rect(surface, level["audioVisualiser"]["colour"], (x2 + 2, y, barWidth - 4, barHeight))

    #Grid - Rendered differently from other stuff cos it's complicated and when commenting I don't know what the fuck is going on
    for y in range(-1, settings["windowSize"][1] // squareWidth + 1):
        relativeY = (levelRank + playerRank - y) % level["len"]
        for x in range(levelxRanges[relativeY][0], levelxRanges[relativeY][1]):
            if relativeY <= levelRank + 2:
                colour = darkenedGrid[(x+y+levelRank%2)%gridColLen]
            else:
                colour = level["gridColours"][(x+y+levelRank%2)%gridColLen]
            if y == playerRank and settings["debug"]:
                colour = "#ffaaaa"
            tile = pygame.Rect(x * squareWidth + gridXoffset, (y) * squareWidth + tileOffset, squareWidth, squareWidth)
            pygame.draw.rect(surface, colour, tile)
    
    #Player
    if player.finished:
        pygame.draw.circle(surface, settings["playerColours"][player.mode], player.finalCoords, squareWidth * (math.sqrt(2) / 4), width=0)
    else:
        playerScreenCoords = translateCoords(player.coords)
        pygame.draw.circle(surface, settings["playerColours"][player.mode], playerScreenCoords, squareWidth * (math.sqrt(2) / 4), width=0)

    #Objects
    for object in objects:
        objectScreenCoords = translateCoords(object.coords)
        if objectScreenCoords[1] < object.dimensions[1] * -squareWidth or objectScreenCoords[1] > settings["windowSize"][1]:
            continue
        else:
            screenObject = pygame.Rect(objectScreenCoords[0], objectScreenCoords[1], object.dimensions[0] * squareWidth, object.dimensions[1] * squareWidth)
            pygame.draw.rect(surface, object.colour, screenObject)
    
    #Triggers
    for trigger in triggers:
        triggerScreenCoords = translateCoords(trigger.coords)
        if not (triggerScreenCoords[1] < 0 or triggerScreenCoords[1] > settings["windowSize"][1] or trigger.passed):
            if not (trigger.type == 1 or trigger.type == 4) or settings["debug"]:
                pygame.draw.line(surface, trigger.colour, (gridXoffset - squareWidth, triggerScreenCoords[1]), (gridXoffset + squareWidth * 6, triggerScreenCoords[1]))
            if (trigger.touch and player.coords[1] > trigger.coords[1]) or (not trigger.touch and levelRank + 2 + tileOffset / squareWidth > trigger.coords[1]) and not trigger.passed:
                if trigger.type == 0:
                    speed = trigger.newSpeed
                    speed = (speed * squareWidth) / settings["FPS"]
                if trigger.type == 2:
                    player.pushed = True
                if trigger.type == 3:
                    player.pushed = False
                if trigger.type == 4:
                    bgColour = trigger.newColour
                if trigger.type == 5:
                    if trigger.newMode == -1:
                        player.modeLocked = False
                    else:
                        player.modeLocked = True
                        player.mode = trigger.newMode
                trigger.passed = True
    pygame.draw.line(surface, level["bgColour"], (0, lineHeight), (settings["windowSize"][0], lineHeight), width=2)

    pygame.draw.rect(surface, "white", pygame.Rect(-5, -5, settings["windowSize"][0] + 10, settings["windowSize"][1] + 10), 5)
    if settings["show%"]:
        surface.blit(calibriLarge.render(f"{((levelRank + tileOffset / squareWidth) / level["len"] * 100):.1f}%", True, "white"), (settings["windowSize"][0] - 100, 10))
    
    #Audio visualiser - Overlay
    if level["audioVisualiser"]["mode"] == 1:
        for i, val in enumerate(barValues):
            targetHeight = min(settings["windowSize"][1], np.sqrt(val) * settings["audioVisualiser"]["gain"])
            if targetHeight > currentHeights[i]:
                currentHeights[i] += (targetHeight - currentHeights[i]) * settings["audioVisualiser"]["attack"]
            else:
                currentHeights[i] += (targetHeight - currentHeights[i]) * settings["audioVisualiser"]["decay"]
            barHeight = int(currentHeights[i])
            x = i * barWidth
            y = settings["windowSize"][1] - barHeight
            pygame.draw.rect(surface, level["audioVisualiser"]["colour"], (x + 2, y, barWidth - 4, barHeight))

    #Screens
    if paused:
        screens.paused(settings["windowSize"], surface)
    if player.dead:
        pygame.mixer.music.stop()
        screens.death(settings["windowSize"], surface)
    if player.finished:
        screens.win(settings["windowSize"], surface)
   
    #Debug
    if settings["debug"]:
        surface.blit(calibriSmall.render(f"FPS: {clock.get_fps():.1f}", True, "white"), (5, 5))
        surface.blit(calibriSmall.render(f"levelRank: {levelRank}", True, "white"), (5, 20))
        surface.blit(calibriSmall.render(f"playerRank: {playerRank}", True, "white"), (5, 50))
        surface.blit(calibriSmall.render(f"Player coords: X={player.coords[0]}, Y={player.coords[1]}", True, "white"), (5, 35))

        playerScreenHitbox = translateCoords((player.hitbox[0], player.hitbox[1]))
        hitbox = pygame.Rect(playerScreenHitbox[0], playerScreenHitbox[1], player.hitbox[2] * squareWidth, player.hitbox[3] * squareWidth)
        pygame.draw.rect(surface, "blue", hitbox)
    
    keyPresses = {}
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.display.quit()
            print("Quitting...")
            flag = False
        if event.type == pygame.KEYDOWN:
            if settings["debug"]:
                print(pygame.key.name(event.key))
            keysDown[pygame.key.name(event.key)] = True
            keyPresses[pygame.key.name(event.key)] = True
            if pygame.key.name(event.key) == "f3":
                settings["debug"] = not settings["debug"]
                if settings["debug"]:
                    print("<Debug enabled>")
                else:
                    print("<Debug disabled>")
            if (pygame.key.name(event.key) == "p") and not player.dead:
                paused = not paused
                if paused:
                    print("<Pausing>")
                    pygame.mixer.music.pause()
                else:
                    print("<Unpausing>")
                    pygame.mixer.music.unpause()
            if pygame.key.name(event.key) == "m":
                settings["muted"] = not settings["muted"]
                if settings["muted"]:
                    print("<Muting>")
                    pygame.mixer.music.set_volume(0)
                else:
                    print("<Unmuting>")
                    pygame.mixer.music.set_volume(1)
            if pygame.key.name(event.key) == "f" or pygame.key.name(event.key) == "f4":
                pygame.display.toggle_fullscreen()
                settings["fullscreen"] = not settings["fullscreen"]
                print("Toggling fullscreen")
            if pygame.key.name(event.key) == "space" and (player.dead or player.finished):
                #Restart
                print("<Restarting>")
                tileOffset = 0
                levelRank = start
                paused = False
                player = Player()
                objects = []
                for object in level["objects"]:
                    objects.append(Object(object))
                triggers = []
                for trigger in level["triggers"]:
                    triggers.append(Trigger(trigger))
                bgColour = level["bgColour"]
                speed = group[0] #Tiles per second
                speed = (speed * squareWidth) / settings["FPS"] #Tiles per frame
                xRange = level["xRange"]
                pygame.mixer.music.play(-1)
                levelxRanges = [[-128, 127]] * level["len"]
                levelxRanges[0] = level["xRange"]
                for trigger in triggers:
                    if trigger.type == 1:
                        levelxRanges[trigger.coords[1]] = trigger.newxRange
                for i in range(1, len(levelxRanges)):
                    if levelxRanges[i] == [-128, 127]:
                        levelxRanges[i] = levelxRanges[i-1]
                gridColLen = len(level["gridColours"])

            if pygame.key.name(event.key) == "5" and ("left shift" in keysDown or "right shift" in keysDown):
                settings["show%"] = not settings["show%"]
                if settings["debug"]:
                    if settings["show%"]:
                        print("<Showing Percent>")
                    else:
                        print("<Hiding Percent>")
            if pygame.key.name(event.key) == "q" and (paused or player.finished or player.dead):
                pygame.display.quit()
                print("Quitting...")
                flag = False
        if event.type == pygame.KEYUP:
            keysDown.pop(pygame.key.name(event.key))
        if event.type == pygame.VIDEORESIZE: #I thought it would be harder to make it any sized window - Also means u can larp with hyprland with it
            settings["windowSize"] = pygame.display.get_surface().get_size()

            squareWidth = (settings["windowSize"][0] // settings["gameSize"]) // 5
            gridXoffset = settings["windowSize"][0] * (settings["gameSize"] - 1) / settings["gameSize"] / 2
            playerRank = settings["windowSize"][1] // squareWidth - 1
            lineHeight = (playerRank - 1) * squareWidth
            playerSpeed = settings["playerSpeed"] / settings["FPS"]
            barWidth = settings["windowSize"][0] / settings["audioVisualiser"]["bars"]

    clock.tick(settings["FPS"])

pygame.mixer.music.stop()
pygame.quit()
mic.__exit__(None, None, None)
