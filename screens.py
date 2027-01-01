#This is where I have all of the stationary screens because they don't really do that much but take up a lot of words
#It's because one time I made a snake game and the screens were a bit more complex so they took up like 90% of the code

import pygame
pygame.init()

calibriLarge = pygame.font.SysFont("Calibri", 30)

def paused(windowSize, surface):
    alpha = pygame.Surface(windowSize, pygame.SRCALPHA)
    pygame.draw.rect(alpha, "#000000aa", alpha.get_rect())
    surface.blit(alpha, (0, 0))
    text = calibriLarge.render("Press q to quit", True, "white")
    surface.blit(text, text.get_rect(center = surface.get_rect().center)) 

def death(windowSize, surface):
    alpha = pygame.Surface(windowSize, pygame.SRCALPHA)
    pygame.draw.rect(alpha, "#000000aa", alpha.get_rect())
    surface.blit(alpha, (0, 0))
    text = calibriLarge.render("You died ):", True, "white")
    surface.blit(text, text.get_rect(center = surface.get_rect().center)) 
    text = calibriLarge.render("Press space to try again", True, "white")
    surface.blit(text, (text.get_rect(center = surface.get_rect().center)[0], text.get_rect(center = surface.get_rect().center)[1] + 40))

def win(windowSize, surface):
    alpha = pygame.Surface(windowSize, pygame.SRCALPHA)
    pygame.draw.rect(alpha, "#000000aa", alpha.get_rect())
    surface.blit(alpha, (0, 0))
    text = calibriLarge.render("U one!", True, "white")
    surface.blit(text, text.get_rect(center = surface.get_rect().center))

