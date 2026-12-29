import pygame
import random
import hud_ui as ui
import test as mov
import global_data as gd
import shop
import bot_brain as bot
import particles_maker as part

# frame rate is 60/s
# animation frame rate is 12/s
total_time = 0
s_time_round = 0
open_shop_after_event = False

pygame.init()
Screen1 = pygame.display.set_mode((800, 400), pygame.RESIZABLE)
color = (100, 100, 255)
Screen1.fill(color)
color2 = (100, 200, 255)
color3 = (200, 200, 255)

pygame.display.set_caption("Shower Curtain Ring Wars 2: The Final PVP Battle, The Final Stand: The Sequel")

animation_tick = 0
ticking_tool = 0

mouse_down = False
mouse_position = [gd.x_size / 2]

def blit_if_players_down():
	if mov.player1.hearts <= 0:
		Screen1.blit(pygame.transform.scale(ui.player_down_event[0], (gd.x_size, gd.y_size)), (0, 0))
	elif mov.player2.hearts <= 0:
		Screen1.blit(pygame.transform.scale(ui.player_down_event[1], (gd.x_size, gd.y_size)), (0, 0))

# transfers data causing stuff to work
def implement_save_data():
	mov.player1.frames = ui.get_player_texture2(gd.save_data["player1skin"])
	mov.player2.frames = ui.get_player_texture2(gd.save_data["player2skin"])
	gd.speed_mult = gd.save_data["speed_mult"]

gd.retrive_data()
implement_save_data()

def general_events(event):
	global s_time_round, total_time, open_shop_after_event
	if event.type == pygame.WINDOWRESIZED or random.randint(1, 120) == 1:
		gd.calc_strech()
	if event.type == pygame.QUIT:
		gd.Game_active = False
	if event.type == pygame.KEYDOWN:
		if event.key == pygame.K_F11:
			pygame.display.toggle_fullscreen()
			gd.calc_strech()
	if event.type == pygame.MOUSEBUTTONDOWN:
		if event.button == 1:
			for x in range(len(gd.buttons)):
				if (gd.buttons[x].x_cord < event.pos[0] < gd.buttons[x].x_cord_max) and (gd.buttons[x].y_cord < event.pos[1] < gd.buttons[x].y_cord_max):
					if gd.buttons[x].button_output_type == "set_page":
						gd.page = gd.buttons[x].page_output
						if gd.page in ("battle1v1", "battlevbot"):
							gd.current_match = "1v1" if gd.page == "battle1v1" else "vbot"
							s_time_round = 0
							total_time = 0
							open_shop_after_event = False
							mov.game_map.load_random_level()
							mov.player1.rect.topleft = mov.game_map.p1_spawn
							mov.player1.pos_x, mov.player1.pos_y = float(mov.player1.rect.x), float(mov.player1.rect.y)
							mov.player2.rect.topleft = mov.game_map.p2_spawn
							mov.player2.pos_x, mov.player2.pos_y = float(mov.player2.rect.x), float(mov.player2.rect.y)
						elif gd.page == "title":
							gd.store_data(gd.save_data)
							s_time_round = 0
							total_time = 0
							open_shop_after_event = False
							mov.reset()

					elif gd.buttons[x].button_output_type == "call_function":
						print(gd.buttons[x].page_output)

					elif gd.buttons[x].button_output_type == "skin_change1":
						gd.save_data["player1skin"] = str(gd.buttons[x].page_output)
						mov.player1.frames = ui.get_player_texture2(gd.buttons[x].page_output)

					elif gd.buttons[x].button_output_type == "skin_change2":
						gd.save_data["player2skin"] = str(gd.buttons[x].page_output)
						mov.player2.frames = ui.get_player_texture2(gd.buttons[x].page_output)

while gd.Game_active:
	clock = pygame.time.Clock()
	if gd.page == "title":
		Screen1.fill(color)
		gd.buttons = [
			ui.button_maker(x_cord= gd.x_size/2 - 300, y_cord= gd.y_size - 100 * gd.y_strech, x_size= 180, y_size= 60, texture= 4, set_page_to= "battle1v1"),
			ui.button_maker(x_cord= gd.x_size/2 - 100, y_cord= gd.y_size - 100 * gd.y_strech, x_size= 180, y_size= 60, texture= 5, set_page_to= "battlevbot"),
			ui.button_maker(x_cord= gd.x_size/2 + 100, y_cord= gd.y_size - 100 * gd.y_strech, x_size= 180, y_size= 60, texture= 6, set_page_to= "settings")
		]
		for event in pygame.event.get():
			general_events(event)
			if event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					if (event.pos[0] < 10) and (event.pos[1] < 10):
						print("egg")
						gd.reset_save_data()
						implement_save_data()
						print("your save data has been reset")
						mov.player1.money += 10000000
						mov.player1.rings += 10000000
						mov.player2.money += 10000000
						mov.player2.rings += 10000000
		ui.logo = pygame.transform.smoothscale(ui.logo, (400, 200))
		logo_rect = ui.logo.get_rect(center=(gd.x_size / 2, gd.y_size / 2 - 100))
		Screen1.blit(ui.logo, logo_rect)
		if gd.save_data["has_opened_game"] == False:
			print("welcome to SCRW2:TFPVPBTFS:TS")

	if gd.page == "battle1v1":
		gd.current_match = "1v1"
		gd.buttons = [
			ui.button_maker(x_cord= gd.x_size - 60, y_cord= gd.y_size - 60, texture= 7, set_page_to= "pause"),
			ui.button_maker(100, 100, set_page_to= "shop") # temporary
		]

		for event in pygame.event.get():
			general_events(event)
			if mov.rogue_display_timer == 0:
				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_w and mov.player1.on_ground:
						mov.player1.velocity.y = -15
						mov.player1.on_ground = False
					if event.key == pygame.K_a:
						mov.player1.moving_left = True
					if event.key == pygame.K_d:
						mov.player1.moving_right = True
					if event.key == pygame.K_i and mov.player2.on_ground:
						mov.player2.velocity.y = -15
						mov.player2.on_ground = False
					if event.key == pygame.K_j:
						mov.player2.moving_left = True
					if event.key == pygame.K_l:
						mov.player2.moving_right = True
					if event.key == pygame.K_s and mov.player1.alive():
						mov.player1.fire()
					if event.key == pygame.K_k and mov.player2.alive():
						mov.player2.fire()
					if event.key == pygame.K_e:
						mov.player1.lunge(gd.lunge_str)
					if event.key == pygame.K_o:
						mov.player2.lunge(gd.lunge_str)
					if event.key == pygame.K_q and mov.player1.alive():
						mov.player1.active_defence()
					if event.key == pygame.K_u and mov.player2.alive():
						mov.player2.active_defence()

					if event.key == pygame.K_1:
						mov.player1.active_slot = 0
					if event.key == pygame.K_2:
						mov.player1.active_slot = 1
					if event.key == pygame.K_3:
						mov.player1.active_slot = 2

					if event.key == pygame.K_8:
						mov.player2.active_slot = 0
					if event.key == pygame.K_9:
						mov.player2.active_slot = 1
					if event.key == pygame.K_0:
						mov.player2.active_slot = 2

			if event.type == pygame.KEYUP:
				if event.key == pygame.K_a:
					mov.player1.moving_left = False
				if event.key == pygame.K_d:
					mov.player1.moving_right = False
				if event.key == pygame.K_j:
					mov.player2.moving_left = False
				if event.key == pygame.K_l:
					mov.player2.moving_right = False

		if mov.rogue_display_timer == 0:
			if open_shop_after_event:
				open_shop_after_event = False
				if mov.player1.alive() and mov.player2.alive():
					gd.page = "shop"

			if ticking_tool % 60 == 0:
				s_time_round += 1
				total_time += 1
			if ticking_tool % 360 == 0:
				mov.player1.heal(2)
				mov.player2.heal(2)
			if s_time_round >= 30 * gd.timexm:
				gd.timexm = 1
				mov.rogueEvents(mov.player1, mov.player2)
				s_time_round = 0
				open_shop_after_event = True

			mov.player1.update(mov.gravity, mov.game_map.walls)
			mov.player2.update(mov.gravity, mov.game_map.walls)
			mov.update_bullets()

		Screen1.fill((100, 0, 0))
		mov.game_map.update_camera([mov.player1, mov.player2], gd.x_size, gd.y_size)
		mov.game_map.draw(Screen1)
		mov.game_map.draw_group(Screen1, mov.sprites_list1)
		for p in (mov.player1, mov.player2):
			if p.da and p.alive():
				shield_rect = p.rect.move(-mov.game_map.cam_x, -mov.game_map.cam_y)
				pygame.draw.rect(Screen1, (80, 220, 255), shield_rect, 2, border_radius=4)
		mov.game_map.draw_group(Screen1, mov.Bullet_list)
		part.blit_all_particles((mov.game_map.cam_x, mov.game_map.cam_y))
		if mov.rogue_display_timer > 0 and mov.active_rogue_img is not None:
			if mov.rogue_y < gd.y_size * 0.45:
				mov.rogue_y += 1.8
			img_rect = mov.active_rogue_img.get_rect(center=(gd.x_size / 2, int(mov.rogue_y)))
			Screen1.blit(mov.active_rogue_img, img_rect)
			mov.rogue_display_timer -= 1

		ui.make_event_display(s_time_round, (gd.x_size / 2) - 67, event= gd.rogue)
		ui.make_shop_display(total_time, (gd.x_size / 2) - 58, gd.y_size - 30)

		ui.make_hud(15, 15, False, mov.player1.hp - 1, mov.player1.hearts, mov.player1.rings, mov.player1.money, mov.player1.inv, mov.player1.active_slot, mov.player1.ed, mov.player1.da, mov.player1.dt, mov.player1.dct)
		ui.make_hud(gd.x_size - 215, 15, True, mov.player2.hp - 1, mov.player2.hearts, mov.player2.rings, mov.player2.money, mov.player2.inv, mov.player2.active_slot, mov.player2.ed, mov.player2.da, mov.player2.dt, mov.player2.dct)
		blit_if_players_down()

	if gd.page == "battlevbot":
		gd.current_match = "vbot"
		gd.buttons = [
			ui.button_maker(x_cord= gd.x_size - 60, y_cord= gd.y_size - 60, texture= 7, set_page_to= "pause"),
			ui.button_maker(100, 100, set_page_to= "shop") # temporary
		]

		for event in pygame.event.get():
			general_events(event)
			if mov.rogue_display_timer == 0:
				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_w and mov.player1.on_ground:
						mov.player1.velocity.y = -15
						mov.player1.on_ground = False
					if event.key == pygame.K_a:
						mov.player1.moving_left = True
					if event.key == pygame.K_d:
						mov.player1.moving_right = True
					if event.key == pygame.K_s and mov.player1.alive():
						mov.player1.fire()
					if event.key == pygame.K_e:
						mov.player1.lunge(gd.lunge_str)
					if event.key == pygame.K_q and mov.player1.alive():
						mov.player1.active_defence()

					if event.key == pygame.K_1:
						mov.player1.active_slot = 0
					if event.key == pygame.K_2:
						mov.player1.active_slot = 1
					if event.key == pygame.K_3:
						mov.player1.active_slot = 2

			if event.type == pygame.KEYUP:
				if event.key == pygame.K_a:
					mov.player1.moving_left = False
				if event.key == pygame.K_d:
					mov.player1.moving_right = False

		if ticking_tool % 12 == 0:
			gd.bot_tick += 1
			bot.move_bot()

		if mov.rogue_display_timer == 0:
			if open_shop_after_event:
				open_shop_after_event = False
				if mov.player1.alive() and mov.player2.alive():
					gd.page = "shop"
			if ticking_tool%60==0:
				s_time_round+=1
				total_time+=1
			if s_time_round == 10 * gd.timexm:
				gd.page = "shop"
				mov.rogueEvents(mov.player1, mov.player2)
				s_time_round=0
			mov.player1.update(mov.gravity, mov.game_map.walls)
			mov.player2.update(mov.gravity, mov.game_map.walls)
			mov.update_bullets()
		gd.timexm = 1

		Screen1.fill((100,0,0))
		mov.game_map.update_camera([mov.player1, mov.player2], gd.x_size, gd.y_size)
		mov.game_map.draw(Screen1)
		mov.game_map.draw_group(Screen1, mov.sprites_list1)
		mov.game_map.draw_group(Screen1, mov.Bullet_list)
		part.blit_all_particles((mov.game_map.cam_x, mov.game_map.cam_y))
		if mov.rogue_display_timer > 0 and mov.active_rogue_img is not None:
			if mov.rogue_y < gd.y_size * 0.45:
				mov.rogue_y += 1.8
			img_rect = mov.active_rogue_img.get_rect(center=(gd.x_size / 2, int(mov.rogue_y)))
			Screen1.blit(mov.active_rogue_img, img_rect)
			mov.rogue_display_timer -= 1

		ui.make_event_display(s_time_round, (gd.x_size / 2) - 67, event= gd.rogue)
		ui.make_shop_display(total_time, (gd.x_size / 2) - 58, gd.y_size - 30)
		
		ui.make_hud(15, 15, False, mov.player1.hp -1, mov.player1.hearts, mov.player1.rings, mov.player1.money, mov.player1.inv, mov.player1.active_slot)
		ui.make_hud(gd.x_size - 215, 15, True, mov.player2.hp -1, mov.player2.hearts, mov.player2.rings, mov.player2.money, mov.player2.inv, mov.player2.active_slot)
		blit_if_players_down()
		
	if gd.page == "settings":
		gd.buttons = [ui.button_maker(x_cord= gd.x_size/2 - 90, y_cord= gd.y_size - 100, x_size= 180, y_size= 60, texture= 0, set_page_to= "title"),
		              ui.button_maker(x_cord= gd.x_size/4, y_cord= gd.y_size/2, x_size= 21, y_size= 21, texture= 8, set_page_to= "_red", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4 + 27, y_cord= gd.y_size/2, x_size= 21, y_size= 21, texture= 9, set_page_to= "_orange", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4 + 54, y_cord= gd.y_size/2, x_size= 21, y_size= 21, texture= 10, set_page_to= "_yellow", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4, y_cord= gd.y_size/2 + 27, x_size= 21, y_size= 21, texture= 11, set_page_to= "_green", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4 + 27, y_cord= gd.y_size/2 + 27, x_size= 21, y_size= 21, texture= 12, set_page_to= "_blue", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4 + 54, y_cord= gd.y_size/2 + 27, x_size= 21, y_size= 21, texture= 13, set_page_to= "_purple", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4, y_cord= gd.y_size/2 + 54, x_size= 21, y_size= 21, texture= 14, set_page_to= "_cyan", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4 + 27, y_cord= gd.y_size/2 + 54, x_size= 21, y_size= 21, texture= 15, set_page_to= "_pink", button_output_type= "skin_change1"),
		              ui.button_maker(x_cord= gd.x_size/4 + 54, y_cord= gd.y_size/2 + 54, x_size= 21, y_size= 21, texture= 16, set_page_to= "_grey", button_output_type= "skin_change1"),
		              
		              ui.button_maker(x_cord= gd.x_size/4 * 3 - 54, y_cord= gd.y_size/2, x_size= 21, y_size= 21, texture= 8, set_page_to= "_red", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3 - 27, y_cord= gd.y_size/2, x_size= 21, y_size= 21, texture= 9, set_page_to= "_orange", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3, y_cord= gd.y_size/2, x_size= 21, y_size= 21, texture= 10, set_page_to= "_yellow", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3 - 54, y_cord= gd.y_size/2 + 27, x_size= 21, y_size= 21, texture= 11, set_page_to= "_green", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3 - 27, y_cord= gd.y_size/2 + 27, x_size= 21, y_size= 21, texture= 12, set_page_to= "_blue", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3, y_cord= gd.y_size/2 + 27, x_size= 21, y_size= 21, texture= 13, set_page_to= "_purple", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3 - 54, y_cord= gd.y_size/2 + 54, x_size= 21, y_size= 21, texture= 14, set_page_to= "_cyan", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3 - 27, y_cord= gd.y_size/2 + 54, x_size= 21, y_size= 21, texture= 15, set_page_to= "_pink", button_output_type= "skin_change2"),
		              ui.button_maker(x_cord= gd.x_size/4 * 3, y_cord= gd.y_size/2 + 54, x_size= 21, y_size= 21, texture= 16, set_page_to= "_grey", button_output_type= "skin_change2")]
		
		
		for event in pygame.event.get():
			general_events(event)
			if event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					if gd.x_size / 2 - 90 < event.pos[0] < gd.x_size / 2 - 90 + 180 and 200 + 15 > event.pos[1] > 200 - 15:
						mouse_down = True
						print("button down")

			if event.type == pygame.MOUSEBUTTONUP:
				if event.button == 1:
					mouse_down = False

			if mouse_down:
				mouse_position = event.pos
		
		Screen1.fill(color3)

		speed_mult_label = pygame.font.SysFont("arial", 20)
		Screen1.blit(speed_mult_label.render(f"Game Speed: {round(gd.speed_mult, 3)}", True, (0, 0, 0)), (gd.x_size / 2 - 90, gd.y_size / 2 - 30))

		# displays the slider and updates the output
		gd.save_data["speed_mult"] = 1 + (ui.make_slider(gd.x_size / 2 - 90, gd.y_size / 2, length= 180, position= mouse_position[0]))
		gd.speed_mult = gd.save_data["speed_mult"]

		Screen1.blit(mov.player1.frames["walk"][animation_tick%5], (gd.x_size/4 + 27, gd.y_size/2 - 100))
		Screen1.blit(mov.player2.frames["walk"][animation_tick%5], (gd.x_size/4 * 3 - 27, gd.y_size/2 - 100))
		mov.game_map.update_camera([mov.player1, mov.player2], gd.x_size, gd.y_size)

	if gd.page == "pause":
		mov.player1.moving_left= False
		mov.player2.moving_left= False
		mov.player1.moving_right= False
		mov.player2.moving_right= False
		gd.buttons = [ui.button_maker(x_cord= 100, y_cord= 100, x_size= gd.x_size - 200, y_size= gd.y_size - 200, texture= 3, button_output_type= ""), 
			  ui.button_maker(x_cord= gd.x_size/2 - 220, y_cord= gd.y_size/2, x_size= 180, y_size= 60, texture= 0, set_page_to= "battle"+ gd.current_match),
		      ui.button_maker(x_cord= gd.x_size/2 + 40, y_cord= gd.y_size/2, x_size= 180, y_size= 60, texture= 1, set_page_to= "title")]
		for event in pygame.event.get():
			general_events(event)
			if event.type == pygame.QUIT:
				gd.Game_active = False

	if gd.page == "shop":
		shop.shop_main(Screen1)

	for x in range(len(gd.buttons)):
		ui.flet_button(gd.buttons[x].x_cord, gd.buttons[x].y_cord, gd.buttons[x].x_size, gd.buttons[x].y_size, gd.buttons[x].texture_no)

	#checks if the player has logged onto the game and played anything
	if gd.page != "title" and gd.save_data["has_opened_game"] == False:
		gd.save_data["has_opened_game"] = True

	pygame.display.update()
	pygame.Clock().tick(60)
	ticking_tool += 1
	if ticking_tool % 5 == 0:
		animation_tick += 1

	pygame.display.set_icon(ui.scr_single[animation_tick%8])