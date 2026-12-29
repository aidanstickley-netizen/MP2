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
player_ready = {1: False, 2: False}
def LOOOOOOOOOOOAAAAAAAAAAAARRRRRRRRRRR(surface, text, font, colour, rect):
	words = text.split(' ')
	lines = []
	current_line = ""
	for word in words:
		test_line = f"{current_line} {word}".strip()
		if font.size(test_line)[0] <= rect.width:
			current_line = test_line
		else:
			lines.append(current_line)
			current_line = word
	if current_line:
		lines.append(current_line)
	y_offset = rect.y
	for line in lines:
		if y_offset + font.get_height() > rect.bottom:
			break
		line_surf = font.render(line, True, colour)
		surface.blit(line_surf, (rect.x, y_offset))
		y_offset += font.get_height() + 4
def bot_auto_shop():
    bot_player = mov.player2
    affordable = [b for b in gd.daShopButton if not b.purchased[2] and b.afford(bot_player)]
    random.shuffle(affordable)

    for btn in affordable:
        if not btn.afford(bot_player):
            continue
        if btn.is_defence:
            # Buy if bot has no defense or this one blocks more
            if bot_player.ed is None or btn.weapon.block_amount > bot_player.ed.block_amount:
                if btn.weapon.currency_type == "rings":
                    bot_player.rings -= btn.weapon.cost
                else:
                    bot_player.money -= btn.weapon.cost
                bot_player.ed = btn.weapon
                bot_player.da = False
                bot_player.dt = 0
                bot_player.dct = 0
                btn.purchased[2] = True
        else:
            # Replace "bare fists" (id 36) or "blank" (id 39) first, otherwise weakest weapon
            if btn.weapon.num_id in bot_player.inv:
                continue
            target_slot = None
            for i, w_id in enumerate(bot_player.inv):
                if w_id in (36, 39):
                    target_slot = i
                    break
            if target_slot is None:
                # Find lowest damage slot
                weakest_slot = min(range(3), key=lambda i: mov.weapons_database[bot_player.inv[i]].damage)
                if btn.weapon.damage > mov.weapons_database[bot_player.inv[weakest_slot]].damage:
                    target_slot = weakest_slot

            if target_slot is not None:
                if btn.weapon.currency_type == "rings":
                    bot_player.rings -= btn.weapon.cost
                else:
                    bot_player.money -= btn.weapon.cost
                bot_player.inv[target_slot] = btn.weapon.num_id
                bot_player.active_slot = target_slot
                btn.purchased[2] = True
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
	def placeer_maker_button(self, surface: pygame.Surface,player_num: int, inv_choice: dict):
		mouse_pos = pygame.mouse.get_pos()
		if self.rect.collidepoint(mouse_pos):
			bg_color = (50, 120, 220)
		else:
			bg_color = (50, 160, 80) if inv_choice[player_num] == self.slot_index else (50, 10, 80)
		pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
		name_surf = self.font.render(str(self.name), True, (255, 255, 255))
		surface.blit(name_surf, (self.rect.x + 22, self.rect.y + 13))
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
def draw_inspection_panel(surface: pygame.Surface, hovered_item, panel_rect: pygame.Rect):
    pygame.draw.rect(surface, (35, 42, 56), panel_rect, border_radius=8)
    pygame.draw.rect(surface, (110, 130, 165), panel_rect, 2, border_radius=8)

    title_font = pygame.font.SysFont("arial", 18, bold=True)
    stat_font = pygame.font.SysFont("arial", 15)
    lore_font = pygame.font.SysFont("arial", 15, italic=True)

    if hovered_item is None:
        hint = stat_font.render("Hover over any item above to view stats, image, or lore.", True, (170, 180, 195))
        surface.blit(hint, (panel_rect.centerx - hint.get_width() // 2, panel_rect.centery - hint.get_height() // 2))
        return

    is_defence = isinstance(hovered_item, mov.DefenceOption)

    if not is_defence:
        # Left side: Weapon Image Box
        img_box = pygame.Rect(panel_rect.x + 15, panel_rect.y + 15, 95, 95)
        pygame.draw.rect(surface, (22, 26, 36), img_box, border_radius=6)
        pygame.draw.rect(surface, (80, 95, 120), img_box, 1, border_radius=6)

        if getattr(hovered_item, "image", None):
            scaled_img = pygame.transform.smoothscale(hovered_item.image, (75, 75))
            surface.blit(scaled_img, (img_box.x + 10, img_box.y + 10))

        # Right side: Weapon Stats
        text_x = img_box.right + 20
        title_surf = title_font.render(f"{hovered_item.name}  (Weapon)", True, (120, 230, 150))
        surface.blit(title_surf, (text_x, panel_rect.y + 14))

        range_type = "Melee" if hovered_item.melee else "Ranged"
        aoe_text = "Yes" if hovered_item.aoe else "No"
        crit_pct = int(round(hovered_item.crit_chance * 100))
		
        eff = mov.effects.get(hovered_item.hit_effect, {"name": "none", "damage_per_tick": 0, "duration": 0})
        if hovered_item.hit_effect == 1 or eff["duration"] == 0:
            effect_text = "None"
        elif eff["damage_per_tick"] > 0:
            effect_text = f"{eff['name'].capitalize()} ({eff['damage_per_tick']} dmg/tick, {eff['duration']}s)"
        else:
            effect_text = f"{eff['name'].capitalize()} ({eff['duration']}s)"

        row1 = f"Damage: {hovered_item.damage}   |   Cooldown: {hovered_item.cooldown}   |   Crit Chance: {crit_pct}%"
        row2 = f"Range: {range_type}   |   AoE: {aoe_text}   |   Hit Effect: {effect_text}"

        surface.blit(stat_font.render(row1, True, (235, 240, 245)), (text_x, panel_rect.y + 48))
        surface.blit(stat_font.render(row2, True, (200, 210, 225)), (text_x, panel_rect.y + 78))

    else:
        # Defence Stats + Lore
        text_x = panel_rect.x + 20
        title_surf = title_font.render(f"{hovered_item.name}  (Defense)", True, (110, 195, 255))
        surface.blit(title_surf, (text_x, panel_rect.y + 12))

        dodge_pct = int(round(hovered_item.dodge_chance * 100))
        aoe_shield = "Yes" if hovered_item.is_aoe_shield else "50% Block"

        stats_line = (
            f"Block: {hovered_item.block_amount}   |   Duration: {hovered_item.duration}   |   "
            f"Cooldown: {hovered_item.cooldown}   |   Dodge: {dodge_pct}%   |   AoE Shield: {aoe_shield}"
        )
        surface.blit(stat_font.render(stats_line, True, (235, 240, 245)), (text_x, panel_rect.y + 42))

        lore_rect = pygame.Rect(text_x, panel_rect.y + 70, panel_rect.width - 40, 50)
        LOOOOOOOOOOOAAAAAAAAAAAARRRRRRRRRRR(surface, f'"{hovered_item.description}"', lore_font, (240, 225, 160), lore_rect)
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
    for i in range(3)
]
switch_player_rect = pygame.Rect(380, 300, 160, 45)
def shop_main(surface: pygame.Surface):
    global active_shopper, player_ready

    if gd.current_match == "vbot":
        active_shopper = 1

    target_player = mov.player1 if active_shopper == 1 else mov.player2

    if not gd.daShopButton:
        generate_shop(10)

    surface = pygame.display.get_surface()
    win_w, win_h = surface.get_size()

    # Scale UI down smoothly when the window is at minimum size
    scale_x = min(1.0, (win_w - 20) / 820)
    scale_y = min(1.0, (win_h - 20) / 400)
    scale = max(0.65, min(scale_x, scale_y))

    total_ui_width = int(740 * scale)
    total_ui_height = int(450 * scale)
    start_x = max(10, (win_w - total_ui_width) // 2)
    start_y = max(8, (win_h - total_ui_height) // 2)

    # 1. Center & Scale the 5x2 Shop Grid
    btn_w = int(140 * scale)
    btn_h = int(80 * scale)
    col_step = int(150 * scale)
    row_step = int(88 * scale)
    grid_top = start_y + int(36 * scale)

    for idx, btn in enumerate(gd.daShopButton):
        col = idx % 5
        row = idx // 5
        btn.rect.width = btn_w
        btn.rect.height = btn_h
        btn.rect.x = start_x + (col * col_step)
        btn.rect.y = grid_top + (row * row_step)

    # 2. Center & Scale the Inspection Panel
    panel_top = grid_top + (2 * row_step) + int(6 * scale)
    panel_h = int(115 * scale)
    panel_rect = pygame.Rect(start_x, panel_top, total_ui_width, panel_h)

    # 3. Center & Clamp Bottom Controls (Slots, Switch, Exit/Battle)
    btn_row_h = max(32, int(42 * scale))
    controls_y = min(win_h - btn_row_h - 8, panel_rect.bottom + int(10 * scale))

    slot_w = max(72, int(100 * scale))
    slot_gap = slot_w + int(8 * scale)
    for i, s_btn in enumerate(slot_buttons):
        s_btn.rect.width = slot_w
        s_btn.rect.height = btn_row_h
        s_btn.rect.x = start_x + (i * slot_gap)
        s_btn.rect.y = controls_y

    ready_w = max(95, int(120 * scale))
    ready_rect = pygame.Rect(start_x + total_ui_width - ready_w, controls_y, ready_w, btn_row_h)


    switch_w = max(125, int(160 * scale))
    switch_player_rect.width = switch_w
    switch_player_rect.height = btn_row_h
    switch_player_rect.x = ready_rect.x - switch_w - int(10 * scale)
    switch_player_rect.y = controls_y

    gd.buttons = []

    # Event Handling
    for event in pygame.event.get():
        general_events(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if gd.current_match == "1v1" and switch_player_rect.collidepoint(event.pos):
                active_shopper = 2 if active_shopper == 1 else 1
                target_player = mov.player1 if active_shopper == 1 else mov.player2

            # Buying or changing slots un-readies the current player so they can review
            for btn in gd.daShopButton:
                if btn.click_handler(event.pos, target_player, active_shopper):
                    player_ready[active_shopper] = False

            for s_btn in slot_buttons:
                if s_btn.click_me(event.pos, target_player, active_shopper):
                    player_ready[active_shopper] = False

            # Consent / Ready Button Click
            if ready_rect.collidepoint(event.pos):
                if gd.current_match == "1v1":
                    player_ready[active_shopper] = not player_ready[active_shopper]
                    # Auto-switch to the other player if they haven't consented yet
                    other_player = 2 if active_shopper == 1 else 1
                    if player_ready[active_shopper] and not player_ready[other_player]:
                        active_shopper = other_player
                    # Start battle once BOTH players have consented
                    elif player_ready[1] and player_ready[2]:
                        gd.daShopButton.clear()
                        active_shopper = 1
                        player_ready = {1: False, 2: False}
                        gd.page = "battle" + str(gd.current_match)
                else:
                    bot_auto_shop()
                    gd.daShopButton.clear()
                    active_shopper = 1
                    player_ready = {1: False, 2: False}
                    gd.page = "battle" + str(gd.current_match)

    # Rendering
    surface.fill((25, 30, 40))

    header_font = pygame.font.SysFont("arial", max(15, int(20 * scale)), bold=True)
    header_text = (
        f"Player {active_shopper} Shopping  |  "
        f"Money: {target_player.money}  |  Rings: {target_player.rings}"
    )
    surface.blit(header_font.render(header_text, True, (255, 255, 255)), (start_x, start_y))

    mouse_pos = pygame.mouse.get_pos()
    hovered_item = None

    for btn in gd.daShopButton:
        btn.place_button(surface, target_player, active_shopper)
        if btn.rect.collidepoint(mouse_pos):
            hovered_item = btn.weapon

    draw_inspection_panel(surface, hovered_item, panel_rect)

    for s_btn in slot_buttons:
        s_btn.placeer_maker_button(surface, active_shopper, inv_choice)

    if gd.current_match == "1v1":
        btn_font = pygame.font.SysFont("arial", max(13, int(16 * scale)), bold=True)
        pygame.draw.rect(surface, (200, 120, 40), switch_player_rect, border_radius=6)
        pygame.draw.rect(surface, (255, 255, 255), switch_player_rect, 2, border_radius=6)
        switch_label = btn_font.render(f"Switch to P{2 if active_shopper == 1 else 1}", True, (255, 255, 255))
        surface.blit(
            switch_label,
            (
                switch_player_rect.centerx - switch_label.get_width() // 2,
                switch_player_rect.centery - switch_label.get_height() // 2,
            ),
        )
    btn_font = pygame.font.SysFont("arial", max(13, int(16 * scale)), bold=True)
    is_ready = player_ready[active_shopper] if gd.current_match == "1v1" else False
    ready_color = (45, 175, 85) if is_ready else (65, 110, 210)
    ready_text = f"P{active_shopper} Ready!" if is_ready else (f"P{active_shopper} Ready?" if gd.current_match == "1v1" else "Battle!")

    pygame.draw.rect(surface, ready_color, ready_rect, border_radius=6)
    pygame.draw.rect(surface, (255, 255, 255), ready_rect, 2, border_radius=6)
    ready_surf = btn_font.render(ready_text, True, (255, 255, 255))
    surface.blit(
        ready_surf,
        (
            ready_rect.centerx - ready_surf.get_width() // 2,
            ready_rect.centery - ready_surf.get_height() // 2,
        ),
    )
