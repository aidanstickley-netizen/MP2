import test as mov
import global_data as gd
import random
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

def fire_bullet():
	mov.player2.fire()

def trigger_lunge(num):
	mov.player2.lunge(gd.lunge_str*num)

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

def move_right():
	mov.player2.moving_right = True

def clear_walking_movment():
	mov.player2.moving_right = False
	mov.player2.moving_left = False

def walk_towards_player():
	clear_walking_movment()
	if mov.player1.pos_x < mov.player2.pos_x - 30:
		move_left()
		if mov.player2.pos_x - mov.player1.pos_x > 120 and mov.player2.dash_timer <= 0:
			trigger_lunge(1)
	elif mov.player1.pos_x > mov.player2.pos_x + 30:
		move_right()
		if mov.player1.pos_x - mov.player2.pos_x > 120 and mov.player2.dash_timer <= 0:
			trigger_lunge(1)
			
def check_bellow():
	if mov.player1.pos_y <= round(mov.player2.pos_y) and mov.player2.dash_timer <= 0:
		move_right()
		trigger_lunge(1.5)
	else:
		move_right()

def check_above():
	if mov.player1.pos_y >= round(mov.player2.pos_y) and mov.player2.dash_timer <= 0:
		move_right()
		trigger_lunge(1.5)
		trigger_jump()
	else:
		move_right()
		trigger_jump()
def check_for_jump():
	if mov.player1.pos_y < mov.player2.pos_y:
		trigger_jump()

def move_bot():
	walk_towards_player()
	#check_for_jump()
	print(f"p1 = {mov.player1.pos_y}")
	print(f"p2 =  {mov.player2.pos_y}")
	check_above()
	check_bellow()
	if gd.bot_tick % 10 == 0:
		fire_bullet()