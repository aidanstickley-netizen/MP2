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
    "last_x": 0
}
def fire_bullet():
	mov.player2.fire()

def trigger_lunge(num):
	if mov.player2.dash_timer <= 0:
		mov.player2.lunge(gd.lunge_str * num)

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

def clear_walking_movment():
	mov.player2.moving_right = False
	mov.player2.moving_left = False
def detect_platform():
	head_sensor = pygame.Rect(
        mov.player2.rect.left,
        mov.player2.rect.top - 120,
        mov.player2.rect.width,
        120
    )
	return head_sensor.collidelist(mov.game_map.walls) != -1
def mov_bot(target_x, target_y):
	dx = target_x - mov.player2.pos_x
	dy = target_y - mov.player2.pos_y
	if abs(dx) < 25:
		new_dir = 0
	elif dx < 0:
		new_dir = -1
	else:
		new_dir = 1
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
def dont_fall(direction, distance=24):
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
    # 1. Target player1's exact position
    target_x = mov.player1.pos_x
    target_y = mov.player1.pos_y

    dx, dy, direction = mov_bot(target_x, target_y)
    ground_ahead = dont_fall(direction, distance=24)
    safe_to_dash = dont_fall(direction, distance=120)
    player_is_below = dy > 24
    player_is_above = dy < -48
    player_is_same_level = abs(dy) <= 48
	# 2. Apply horizontal movement
    blocked_above = dectect_ledge()
    if player_is_above and blocked_above:
        if direction == 0:
            # Pick whichever side of the stage center is closer (keeps us away from outer pits)
            direction = -1 if mov.player2.rect.centerx < (mov.game_map.width // 2) else 1
            movment["committed_dir"] = direction
    at_edge = (direction != 0 and not ground_ahead and mov.player2.on_ground and not player_is_below)
    
    if at_edge:
        clear_walking_movment()
        # Jump across the gap if player1 is far away on the same level or higher
        if abs(dx) > 64 and dy <= 32 and dont_fall(direction, distance=96):
            trigger_jump()
        elif abs(dx) > 120 and dy > 0:
            if direction == -1:
                move_left()
            elif direction == 1:
                move_right()
    elif direction == -1:
        move_left()
    elif direction == 1:
        move_right()
    else:
        clear_walking_movment()

    # 3. Vertical & Obstacle Navigation
    
    hit_wall = dectect_ledge()

    if (player_is_above or hit_wall) and not at_edge:
        trigger_jump()
        movment["stuck_timer"] = 0

    # 4. Aggressive Chase Dash (when on the same floor and far away)
    if player_is_same_level and abs(dx) > 140 and safe_to_dash and dy < -20:
        trigger_lunge(1.0)

    if gd.bot_tick % 4 == 0 and abs(dy) < 80:
        # Briefly tap facing direction if standing still at an edge so bullets fire toward player1
        if at_edge:
            mov.player2.facing = direction  # Safe if your player class uses .facing; remove if it causes an error
        fire_bullet()