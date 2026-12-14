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

def fire_bullet():
	mov.player2.fire()

def trigger_lunge():
	mov.player2.lunge(gd.lunge_str)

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
			trigger_lunge()
	elif mov.player1.pos_x > mov.player2.pos_x + 30:
		move_right()
		if mov.player1.pos_x - mov.player2.pos_x > 120 and mov.player2.dash_timer <= 0:
			trigger_lunge()
	
def check_for_jump():
	if mov.player1.pos_y < mov.player2.pos_y:
		trigger_jump()

def move_bot():
	walk_towards_player()
	check_for_jump()

	if gd.bot_tick % 5 == 0:
		fire_bullet()