import pygame

page = "title"
current_match = "1v1"
Game_active = True

buttons = []
daShopButton = [] #stores shop buttons information

timexm = 1 #time multiplier (1 is default)
rogue = 1 # the current active rogue event

x_strech = 1
y_strech = 1
x_size = 800
y_size = 400

speed_mult = 1.5
dash_delay = 45
lunge_str = 4

bot_tick = 0

floor_y = y_size - 50

#pygame.display.set_icon
def calc_strech():
    global x_strech, x_size, y_strech, y_size, floor_y
    screen_size = pygame.display.get_window_size()
    x_strech = screen_size[0] / 800
    y_strech = screen_size[1] / 400
    x_size = screen_size[0]
    y_size = screen_size[1]
    floor_y = y_size - 50