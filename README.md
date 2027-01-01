creo:

This is basically a rhythm game I made inspired by Geometry Dash.

How to download:
If ur a nerd u can download the repo through git (git clone "https://github.com/Midstickgod/creo.git")

I added creo.pyz which as a single file for everything so you don't have to download other modules (U still need .json files tho)

To download the packages do pip install [insert whatever missing package until it works] on Windows.
For Linux you can do (In this case arch) sudo pacman -S python-[insert whatever missing package until it works].
For Mac idk cos I've never used macOS but I assume similar to windows.

Intructions:

You need to constantly try to go up until eventually you reach the end of the level. The controls are WASD and if you got too low on the screen, you die - I haven't made anything that makes it look like you should die so stop complaining that there's a bug in my code - It's just a skill issue. You need to avoid the objects which are hopefully pretty clear - Black stuff is stationary and purple stuff move. You can also press shift whilst moving to go in tiny steps - Maybe I'll try and find a way to use it but it's kinda useless rn. 
There are also trigger, using the default settings:
Red lines are speed triggers - Change speed
Yellow lines (Only visible in debug mode) change the width of the level
Purple triggers are push triggers - Bring the player to a specific point in the level (Play it to understand)
Magenta triggers are pull triggers - Used continue from push point
Green triggers are mode triggers - Lock the player to a specific mode
Any other triggers are white triggers just because I care so much as to not make the game crash if you enter an invalid trigger
Also there are bg changing triggers

Also:

Escape/P: Pause (and unpause)
F3: Debug
% (Shift+5): Show/Hide Percentage
Q: Quit the game
Space: Restart level

Also feel free to mess around with the code - I have a dict with a bunch of settings at the top which you can mess around with that (hopefully) won't break anything.

You can also make your own levels - I have a l really bad level editor in lvl.py but once you understand how it works you can make a level compiled (Or more likely edit an existing compiled level) or make a better editor then me.

Have fun and ty for playing (or at least reading the README.md)
