import test as mov
import global_data as gd
import random
import pygame
#114 pixels for the dash



#if event.key == pygame.K_i and mov.player2.on_ground:
	#mov.player2.velocity.y = -15
	#mov.player2.on_ground = False
#if event.key == pygame.K_j:
#	mov.player2.moving_left = True
#if event.key == pygame.K_l:
#	mov.player2.moving_right = True
#if event.key == pygame.K_k and mov.player2.alive():


#				if event.key == pygame.K_j:
			#		mov.player2.moving_left = False
			#	if event.key == pygame.K_l:
			#		mov.player2.moving_right = False

movment={
	"decision_timer": 0,
    "committed_dir": 0,  # -1 for left, 1 for right, 0 for stop
    "stuck_timer": 0,
    "last_x": 0,
    "escape_dir": 0,
    "escape_timer": 0,
}

def fire_bullet():
	mov.player2.fire()

def trigger_lunge(num):
	if mov.player2.dash_timer <= 0:
		mov.player2.lunge(gd.lunge_str * num)

def trigger_defence():
    if mov.player2.ed and mov.player2.dct <= 0 and not mov.player2.da:
        mov.player2.active_defence()

def trigger_jump():
	if mov.player2.on_ground:
		mov.player2.velocity.y = -15
		mov.player2.on_ground = False

def change_held_item(slot: int = 1):
	if slot == 1:
		print('bot player 2 slot set to 1')
	if slot == 2:
		print('bot player 2 slot set to 2')
	if slot == 3:
		print('bot player 2 slot set to 3')

def move_left():
	mov.player2.moving_left = True
	mov.player2.moving_right = False

def move_right():
	mov.player2.moving_right = True
	mov.player2.moving_left = False

def check_incoming_threats():
    for bullet in mov.Bullet_list:
        if bullet.owner != mov.player2:
            dist = abs(bullet.rect.centerx - mov.player2.rect.centerx)
            vertical_dist = abs(bullet.rect.centery - mov.player2.rect.centery)
            heading_toward = (bullet.direction > 0 and bullet.rect.centerx < mov.player2.rect.centerx) or \
                             (bullet.direction < 0 and bullet.rect.centerx > mov.player2.rect.centerx)
            if heading_toward and dist < 140 and vertical_dist < 50:
                trigger_defence()
                return

    if abs(mov.player1.pos_x - mov.player2.pos_x) < 65 and mov.player2.hp <= 4:
        trigger_defence()

def pick_best_weapon(dist_x: float):
    best_slot = mov.player2.active_slot
    best_score = -1
    for slot_idx, weapon_id in enumerate(mov.player2.inv):
        w = mov.weapons_database[weapon_id]
        if w.name == "blank":
            continue
        # Penalize melee weapons if too far away
        if w.melee and dist_x > 90:
            score = w.damage * 0.2
        else:
            score = w.damage
        if score > best_score:
            best_score = score
            best_slot = slot_idx
    mov.player2.active_slot = best_slot

def clear_walking_movment():
	mov.player2.moving_right = False
	mov.player2.moving_left = False

def detect_platform():
	head_sensor = pygame.Rect(
        mov.player2.rect.left - 4,
        mov.player2.rect.top - 120,
        mov.player2.rect.width + 8,
        120
    )
	return head_sensor.collidelist(mov.game_map.walls) != -1

def mov_bot(target_x, target_y,min_dist=60, max_dist=70):
	dx = target_x - mov.player2.pos_x
	dy = target_y - mov.player2.pos_y
	dist_x = abs(dx)
	if abs(dx) <= max_dist:
		if dist_x < min_dist:
			# Too close: back away from player1
			new_dir = 1 if dx < 0 else -1
		elif dist_x <= max_dist:
			# In optimal shooting range: stop and hold ground
			new_dir = 0
		else:
			# Too far: move closer
			new_dir = -1 if dx < 0 else 1
	else:
		if dist_x < 25:
			new_dir = 0
		else:
			new_dir = -1 if dx < 0 else 1
	if new_dir != 0 and new_dir == -movment["committed_dir"]:
		movment["decision_timer"] = 0

	if movment["decision_timer"] <= 0:
		movment["committed_dir"] = new_dir
		movment["decision_timer"] = 2
	else:
		movment["decision_timer"] -= 1
	return dx, dy, movment["committed_dir"]

def dectect_ledge():
	is_trying_to_walk = mov.player2.moving_left or mov.player2.moving_right
	if is_trying_to_walk and mov.player2.on_ground:
		if abs(mov.player2.pos_x - movment["last_x"]) < 1:
			movment["stuck_timer"] += 1
		else:
			movment["stuck_timer"] = 0
	movment["last_x"] = mov.player2.pos_x
	return movment["stuck_timer"] > 4

def detect_wall(direction):
    if direction == 0:
        return False
    sensor_x = mov.player2.rect.right if direction == 1 else mov.player2.rect.left - 6
    sensor = pygame.Rect(
        sensor_x,
        mov.player2.rect.top + 4,
        6,
        mov.player2.rect.height - 8
    )
    return sensor.collidelist(mov.game_map.walls) != -1

def has_ground_below(x_pos, start_y, max_drop=300):
    sensor = pygame.Rect(x_pos - 4, start_y, 8, max_drop)
    return sensor.collidelist(mov.game_map.walls) != -1

def dont_fall(direction, distance=36):
	if direction == 0:
		return True
	look_ahead = distance
	if direction == -1:
		sensor_x = mov.player2.rect.centerx + (direction * look_ahead)
	else:
		sensor_x = mov.player2.rect.centerx + (direction * look_ahead)
	sensor_y = mov.player2.rect.bottom + 4
	sensor = pygame.Rect(sensor_x - 4, sensor_y, 8, 16)
	return sensor.collidelist(mov.game_map.walls) != -1

def move_bot():
    target_x = mov.player1.pos_x
    target_y = mov.player1.pos_y

    dx, dy, direction = mov_bot(target_x, target_y)
    player_is_below = dy > 24
    player_is_above = dy < -48
    player_is_same_level = abs(dy) <= 48

    blocked_above = detect_platform()

    # 1. Navigate around floating platforms when target is above
    if player_is_above and blocked_above:
        if movment["escape_timer"] <= 0:
            movment["escape_dir"] = (
                -1 if mov.player2.rect.centerx < (mov.game_map.width // 2) else 1
            )
            movment["escape_timer"] = 25
        direction = movment["escape_dir"]
        movment["committed_dir"] = direction
    elif movment["escape_timer"] > 0:
        movment["escape_timer"] -= 1
        direction = movment["escape_dir"]
        if not blocked_above and mov.player2.on_ground:
            trigger_jump()
            movment["escape_timer"] = 0

    hit_wall = detect_wall(direction)
    ground_ahead = dont_fall(direction, distance=36)
    if movment["escape_timer"] > 0 and (hit_wall or not ground_ahead):
        movment["escape_dir"] *= -1
        direction = movment["escape_dir"]
        hit_wall = detect_wall(direction)
        ground_ahead = dont_fall(direction, distance=36)

    dash_land_x = mov.player2.rect.centerx + (direction * 114)
    safe_to_dash = (
        not hit_wall
        and dont_fall(direction, distance=130)
        and has_ground_below(dash_land_x, mov.player2.rect.bottom, max_drop=48)
    )

    future_x = mov.player2.rect.centerx + (direction * 40)
    safe_to_drop = player_is_below and has_ground_below(
        future_x, mov.player2.rect.bottom, max_drop=300
    )
    at_edge = direction != 0 and not ground_ahead and mov.player2.on_ground and not safe_to_drop

    # 2. Apply horizontal movement
    if at_edge:
        can_jump_gap = (
            abs(dx) > 64
            and dy <= 32
            and has_ground_below(
                mov.player2.rect.centerx + (direction * 110),
                mov.player2.rect.top,
                max_drop=160,
            )
        )
        if can_jump_gap:
            trigger_jump()
            if direction == -1:
                move_left()
            elif direction == 1:
                move_right()
        else:
            clear_walking_movment()
            if hasattr(mov.player2, "velocity") and abs(mov.player2.velocity.x) > 1:
                mov.player2.velocity.x *= 0.5
    else:
        if not mov.player2.on_ground and not has_ground_below(
            future_x, mov.player2.rect.bottom, max_drop=350
        ):
            clear_walking_movment()
        elif direction == -1:
            move_left()
        elif direction == 1:
            move_right()
        else:
            clear_walking_movment()

    # 3. Jump over walls or up toward target when headroom is clear
    if ((player_is_above and not blocked_above) or hit_wall) and not at_edge:
        trigger_jump()

    # 4. Aggressive chase dash
    if player_is_same_level and abs(dx) > 140 and safe_to_dash and mov.player2.on_ground:
        trigger_lunge(1.0)

    # 5. Combat & Defense
    check_incoming_threats()
    if gd.bot_tick % 4 == 0 and abs(dy) < 80:
        pick_best_weapon(abs(dx))
        aim_dir = -1 if dx < 0 else 1
        mov.player2.facing = aim_dir
        fire_bullet()
