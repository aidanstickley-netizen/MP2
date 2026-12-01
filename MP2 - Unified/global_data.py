import pygame

page = "title"
current_match = "1v1"
Game_active = True
buttons = []

x_strech = 1
y_strech = 1

#pygame.display.set_icon
def calc_strech():
    global x_strech
    global y_strech
    screen_size = pygame.display.get_window_size()
    x_strech = screen_size[0] / 800
    y_strech = screen_size[1] / 400
