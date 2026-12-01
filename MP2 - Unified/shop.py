import pygame
import test as mov
import hud_ui as ui
import global_data as gd


def shop_main():
	gd.buttons = [ui.button_maker(x_cord= 100, y_cord= 200, x_size= 100, y_size= 100, texture= 0, set_page_to= "battle"+ gd.current_match)]
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			gd.Game_active = False
		if event.type == pygame.MOUSEBUTTONDOWN:
			if event.button == 1:
				for x in range(len(gd.buttons)):
					if (gd.buttons[x].x_cord * gd.x_strech < event.pos[0] < gd.buttons[x].x_cord_max * gd.x_strech) and (gd.buttons[x].y_cord * gd.y_strech < event.pos[1] < gd.buttons[x].y_cord_max * gd.y_strech):
						gd.page = gd.buttons[x].page_output