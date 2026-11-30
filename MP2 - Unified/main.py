import pygame
import random
import hud_ui as ui
import test as mov
# frame rate is 60/s
# animation frame rate is 12/s
total_time=0
s_time_round=0

pygame.init()
Screen1 = pygame.display.set_mode((800,400))
color = (100, 100, 255)
Screen1.fill(color)
color2 = (100, 200, 255)
color3 = (200, 200, 255)

Game_active = True
animation_tick = 0
ticking_tool = 0
page = "title"
current_match = "1v1"
buttons = []

while Game_active:
	if page == "title":
		buttons = [ui.button_maker(x_cord= 100, y_cord= 300, x_size= 180, y_size= 60, texture= 4, set_page_to= "battle1v1"),
	 		ui.button_maker(x_cord= 300, y_cord= 300, x_size= 180, y_size= 60, texture= 5, set_page_to= "battlevbot"),
	 		ui.button_maker(x_cord= 500, y_cord= 300, x_size= 180, y_size= 60, texture= 6, set_page_to= "settings")]
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				Game_active = False
		if event.type == pygame.MOUSEBUTTONDOWN:
			if event.button == 1:
				for x in range(len(buttons)):
					if (buttons[x].x_cord < event.pos[0] < buttons[x].x_cord_max) and (buttons[x].y_cord < event.pos[1] < buttons[x].y_cord_max):
						page = buttons[x].page_output
					if (event.pos[0] < 10) and (event.pos[1] < 10):
						print("egg")

		Screen1.fill(color)
		for x in range(len(buttons)):
			ui.flet_button(buttons[x].x_cord, buttons[x].y_cord, buttons[x].x_size, buttons[x].y_size, buttons[x].texture_no)

	if page == "battle1v1":
		current_match = "1v1"
		buttons = [ui.button_maker(x_cord= 740, y_cord= 340, texture= 7, set_page_to= "pause"),
		           ui.button_maker(200, 100, set_page_to= "shop", button_output_type = "call_function"), #temporary
				   ui.button_maker(100, 100, set_page_to= "shop") ] # temporary

		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				Game_active = False
			if mov.rogue_display_timer == 0:
				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_0:
						mov.player1.frames = ui.get_player_texture2("_red")
						mov.player2.frames = ui.get_player_texture2("")
					if event.key == pygame.K_w and mov.player1.on_ground:
						mov.player1.velocity.y = -15
						mov.player1.on_ground = False
					if event.key == pygame.K_a:
						mov.player1.velocity.x -= 2
						mov.player1.facing = -1
					if event.key == pygame.K_d:
						mov.player1.velocity.x += 2
						mov.player1.facing = 1
					if event.key == pygame.K_UP and mov.player2.on_ground:
						mov.player2.velocity. y = -15
						mov.player2.on_ground = False
					if event.key == pygame.K_LEFT:
						mov.player2.velocity.x -=2
						mov.player2.facing = -1
					if event.key == pygame.K_RIGHT:
						mov.player2.velocity.x += 2
						mov.player2.facing = 1
					if event.key == pygame.K_s and mov.player1.alive():
						mov.player1.fire()
					if event.key == pygame.K_DOWN and mov.player2.alive():
						mov.player2.fire()
			if event.type == pygame.KEYUP:
				if event.key == pygame.K_a:
					mov.player1.velocity.x += 2
				if event.key == pygame.K_d:
					mov.player1.velocity.x -= 2
				if event.key == pygame.K_LEFT:
					mov.player2.velocity.x += 2
				if event.key == pygame.K_RIGHT:
					mov.player2.velocity.x -= 2
			if event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					for x in range(len(buttons)):
						if (buttons[x].x_cord < event.pos[0] < buttons[x].x_cord_max) and (buttons[x].y_cord < event.pos[1] < buttons[x].y_cord_max):
							if buttons[x].button_output_type == "set_page":
								page = buttons[x].page_output
							elif buttons[x].button_output_type == "call_function":
								print(buttons[x].page_output) # work on more
							
		if mov.rogue_display_timer == 0:
			if ticking_tool%60==0:
				s_time_round+=1
				total_time+=1
			if s_time_round == 10*mov.timexm:
				page = "shop"
				mov.rogueEvents(mov.player1,mov.player2)
				s_time_round=0
			mov.player1.update(mov.gravity, mov.floor_y)
			mov.player2.update(mov.gravity, mov.floor_y)
			mov.update_bullets()
		mov.timexm=1

		Screen1.fill((100,0,0))

		pygame.draw.line(Screen1, (200, 200, 200), (0, mov.floor_y), (800, mov.floor_y), 3)
		mov.sprites_list1.draw(Screen1)
		mov.Bullet_list.draw(Screen1)

		if mov.rogue_display_timer > 0 and mov.active_rogue_img is not None:
			if mov.rogue_y < 180:
				mov.rogue_y += 0.8
			img_rect = mov.active_rogue_img.get_rect(center=(400, int(mov.rogue_y)))
			Screen1.blit(mov.active_rogue_img, img_rect)
			mov.rogue_display_timer -= 1

		ui.make_event_display(s_time_round)
		ui.make_shop_display(total_time)
		
		#ui.display_num(total_time, 400, 360, 1)
		#ui.display_num(s_time_round, 400, 75, 1)
		ui.make_hud(15, 15, False, mov.player1.hp -1, mov.player1.hearts, mov.player1.rings, mov.player1.money)
		ui.make_hud(585, 15, True, mov.player2.hp -1, mov.player2.hearts, mov.player2.rings, mov.player2.money)
		
	if page == "battlevbot":
		current_match = "vbot"
		buttons = [ui.button_maker(x_cord= 740, y_cord= 340, texture= 7, set_page_to= "pause")]
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				Game_active = False
			if event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					for x in range(len(buttons)):
						if (buttons[x].x_cord < event.pos[0] < buttons[x].x_cord_max) and (buttons[x].y_cord < event.pos[1] < buttons[x].y_cord_max):
							page = buttons[x].page_output


		Screen1.fill(color3)

		ui.make_event_display(42)

		ui.display_num(total_time, 500, 300, 1)

		ui.make_hud(15, 15, False, 1, 2, 3, 4)

	if page == "settings":
		buttons = [ui.button_maker(x_cord= 100, y_cord= 200, x_size= 100, y_size= 100, texture= 0, set_page_to= "title")]
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				Game_active = False
		if event.type == pygame.MOUSEBUTTONDOWN:
			if event.button == 1:
				for x in range(len(buttons)):
					if (buttons[x].x_cord < event.pos[0] < buttons[x].x_cord_max) and (buttons[x].y_cord < event.pos[1] < buttons[x].y_cord_max):
						page = buttons[x].page_output
						
		Screen1.fill(color3)

	if page == "pause":
		buttons = [ui.button_maker(x_cord= 100, y_cord= 200, x_size= 100, y_size= 100, texture= 0, set_page_to= "battle"+ current_match),
		           ui.button_maker(x_cord= 200, y_cord= 200, x_size= 100, y_size= 100, texture= 1, set_page_to= "title")]
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				Game_active = False
			if event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					for x in range(len(buttons)):
						if (buttons[x].x_cord < event.pos[0] < buttons[x].x_cord_max) and (buttons[x].y_cord < event.pos[1] < buttons[x].y_cord_max):
							page = buttons[x].page_output
						if page == "title":
							s_time_round=0
							total_time=0
							mov.reset()

	if page == "shop":
		buttons = [ui.button_maker(x_cord= 100, y_cord= 200, x_size= 100, y_size= 100, texture= 0, set_page_to= "battle"+ current_match)]
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				Game_active = False
			if event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					for x in range(len(buttons)):
						if (buttons[x].x_cord < event.pos[0] < buttons[x].x_cord_max) and (buttons[x].y_cord < event.pos[1] < buttons[x].y_cord_max):
							page = buttons[x].page_output

	for x in range(len(buttons)):
		ui.flet_button(buttons[x].x_cord, buttons[x].y_cord, buttons[x].x_size, buttons[x].y_size, buttons[x].texture_no)
	
	pygame.display.update()
	pygame.Clock().tick(60)
	ticking_tool += 1
	if ticking_tool % 5 == 0:
		animation_tick += 1
	
	#ui.tick_event_popup() fix