import pygame
import test as mov
import global_data as gd


def general_events(event):
	if event.type == pygame.QUIT:
		gd.Game_active = False
	if event.type == pygame.KEYDOWN:
		if event.key == pygame.K_F11:
			pygame.display.toggle_fullscreen()
	if event.type == pygame.MOUSEBUTTONDOWN:
		if event.button == 1:
			for x in range(len(gd.buttons)):
					if (gd.buttons[x].x_cord < event.pos[0] < gd.buttons[x].x_cord_max ) and (gd.buttons[x].y_cord < event.pos[1] < gd.buttons[x].y_cord_max):
						if gd.buttons[x].button_output_type == "set_page":
							gd.page = gd.buttons[x].page_output
						elif gd.buttons[x].button_output_type == "call_function":
							print(gd.buttons[x].page_output)
						elif gd.buttons[x].button_output_type == "skin_change":
							print(f"set skin to {gd.buttons[x].page_output}")
							mov.player1.frames = mov.ui.get_player_texture2(gd.buttons[x].page_output)


def shop_main():
	gd.buttons = [mov.ui.button_maker(x_cord= 100, y_cord= 200, x_size= 100, y_size= 100, texture= 0, set_page_to= "battle"+ gd.current_match)]
	for event in pygame.event.get():
		general_events(event)