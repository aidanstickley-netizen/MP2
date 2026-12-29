import pygame
import random
import global_data as gd

# frame rate is 60/s
# animation frame rate is 12/s

mouse_pos = [0, 0]
mouse_tool = False
sliders = []

pygame.init()
Screen1 = pygame.display.set_mode((800, 400), pygame.RESIZABLE)
color = (100, 100, 255)
Screen1.fill(color)


def merge_lists(parent, child):
	for x in range(len(child)):
		parent.append(child[x])
	return parent


def gather_frames(to_be_cut, x_size, y_size, mult, frame_count, row_count=0, mirroring=False):
	Animation_object = spriteSheet(mirror_image(to_be_cut, mirroring))
	return [Animation_object.get_frame(i, x_size, y_size, mult, row=row_count) for i in range(frame_count)]


def wobble(original_value=0, active=True, return_bol=False, spread=3):
	if return_bol:
		return random.randint(-spread, spread)
	else:
		if active:
			return original_value + random.randint(-spread, spread)
		else:
			return original_value


def mirror_image(object, check=True):
	if check:
		object = pygame.transform.flip(object, -1, 0)
	return object


class spriteSheet():
	def __init__(self, image):
		self.sheet = image

	def get_frame(self, frame, width, height, scale=1, row=0):
		individual_img = pygame.Surface((width, height), pygame.SRCALPHA).convert_alpha()
		individual_img.blit(self.sheet, (0, 0), ((frame * width), (row * height), width, height))
		individual_img = pygame.transform.scale(individual_img, (width * scale, height * scale)).convert_alpha()
		return individual_img


class button_maker():
	def __init__(
		self,
		x_cord: int,
		y_cord: int,
		x_size: int = 60,
		y_size: int = 60,
		texture: int = 0,
		set_page_to: str = "",
		button_output_type: str = "set_page",
	):
		self.x_cord = x_cord
		self.y_cord = y_cord
		self.x_cord_max = x_cord + x_size
		self.y_cord_max = y_cord + y_size
		self.x_size = x_size
		self.y_size = y_size
		self.page_output = set_page_to
		self.texture_no = texture
		self.button_output_type = button_output_type


# ==========================================
# LOAD GRAPHICS & SPRITESHEETS
# ==========================================
logo = pygame.image.load("graphics/Its da sign.png")
scr_sprite_sheet = pygame.image.load("graphics/scr_rotate.png").convert_alpha()
bar_sprite_sheet = pygame.image.load("graphics/hud/hit_bar.png").convert_alpha()
hearts_sprite_sheet = pygame.image.load("graphics/hud/hearts.png").convert_alpha()

event_sprite_sheet = pygame.image.load("graphics/hud/current_event_sprite_sheet.png").convert_alpha()
current_event = gather_frames(event_sprite_sheet, 16, 16, 3, 14)

down_sprite_sheet = pygame.image.load("graphics/down_indicator.png").convert_alpha()
player_down_event = gather_frames(down_sprite_sheet, 426, 240, 1, 2)

ui_1 = pygame.image.load("graphics/hud/equipped_item_ui.png").convert_alpha()
ui_1 = pygame.transform.scale(ui_1, (66 * 3, 17 * 3))

ui_2 = pygame.image.load("graphics/hud/currency_marker_ui.png").convert_alpha()
ui_2 = pygame.transform.scale(ui_2, (9 * 3, 16 * 3))

ui_3 = pygame.image.load("graphics/hud/current_event_ui.png")
ui_3 = pygame.transform.scale(ui_3, (44 * 3, 30 * 3))

ui_4 = pygame.image.load("graphics/hud/shop_timer_display.png")
ui_4 = pygame.transform.scale(ui_4, (38 * 3, 10 * 3))

scroll_bar_backing = pygame.image.load("graphics/hud/scroll_bar_background.png")

numbers_black = pygame.image.load("graphics/hud/zero_to_nine_num_black.png").convert_alpha()
numbers_white = pygame.image.load("graphics/hud/zero_to_nine_num_white.png").convert_alpha()

character = pygame.image.load("graphics/characters/scr_guy_blue.png").convert_alpha()
equipment = pygame.image.load("graphics/equipment/weapons_icon.png").convert_alpha()

four_buttons = pygame.image.load("graphics/user_interface/four_buttons.png").convert_alpha()
m_menu_buttons = pygame.image.load("graphics/user_interface/main_menu_buttons.png").convert_alpha()
pause_button = pygame.image.load("graphics/user_interface/pause_button.png").convert_alpha()
skin_buttons = pygame.image.load("graphics/user_interface/skin_selector_buttons.png").convert_alpha()

particles_spritsheet = pygame.image.load("graphics/hazard_effects.png").convert_alpha()

scr_single = gather_frames(scr_sprite_sheet, 9, 9, 3, 8)
damage_bar = gather_frames(bar_sprite_sheet, 49, 7, 3, 8)
Frames_heart = gather_frames(hearts_sprite_sheet, 9, 9, 3, 5)

indiviual_button = gather_frames(four_buttons, 20, 20, 3, 4)
indiviual_button = merge_lists(indiviual_button, gather_frames(m_menu_buttons, 60, 20, 3, 3))
indiviual_button = merge_lists(indiviual_button, gather_frames(pause_button, 20, 20, 3, 1))
indiviual_button = merge_lists(indiviual_button, gather_frames(skin_buttons, 7, 7, 3, 9))

number = [
	gather_frames(numbers_black, 3, 7, 3, 11),
	gather_frames(numbers_white, 3, 7, 3, 11),
]

held_equipment = gather_frames(equipment, 13, 13, 3, 75)
held_equipment = gather_frames(pygame.image.load("graphics/equipment/weapons_22+.png"), 13, 13, 3, 50)  # temp
held_equipment[18] = pygame.image.load("graphics/equipment/rpg_texture.png")

particle_textures = [
	gather_frames(particles_spritsheet, 9, 9, 3, 5),
	gather_frames(particles_spritsheet, 9, 9, 3, 5, 1),
]


def get_player_texture(player_spritesheet):
	return {
		"walk": gather_frames(player_spritesheet, 13, 21, 3, 5),
		"idle": gather_frames(player_spritesheet, 13, 21, 3, 5, 1),
		"attack": gather_frames(player_spritesheet, 13, 21, 3, 5, 3),
		"jump": gather_frames(player_spritesheet, 13, 21, 3, 5, 4),
		"damage": gather_frames(player_spritesheet, 13, 21, 3, 5, 5),
	}


def get_player_texture2(player_spritesheet_id: str):
	player_spritesheet = pygame.image.load("graphics/characters/scr_guy" + player_spritesheet_id + ".png")
	return {
		"walk": gather_frames(player_spritesheet, 13, 21, 3, 5),
		"idle": gather_frames(player_spritesheet, 13, 21, 3, 5, 1),
		"attack": gather_frames(player_spritesheet, 13, 21, 3, 5, 3),
		"jump": gather_frames(player_spritesheet, 13, 21, 3, 5, 4),
		"damage": gather_frames(player_spritesheet, 13, 21, 3, 5, 5),
	}


frame_var = 0  # placeholder
heart_level = 0  # placeholder
Game_active = False
particle = []

animation_tick = 0
ticking_tool = 0


# ==========================================
# UI & HUD DRAWING FUNCTIONS
# ==========================================
def flet_button(xcord, ycord, xsize, ysize, value: int = 0):
	button_blit_tool = indiviual_button[value]
	button_blit_tool = pygame.transform.scale(button_blit_tool, (xsize, ysize))
	Screen1.blit(button_blit_tool, (xcord, ycord))


def display_num(value, xpos=0, ypos=0, colour_number=0):
	if value < 0:
		Screen1.blit(number[colour_number][10], (xpos - 12, ypos))
		value2 = str(value * -1)
	else:
		value2 = str(value)
	for x in range(len(value2)):
		try:
			Screen1.blit(number[colour_number][int(value2[x])], (xpos + 12 * x, ypos))
		except Exception:
			Screen1.blit(number[colour_number][0], ((xpos + 12 * x), ypos))


def display_wallet(xcord, ycord, scr_count=0, money_count=0, money_display_move=0):
	Screen1.blit(ui_2, (money_display_move, ycord))
	display_num(scr_count, xcord, ycord)
	display_num(money_count, xcord, ycord + 27)


def make_hud(
	x_cord,
	y_cord,
	mirror,
	bar: int,
	heart: int,
	scr_value=100,
	money_value=30,
	inventory=[0, 0, 0],
	used_item=0,
	defence_obj=None,
	defence_active=False,
	defence_timer=0,
	defence_cd=0,
):
	bar_add_x = x_cord + 12
	number_x_offset = x_cord + 42
	mirror_buff = [0, 30, 60]
	held_equipment_mirror = [6, 66, 126]
	money_display = bar_add_x

	if mirror:
		bar_add_x += 27
		mirror_buff = [120, 90, 60]
		held_equipment_mirror = [153, 93, 33]
		number_x_offset += 81
		money_display += 147

	# Clamp hearts between 0 and 12 so Frames_heart[0..4] never crashes
	heart = max(0, min(heart, 12))
	hearts = [0, 0, 0]
	if heart > 8:
		hearts = [4, 4, heart - 8]
	elif heart > 4:
		hearts = [4, heart - 4, 0]
	else:
		hearts = [heart, 0, 0]

	# Clamp bar between 0 and 7 for damage_bar[0..7]
	if bar > 7:
		print("health gone up to much")
	bar = max(0, min(bar, 7))

	Screen1.blit(mirror_image(ui_1, mirror), (x_cord, y_cord))
	Screen1.blit(mirror_image(damage_bar[bar], mirror), (bar_add_x, y_cord + 54))

	display_wallet(number_x_offset, y_cord + 114, scr_value, money_value, money_display_move=money_display)

	for x in range(3):
		Screen1.blit(mirror_image(Frames_heart[hearts[x]], mirror), ((bar_add_x + mirror_buff[x]), y_cord + 78))

	used_item = max(0, min(used_item, 2))
	Screen1.blit(pygame.transform.scale(indiviual_button[0], (20 * 3, 20 * 3)), ((x_cord + held_equipment_mirror[used_item]) - 12, y_cord - 6))
	for x in range(3):
		item_id = inventory[x] if 0 <= inventory[x] < len(held_equipment) else 0
		Screen1.blit(mirror_image(held_equipment[item_id], mirror), ((x_cord + held_equipment_mirror[x]), y_cord + 6))

	# Shield / Defense bar below wallet (Blue = Active, Orange = Cooldown, Green = Ready)
	if defence_obj is not None:
		shield_x = x_cord + 12 if not mirror else x_cord + 50
		shield_y = y_cord + 168
		bar_w, bar_h = 135, 10
		pygame.draw.rect(Screen1, (30, 35, 45), (shield_x, shield_y, bar_w, bar_h), border_radius=3)

		if defence_active and defence_obj.duration > 0:
			fill_ratio = max(0.0, min(1.0, defence_timer / (defence_obj.duration * 60)))
			pygame.draw.rect(Screen1, (80, 220, 255), (shield_x, shield_y, int(bar_w * fill_ratio), bar_h), border_radius=3)
		elif defence_cd > 0 and defence_obj.cooldown > 0:
			fill_ratio = 1.0 - max(0.0, min(1.0, defence_cd / (defence_obj.cooldown * 60)))
			pygame.draw.rect(Screen1, (180, 100, 50), (shield_x, shield_y, int(bar_w * fill_ratio), bar_h), border_radius=3)
		else:
			pygame.draw.rect(Screen1, (70, 210, 110), (shield_x, shield_y, bar_w, bar_h), border_radius=3)

		pygame.draw.rect(Screen1, (255, 255, 255), (shield_x, shield_y, bar_w, bar_h), 1, border_radius=3)


def make_slider(x_cord: int = 0, y_cord: int = 0, length: int = 90, position: int = 45):
	Screen1.blit(pygame.transform.scale(scroll_bar_backing, (length, 12)), (x_cord, y_cord))
	if position > (x_cord + length):
		position = x_cord + length
	elif position < x_cord:
		position = x_cord
	Screen1.blit(pygame.transform.scale(indiviual_button[16], (7 * 3, 7 * 3)), (position - 3.5, y_cord - 4))
	return (position - x_cord) / length


def make_event_display(time, xpos=333, ypos=9, event=14):
	if event != 15:
		Screen1.blit(ui_3, (xpos, ypos))
		Screen1.blit(current_event[event - 1], (xpos + 42, ypos + 6))
		display_num(time, xpos + 45 + 12 - 2, ypos + 66)


def make_shop_display(time, xpos=342, ypos=370):
	Screen1.blit(ui_4, (xpos, ypos))
	display_num(time, xpos + 51 - 2, ypos + 3)


def remove_empty_lists(to_be_cut: list, area_to_look_at=0):
	doomed_list = []
	for x in range(len(to_be_cut)):
		if to_be_cut[x][area_to_look_at] <= 0:
			doomed_list.append(x)
			print(f"removing item at {x}")
	for x in range(len(doomed_list)):
		to_be_cut.pop(doomed_list[x])
		for y in range(len(doomed_list)):
			doomed_list[y] -= 1


def blit_particles(particles=particle):
	try:
		for x in range(len(particles)):
			size = 0
			if particles[x][2] <= 30:
				size = 1
			particles[x][0] += wobble(return_bol=True, spread=1)
			particles[x][1] += wobble(return_bol=True, spread=1)
			Screen1.blit(particle_textures[size][particles[x][3]], (particles[x][0], particles[x][1]))
	except Exception:
		pass

while Game_active:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			Game_active = False
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_w:
				particle.append([100, 100, 120, random.randint(0, 4)]) # makes the particles
				if frame_var < 7:
					frame_var +=1
				else:
					frame_var = 0
			elif event.key == pygame.K_s:
				if heart_level < 12:
					heart_level +=1
				else:
					heart_level = 0
				print(heart_level)

		if event.type == pygame.MOUSEBUTTONDOWN:
			if event.button == 1:
				if event.pos[0] > 200 and event.pos[0] < 200 + 270 and 200 + 10 > event.pos[1] > 200 - 10:
					mouse_tool = True
				#particle.append([event.pos[0], event.pos[1], 120, random.randint(0, 4)])

		if event.type == pygame.MOUSEBUTTONUP:
			if event.button == 1:
				mouse_tool = False

		if mouse_tool:
			mouse_pos = event.pos
	Screen1.fill(color)

	print(make_slider(200, 200, length= 270, position= mouse_pos[0]))

	#Screen1.blit(scr_single[animation_tick % 8], (200,200))

	make_event_display(-42)
	make_shop_display(-42)

	display_num(ticking_tool, 500, 300, 1)

	make_hud(15, 15, False, frame_var, heart_level, frame_var, heart_level)
	make_hud(585, 15, True, 5, 7)
	display_num(-1, 600, 300, 1)

	blit_particles(particle)
	
	pygame.display.update()
	pygame.Clock().tick(60)
	ticking_tool += 1
	if ticking_tool % 5 == 0:
		animation_tick += 1
	gd.calc_strech()