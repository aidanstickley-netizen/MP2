import pygame
import test as mov
import random
import global_data as gd

#things needed:
# place to display equipment info
# list of items a player can buy (for the bot)
# second player functionality
# slot selection
# make the shop buttons move when the screen is resized
#btw i did cut some stuff from here, it should still work, right?
inv_choice = {1: 0, 2: 0}
active_shopper = 1
class shop_button:
	def __init__(self, x: int, y: int, width: int, height: int, item_obj):
		self.rect = pygame.Rect(x,y,width,height)
		self.weapon= item_obj
		self.is_defence = isinstance(item_obj, mov.DefenceOption)
		self.wName= self.weapon.name# Track purchases separately per player
		self.purchased = {1: False, 2: False}
		self.font = pygame.font.SysFont("arial", 16)

	def afford(self,target_player):
		if self.weapon.currency_type == "rings":
			if target_player.rings >= self.weapon.cost:
				return True
		elif self.weapon.currency_type == "money":
			if target_player.money >= self.weapon.cost:
				return True
		return False
	
	def place_button(self, surface: pygame.Surface, target_player, player_num: int):
		mouse_pos = pygame.mouse.get_pos()
		is_purchased = self.purchased[player_num]
		if is_purchased==True:
			bg_color = (80, 80, 80)
		elif self.rect.collidepoint(mouse_pos):
			bg_color = (50, 120, 220)
		elif not self.afford(target_player):
			bg_color = (180, 50, 50)
		else:
			bg_color = (50, 120, 180) if self.is_defence else (50, 160, 80)

		pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
		pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=6)

		# Draw weapon name and price text
		label = f"[DEF] {self.wName}" if self.is_defence else str(self.wName)
		name_surf = self.font.render(str(label), True, (255, 255, 255))
		cost_text = "OWNED" if is_purchased else f"{self.weapon.cost} {self.weapon.currency_type}"
		cost_surf = self.font.render(cost_text, True, (240, 230, 140))

		surface.blit(name_surf, (self.rect.x + 8, self.rect.y + 15))
		surface.blit(cost_surf, (self.rect.x + 8, self.rect.y + 45))

	def click_handler(self, pos, target_player, player_num: int):
		if self.purchased[player_num] or not self.rect.collidepoint(pos) or not self.afford(target_player):
			return False
		if self.weapon.currency_type == "rings":
			target_player.rings -= self.weapon.cost
		elif self.weapon.currency_type == "money":
			target_player.money -= self.weapon.cost
		target_player.equipped_weapon = self.wName
		if self.is_defence:
			target_player.ed = self.weapon
			target_player.da = False
			target_player.dt = 0
			target_player.dct = 0
		else:
			if self.weapon.num_id not in target_player.inv:
				target_player.inv[inv_choice[player_num]] = self.weapon.num_id
				target_player.active_slot = inv_choice[player_num]
			target_player.equipped_weapon = self.wName
		self.purchased[player_num] = True
		return True
class button_maker():
	def __init__(self, x: int, y: int, width: int, height: int, text: str, slot: int):
		self.rect = pygame.Rect(x,y,width,height)
		self.name = text
		self.slot_index = slot
		self.font = pygame.font.SysFont("arial", 16)
	def placeer_maker_button(self, surface: pygame.Surface,player_num: int):
		mouse_pos = pygame.mouse.get_pos()
		if self.rect.collidepoint(mouse_pos):
			bg_color = (50, 120, 220)
		else:
			bg_color = (50, 160, 80) if inv_choice[player_num] == self.slot_index else (50, 10, 80)
		pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
		name_surf = self.font.render(str(self.name), True, (255, 255, 255))
		surface.blit(name_surf, (self.rect.x + 8, self.rect.y + 15))
	def click_me(self, pos, target_player, player_num: int):
		global inv_choice
		if self.rect.collidepoint(pos):
			inv_choice[player_num] = self.slot_index
			target_player.active_slot = self.slot_index
			target_player.equipped_weapon = mov.weapons_database[target_player.inv[self.slot_index]].name
			return True
		return False
def generate_shop(count = 10):
	gd.daShopButton.clear()
	availible = mov.weapons_database
	chosen_weapons = random.choices(mov.weapons_database, k=7)
	chosen_defences = random.choices(mov.defence_database, k=3)
	shop_items = chosen_weapons + chosen_defences
	random.shuffle(shop_items)
	for x, item in enumerate(shop_items):
		col = x % 5
		row = x // 5
		x_pos = 35 + (col * 150)
		y_pos = 70 + (row * 105)
		btn = shop_button(x_pos, y_pos, 140, 90, item)
		gd.daShopButton.append(btn)
	
def general_events(event):
	if event.type == pygame.WINDOWRESIZED or random.randint(1, 120) == 1:
		gd.calc_strech()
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
slot_buttons = [
    button_maker(35 + (i * 110), 400, 100, 50, f"Slot {i + 1}", i)
    for i in range(2)
]
switch_player_rect = pygame.Rect(380, 300, 160, 45)

def shop_main(surface: pygame.Surface):
    global active_shopper

    # Force Player 1 if fighting against a bot
    if gd.current_match == "vbot":
        active_shopper = 1

    target_player = mov.player1 if active_shopper == 1 else mov.player2

    if not gd.daShopButton:
        generate_shop(10)

    gd.buttons = [
        mov.ui.button_maker(
            x_cord=560,
            y_cord=300,
            x_size=120,
            y_size=45,
            texture=0,
            set_page_to="battle" + str(gd.current_match),
        )
    ]

    for event in pygame.event.get():
        general_events(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Toggle player in 1v1 mode
            if gd.current_match == "1v1" and switch_player_rect.collidepoint(event.pos):
                active_shopper = 2 if active_shopper == 1 else 1
                target_player = mov.player1 if active_shopper == 1 else mov.player2

            for btn in gd.daShopButton:
                btn.click_handler(event.pos, target_player, active_shopper)

            for s_btn in slot_buttons:
                s_btn.click_me(event.pos, target_player, active_shopper)

            for b in gd.buttons:
                if (b.x_cord < event.pos[0] < b.x_cord_max) and (b.y_cord < event.pos[1] < b.y_cord_max):
                    if b.button_output_type == "set_page":
                        gd.daShopButton.clear()
                        active_shopper = 1

    surface = pygame.display.get_surface()
    surface.fill((25, 30, 40))

    # Header showing active shopper and their currency
    header_font = pygame.font.SysFont("arial", 20, bold=True)
    header_text = (
        f"Player {active_shopper} Shopping  |  "
        f"Money: {target_player.money}  |  Rings: {target_player.rings}"
    )
    surface.blit(header_font.render(header_text, True, (255, 255, 255)), (35, 25))

    for btn in gd.daShopButton:
        btn.place_button(surface, target_player, active_shopper)

    for s_btn in slot_buttons:
        s_btn.placeer_maker_button(surface, active_shopper)

    # Draw Player Switch button only in 1v1
    if gd.current_match == "1v1":
        btn_font = pygame.font.SysFont("arial", 16, bold=True)
        pygame.draw.rect(surface, (200, 120, 40), switch_player_rect, border_radius=6)
        pygame.draw.rect(surface, (255, 255, 255), switch_player_rect, 2, border_radius=6)
        switch_label = btn_font.render(f"Switch to P{2 if active_shopper == 1 else 1}", True, (255, 255, 255))
        surface.blit(switch_label, (switch_player_rect.x + 25, switch_player_rect.y + 13))