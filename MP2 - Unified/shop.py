import pygame
import test as mov
import random
import global_data as gd

class shop_button:
	def __init__(self, x: int, y: int, width: int, height: int, weapon_name: str, weapon_obj):
		self.rect = pygame.Rect(x,y,width,height)
		self.wName= weapon_name
		self.weapon=weapon_obj
		self.purchased = False
		self.font = pygame.font.SysFont("arial", 16)
	def afford(self,target_player):
		if self.weapon.currency_type == "rings":
			if target_player.rings >= self.weapon.cost:
				return True
		elif self.weapon.currency_type == "money":
			if target_player.money >= self.weapon.cost:
				return True
		return False
	def place_button(self, surface: pygame.Surface, target_player):
		mouse_pos = pygame.mouse.get_pos()
		if self.purchased==True:
			bg_color = (80, 80, 80)
		elif self.rect.collidepoint(mouse_pos):
			bg_color = (50, 120, 220)
		elif not self.can_afford(target_player):
			bg_color = (180, 50, 50)
		else:
			bg_color = (50, 160, 80)
		pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
		pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=6)

		# Draw weapon name and price text
		name_surf = self.font.render(str(self.weapon_name), True, (255, 255, 255))
		cost_text = "OWNED" if self.purchased else f"{self.weapon.cost} {self.weapon.currency_type}"
		cost_surf = self.font.render(cost_text, True, (240, 230, 140))

		surface.blit(name_surf, (self.rect.x + 8, self.rect.y + 15))
		surface.blit(cost_surf, (self.rect.x + 8, self.rect.y + 45))
	def click_handler(self, pos, target_player):
		if self.purchased or not self.rect.collidepoint(pos) or not self.can_afford(target_player):
			return False
		if self.weapon.currency_type == "rings":
			target_player.rings -= self.weapon.cost
		elif self.weapon.currency_type == "money":
			target_player.money -= self.weapon.cost
		target_player.equipped_weapon = self.weapon_name
		if self.weapon_name not in target_player.inv:
			target_player.inv.append(self.weapon_name)
		self.purchased = True
		return True
daShopButton=[]
def generate_shop(count=10):
	global daShopButton
	daShopButton.clear()
	availible=list(mov.weapons_database.keys())
	chouse = [random.randint(0, len(availible) - 1) for x in range(count)]
	for x,xid in enumerate(chouse):
		key = availible[xid]
		col = x % 5
		row = x // 5
		x_pos = 35 + (col * 150)
		y_pos = 70 + (row * 105)
		btn = shop_button(x_pos, y_pos, 140, 90, key, mov.weapons_database[key])
		daShopButton.append(btn)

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


def shop_main(surface: pygame.Surface):
    if not daShopButton:
        generate_shop(10)
    gd.buttons = [mov.ui.button_maker(x_cord=100,y_cord=300,x_size=120,y_size=60,texture=0,set_page_to="battle" + str(gd.current_match))]
    for event in pygame.event.get():
        general_events(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for btn in daShopButton:
                btn.handle_click(event.pos, mov.player1)

            for b in gd.buttons:
                if (b.x_cord < event.pos[0] < b.x_cord_max) and (b.y_cord < event.pos[1] < b.y_cord_max):
                    if b.button_output_type == "set_page":
                        daShopButton.clear()

    surface = pygame.display.get_surface()
    surface.fill((25, 30, 40))
	
    for btn in daShopButton:
        btn.draw(surface, mov.player1)