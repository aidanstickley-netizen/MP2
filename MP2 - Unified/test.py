import pygame
import random
import math
import hud_ui as ui
from map_test import LevelMap
import global_data as gd
import particles_maker as part
pygame.init()

#fix bug when players don't die bc of events (it gets angry at my code) done :)

gravity = 0.8

active_rogue_img = None
rogue_display_timer = 0
rogue_y = -100.0

gameactive = False

rogueFramesSheet = pygame.image.load("graphics/events orderd.png").convert_alpha()
rogueFrames = ui.gather_frames(rogueFramesSheet, 428, 240, 0.5, 15)

class player(pygame.sprite.Sprite):
    def __init__(self, frames: dict[str, pygame.Surface], name: str, spawning_location):
        super().__init__()
        self.name: str = name
        self.frames = frames
        self.frame_index: float = 0.0
        self.velocity = pygame.math.Vector2(0, 0)
        self.knockback = pygame.math.Vector2(0, 0)

        self.is_alive: bool = True
        self.hp: int = 8
        self.max_hp: int = 8
        self.hearts: int = 12
        self.max_hearts: int = 12
        self.rings: int = 10
        self.money: int = 10

        self.facing = 1
        self.moving_left = False
        self.moving_right = False
        self.on_ground = False

        self.state = "idle"
        self.mirror= False
        self.animation= 0.15
        self.image = self.frames[self.state][0]

        self.rect = self.image.get_rect(midbottom= spawning_location)

        self.inv: list = [36,36,36] # set to 000
        self.active_slot: int = 0

        self.status_effects: list[dict] = []

        self.last_shot_time: int = 0
        self.damage_timer = 0
        self.attact_timer = 0
        self.dash_timer = 0

        self.pos_y = float(self.rect.y)
        self.pos_x = float(self.rect.x)

        self.status_tick_timer: int = 0
        self.is_stunned: bool = False

        self.ed: DefenceOption = None
        self.da: bool = False
        self.dt: int = 0
        self.dct: int = 0
    #makes player follow velocity, directions, etc
    def update(self, gravity, walls):
            self.process_status_effects()
            self.update_de()
            self.velocity.x = 0
            if not self.is_stunned:
                if self.moving_left:
                    self.velocity.x = -2 * gd.speed_mult
                    self.facing = -1
                elif self.moving_right:
                    self.velocity.x = 2 * gd.speed_mult
                    self.facing = 1
                else:
                    self.velocity.x = 0
             # Horizontal tile collision
            
            total_vx = self.velocity.x + self.knockback.x
            self.rect.x += int(total_vx)

            for wall in walls:
                if self.rect.colliderect(wall):
                    if total_vx > 0:
                        self.rect.right = wall.left
                        self.knockback.x = 0
                    elif total_vx < 0:
                        self.rect.left = wall.right
                        self.knockback.x = 0

            self.velocity.y += gravity
            total_vy = self.velocity.y + self.knockback.y
            self.pos_y += total_vy
            self.rect.y = round(self.pos_y)
            self.on_ground = False
            self.pos_x = float(self.rect.x)

            for wall in walls:
                if self.rect.colliderect(wall):
                    if total_vy > 0:
                        self.rect.bottom = wall.top
                        self.pos_y = float(self.rect.y)
                        self.velocity.y = 0
                        self.on_ground = True
                    elif total_vy < 0:
                        self.rect.top = wall.bottom
                        self.pos_y = float(self.rect.y)
                        self.velocity.y = 0

            if not self.on_ground and self.velocity.y >= 0:
                feet_sensor = self.rect.move(0, 1)
                if feet_sensor.collidelist(walls) != -1:
                    self.on_ground = True
                    self.velocity.y = 0
            self.knockback.x*=0.9
            self.animate()

    def apply_knockback(self, direction: int, force_x: float = 12, force_y: float = -6):
        self.knockback.x = direction * force_x
        self.velocity.y = force_y
        self.on_ground = False

    def lunge(self, direction: int, force_x: float = 6, force_y: float = -6):
        if self.dash_timer <= 0:
            self.knockback.x = direction * force_x * self.facing
            self.velocity.y = force_y
            self.on_ground = False
            self.dash_timer = gd.dash_delay

    def take_damage(self, amount: int, is_aoe: bool = False, bypass_defence: bool = False):
        if not bypass_defence and self.da and self.ed:
        # Check dodge chance first
            if random.random() < self.ed.dodge_chance:
                return  # Dodged completely!
            amount = self.ed.mitigate_damage(amount, is_aoe_attack=is_aoe)

        if amount <= 0:
            return
        self.hp -= amount
        self.damage_timer = 30
        while self.hp <= 0 and self.hearts > 0:
            self.hearts -= 1
            if self.hearts > 0:
                self.hp += self.max_hp
            else:
                self.hp = 0
    def heal(self, amount: int):
        if not self.alive() or self.hearts <= 0:
            return
        self.hp += amount
        while self.hp > self.max_hp:
            if self.hearts < self.max_hearts:
                self.hearts += 1
                self.hp -= self.max_hp
            else:
                self.hp = self.max_hp
                break
    # updates the animations of the charater
    def animate(self):
        if self.velocity.x < 0:
            self.mirror = True
        elif self.velocity.x > 0:
            self.mirror = False

        if not self.on_ground:
            self.state = "jump"
        elif self.velocity.x != 0:
            self.state = "walk"
        elif self.attact_timer >  0:
            self.state = "attack"
            self.attact_timer -= 1
        elif self.damage_timer > 0:
            self.state = "damage"
            self.damage_timer -= 1
        else:
            self.state = "idle"

        if self.dash_timer > 0:
            self.dash_timer -= 1

        current_frames = self.frames[self.state]
        self.frame_index = (self.frame_index + self.animation) % len(current_frames)

        if self.frame_index >= len(current_frames):
            self.frame_index = 0.0

        self.image = ui.mirror_image(current_frames[int(self.frame_index)], self.mirror)

    # fires a bullet
    def fire(self):
        weapon = weapons_database[self.inv[self.active_slot]]
        if not weapon:
            return
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time >= weapon.cooldown * 100:
            self.last_shot_time = current_time
            bullet = weapon.create_bullet(self.rect.center, self.facing * 10, owner= self)
            Bullet_list.add(bullet)
            self.attact_timer = 30
            
    
    def process_status_effects(self):
        self.is_stunned = any(eff["name"] == "stun" for eff in self.status_effects)

        if not self.status_effects:
            self.status_tick_timer = 0
            return

        self.status_tick_timer += 1
        # Trigger once every 60 frames (1 second)
        if self.status_tick_timer >= 60:
            self.status_tick_timer = 0

            for eff in self.status_effects[:]:  # Iterate over a copy so we can safely remove
                part.add_new_particle(type=0, lifetime=200, x_pos=0, y_pos=0, wobble=True, target=self)

                if eff["damage_per_tick"] > 0:
                    self.take_damage(eff["damage_per_tick"])
                eff["duration"] -= 1
                if eff["duration"] <= 0:
                    self.status_effects.remove(eff)

    def active_defence(self):
        if self.ed and self.dct <= 0 and not self.da:
            self.da = True
            self.dt = self.ed.duration * 60
    def update_de(self):
        if self.dt>0:
            self.dt -= 1
            if self.dt <= 0:
                self.da = False
                self.dct = self.ed.cooldown * 60
        elif self.dct>0:
            self.dct-=1

class WeponsOptriom:
    def __init__(self, name: str, damage: int, cost: int, currency_type: str, cooldown: int, hit_effect: int, crit_chance: float, aoe: bool, image: pygame.Surface, short: bool = False, id: int = 0):
        self.name= name
        self.damage= damage
        self.cost= cost
        self.currency_type= currency_type
        self.cooldown= cooldown
        self.hit_effect= hit_effect
        self.crit_chance= crit_chance
        self.aoe= aoe
        self.image= ui.mirror_image(image)
        self.melee= short
        self.description = "hello" + self.name
        self.num_id = id # unused atm, may be handy in the future

    def create_bullet(self, spawning_location, direction, owner):
        is_crit = random.random() < self.crit_chance
        final_damage = int(self.damage * 1.5) if is_crit else self.damage
        return Bullets(
            spawning_location= spawning_location,
            direction= direction,
            owner= owner,
            weapon=self,
            damage=final_damage,
            is_crit=is_crit
        )

class DefenceOption:
    def __init__(self,name,block_amount,cost,currency,cooldown,duration,dodge_chance,is_aoe_shield,description):
        self.name = name
        self.block_amount = block_amount
        self.cost = cost
        self.currency_type = currency
        self.cooldown = cooldown
        self.duration = duration
        self.dodge_chance = dodge_chance
        self.is_aoe_shield = is_aoe_shield
        self.description = description or "hello" + self.name
    def mitigate_damage(self, incoming_damage, is_aoe_attack=False):
        effective_block = self.block_amount
        if is_aoe_attack and not self.is_aoe_shield:
            effective_block *= 0.5
        final_damage = max(0, incoming_damage - effective_block)
        return final_damage

def resetrougeframe():
    global active_rogue_img, rogue_display_timer, rogue_y
    active_rogue_img = None
    rogue_display_timer = 0
    rogue_y = -100.0
    gd.rogue = 15

#resets the event, (respawns players, player postion)
def reset():
    global sprites_list1
    resetrougeframe()
    gd.timexm = 1

    player1.hp = 8
    player1.hearts = 12
    player1.rings = 10
    player1.money = 10
    if gd.current_match == "1v1":
        player1.rect.x = 100
        player1.rect.y = 350
        player1.pos_x = float(player1.rect.x)
        player1.pos_y = float(player1.rect.y)
    else:
        player1.rect.x = 100
        player1.rect.y = 100
        player1.pos_x = float(player1.rect.x)
        player1.pos_y = float(player1.rect.y)
    player1.velocity = pygame.math.Vector2(0, 0)
    player1.knockback = pygame.math.Vector2(0, 0)
    player1.moving_left = False
    player1.moving_right = False
    player1.state = "idle"
    player1.damage_timer = 0
    player1.attact_timer = 0
    player1.dash_timer = 0

    player2.hp = 8
    player2.hearts = 12
    player2.rings = 10
    player2.money = 10
    if gd.current_match == "1v1":
        player2.rect.x = 700
        player2.rect.y = 350
        player2.pos_x = float(player2.rect.x)
        player2.pos_y = float(player2.rect.y)
    else:
        player2.rect.x = 650
        player2.rect.y = 100
        player2.pos_x = float(player2.rect.x)
        player2.pos_y = float(player2.rect.y)
    player2.velocity = pygame.math.Vector2(0, 0)
    player2.knockback = pygame.math.Vector2(0, 0)
    player2.moving_left = False
    player2.moving_right = False
    player2.state = "idle"
    player2.damage_timer = 0
    player2.attact_timer = 0
    player2.dash_timer = 0

    Bullet_list.empty()
    if not player1.alive():
        sprites_list1.add(player1)
    if not player2.alive():
        sprites_list1.add(player2)
    sprites_list1 = pygame.sprite.Group(player1, player2)

# triggers rogue events 
def rogueEvents(player1,player2):
    global active_rogue_img, rogue_display_timer
    resetrougeframe()
    gd.rogue = random.randint(1,15)
    active_rogue_img = rogueFrames[gd.rogue - 1]
    player1.moving_left=False
    player2.moving_left=False
    player1.moving_right=False
    player2.moving_right=False
    player1.velocity.x = 0
    player2.velocity.x = 0

    rogue_display_timer = 180
    rxo=True # looks if any player is alive
    if player1.alive() and player2.alive():
        rxo=True
    else:
        rxo=False
    if gd.rogue == 1 and rxo == True:
        player1.take_damage(10)
        player2.take_damage(10)
    elif gd.rogue == 2 and rxo==True:
        gd.timexm=2
    elif gd.rogue == 3 and rxo==True:
        temp = player1.hearts
        player1.hearts=player2.hearts
        player2.hearts=temp
        temp = player1.hp
        player1.hp=player2.hp
        player2.hp=temp
    elif gd.rogue == 4 and rxo==True:
        player1.rings//=2
        player1.money//=2
        player2.rings//=2
        player2.money//=2
    elif gd.rogue == 5 and rxo==True:
        player1.rings+=20
        player2.rings+=20
    elif gd.rogue == 6 and rxo==True:
        player1.money= max(0, player1.money - 20)
        player2.money= max(0, player2.money - 20)
    elif gd.rogue == 7 and rxo==True:
        lol = random.randint(1,3)
        if lol==1:
            player1.hp = min(player1.max_hp, player1.hp + 12)
            player2.take_damage(12)
        else:
            player1.take_damage(12)
            player2.hp = min(player2.max_hp, player2.hp + 12)
    elif gd.rogue == 8 and rxo==True:
        player1.rings-=5
        player2.rings-=5
    elif gd.rogue == 9 and rxo==True:
        shared_rings = (player1.rings + player2.rings) // 2
        shared_money = (player1.money + player2.money) // 2
        player1.rings = shared_rings
        player2.rings = shared_rings
        player1.money = shared_money
        player2.money = shared_money
    elif gd.rogue == 10 and rxo==True:
        lol=random.randint(1,3)
        if lol==1:
            player2.take_damage(50)
        elif lol == 2:
            player1.take_damage(50)
    elif gd.rogue == 11 and rxo==True:
        lol=random.randint(1,3)
        if lol==1:
            player1.rings*=2
            player1.money*=2
            player2.rings*=2
            player2.money*=2
        else:
            player1.rings=0
            player1.money=0
            player2.rings=0
            player2.money=0
    elif gd.rogue == 12 and rxo==True:
        player1.money+=10
        player2.money+=10
        player1.take_damage(8)
        player2.take_damage(8)
    elif gd.rogue == 13 and rxo==True:
        lol=random.randint(1,101)
        if lol == 1 or lol == 100:
            player1.hp=player1.max_hp
            player1.hearts=player1.max_hearts
            player1.rings+=500
            player1.money+=500
            player2.hp=player2.max_hp
            player2.hearts=player2.max_hearts
            player2.rings+=500
            player2.money+=500
        else:
            player1.hp = min(player1.max_hp, player1.hp + 1)
            player2.hp = min(player2.max_hp, player2.hp + 1)
    elif gd.rogue == 14 and rxo==True:
        player1.money+=20
        player2.money+=20
    if player1.hearts <= 0 and player1.alive():
        player1.kill()
    if player2.hearts <= 0 and player2.alive():
        player2.kill()
effects = {
    1: {"name": "no effect", "damage_per_tick": 0, "duration": 0}, # v effect id stuff
    2: {"name": "bleed", "damage_per_tick": 1, "duration": 2}, #0
    3: {"name": "poison", "damage_per_tick": 1, "duration": 3}, #1
    4: {"name": "burn", "damage_per_tick": 2, "duration": 2}, #2
    5: {"name": "tetanus", "damage_per_tick": 1, "duration": 5}, #3
    6: {"name": "stun", "damage_per_tick": 0, "duration": 1}, #4
}

weapons_database = [
    WeponsOptriom("Bone Spear", 10, 25, "money", 9, 2, 0.15, False, ui.held_equipment[0], True, id=0),
    WeponsOptriom("bat w nails", 5, 10, "rings", 5, 2, 0.10, False, ui.held_equipment[1], True, id=1),
    WeponsOptriom("Floor tile", 19, 95, "rings", 16, 1, 0.05, True, ui.held_equipment[2], id=2),
    WeponsOptriom("Rusty nail", 8, 35, "rings", 8, 5, 0.10, False, ui.held_equipment[3], id=3),
    WeponsOptriom("fireball", 12, 35, "money", 11, 4, 0.10, True, ui.held_equipment[4], id=4),
    WeponsOptriom("Scythe Swing", 7, 12, "money", 6, 2, 0.15, True, ui.held_equipment[5], True, id=5),
    WeponsOptriom("curtainrod", 12, 45, "rings", 10, 1, 0.05, False, ui.held_equipment[6], True, id=6),
    WeponsOptriom("plunger", 9, 30, "rings", 8, 3, 0.05, False, ui.held_equipment[7], id=7),
    WeponsOptriom("Katana Strike", 8, 22, "rings", 6, 2, 0.20, False, ui.held_equipment[8], True, id=8),
    WeponsOptriom("Chain Lightning", 14, 60, "money", 13, 6, 0.15, True, ui.held_equipment[9], id=9),
    WeponsOptriom("Axe", 14, 55, "rings", 12, 2, 0.15, False, ui.held_equipment[10], True, id=10),
    WeponsOptriom("Rocket Barrage", 16, 70, "rings", 14, 1, 0.05, True, ui.held_equipment[11], id=11),
    WeponsOptriom("Kunai Throw", 4, 8, "rings", 4, 1, 0.10, False, ui.held_equipment[12], id=12),
    WeponsOptriom("towel", 11, 40, "rings", 9, 1, 0.10, False, ui.held_equipment[13], True, id=13),
    WeponsOptriom("bic lighter", 9, 35, "money", 8, 4, 0.10, False, ui.held_equipment[14], True, id=14),
    WeponsOptriom("Laser Pistol", 6, 20, "money", 5, 1, 0.15, False, ui.held_equipment[15], id=15),
    WeponsOptriom("lighting", 14, 65, "money", 13, 6, 0.15, False, ui.held_equipment[16], id=16),
    WeponsOptriom("tommy gun", 4, 45, "rings", 3, 1, 0.10, True, ui.held_equipment[17], id=17),
    WeponsOptriom("RPG", 20, 90, "rings", 17, 1, 0.05, True, ui.held_equipment[18], id=18),
    WeponsOptriom("Plasma Cannon", 16, 75, "money", 14, 4, 0.10, True, ui.held_equipment[19], id=19),
    WeponsOptriom("Nanite Spike", 5, 12, "rings", 4, 3, 0.25, False, ui.held_equipment[20], True, id=20),
    WeponsOptriom("Smoke Slash", 9, 30, "rings", 8, 6, 0.15, True, ui.held_equipment[21], True, id=21),
    WeponsOptriom("Shuriken Storm", 5, 18, "rings", 4, 1, 0.05, True, ui.held_equipment[22], id=22),
    WeponsOptriom("Arcane Missile", 6, 15, "money", 5, 1, 0.20, False, ui.held_equipment[23], id=23),
    WeponsOptriom("Venom Cloud", 10, 28, "money", 9, 3, 0.05, True, ui.held_equipment[24], id=24),
    WeponsOptriom("Meteor Shower", 22, 120, "money", 18, 4, 0.10, True, ui.held_equipment[25], id=25),
    WeponsOptriom("Blood Siphon", 10, 35, "money", 9, 2, 0.10, False, ui.held_equipment[26], id=26),
    WeponsOptriom("Water Jet", 6, 15, "money", 5, 1, 0.10, False, ui.held_equipment[27], id=27),
    WeponsOptriom("Solar Flare", 15, 70, "money", 13, 4, 0.15, True, ui.held_equipment[28], id=28),
    WeponsOptriom("Necrotic Touch", 10, 38, "money", 9, 5, 0.10, False, ui.held_equipment[29], True, id=29),
    WeponsOptriom("Eldritch Blast", 11, 40, "money", 9, 1, 0.20, False, ui.held_equipment[30], id=30),
    WeponsOptriom("Frost Nova", 12, 45, "money", 11, 6, 0.05, True, ui.held_equipment[31], id=31),
    WeponsOptriom("earth magic", 10, 25, "money", 9, 1, 0.05, True, ui.held_equipment[32], id=32),
    WeponsOptriom("wind magic", 7, 12, "money", 6, 1, 0.10, False, ui.held_equipment[33], id=33),
    WeponsOptriom("Shadow Bolt", 9, 20, "money", 8, 1, 0.10, False, ui.held_equipment[34], id=34),
    WeponsOptriom("Zombie Bite", 8, 14, "money", 7, 3, 0.05, False, ui.held_equipment[35], True, id=35),
    WeponsOptriom("bare fists", 4, 0, "rings", 4, 1, 0.05, False, ui.held_equipment[36], True, id=36),
    WeponsOptriom("Broom", 12, 42, "rings", 10, 1, 0.05, False, ui.held_equipment[37], True, id=37),
    WeponsOptriom("watermelon", 17, 80, "rings", 15, 1, 0.05, True, ui.held_equipment[38], id=38),
    WeponsOptriom("blank", 1, 0, "rings", 3, 1, 0.05, False, ui.held_equipment[39], True, id=39)
]

defence_database = [
    DefenceOption("Trash Can Lid", 5, 15, "rings", 5, 3, 0.10, False, 
                  "Stolen from behind a Denny's. Smells terrible, blocks slightly."),
    DefenceOption("Cardboard Box", 4, 10, "rings", 4, 4, 0.30, True, 
                  "If they can't see you, they can't hit you. Solid Snake approved."),
    DefenceOption("Frying Pan", 7, 25, "rings", 5, 2, 0.20, False, 
                  "Seasoned with 40 years of grease. Makes a loud clang."),
    DefenceOption("Ninja Smoke", 3, 30, "rings", 6, 3, 0.55, True, 
                  "Vanish into thin air. Low block, but makes you super hard to hit."),
    DefenceOption("Stop Sign", 9, 35, "rings", 6, 3, 0.05, False, 
                  "Legally acquired from a quiet intersection. Commands bullets to halt."),
    DefenceOption("Riot Shield", 12, 40, "money", 8, 4, 0.05, True, 
                  "Left behind after the Great Watermelon Incident of '98."),
    DefenceOption("Mirror Coat", 10, 55, "money", 7, 3, 0.25, True, 
                  "So shiny it blinds attackers and makes shots slip right off."),
    DefenceOption("Fridge Door", 15, 60, "rings", 9, 4, 0.0, False, 
                  "Ripped straight off a 1970s Kenmore. Heavy, cold, and bulletproof."),
    DefenceOption("Energy Bubble", 14, 70, "money", 10, 4, 0.15, True, 
                  "Illegal experimental tech bought off a shady wizard in an alley."),
    DefenceOption("Nokia Vest", 22, 110, "money", 12, 4, 0.05, True, 
                  "Woven from indestructible 3310s. Survives meteors without a scratch. We have yet to find its limits...")
]

screen1 = pygame.display.get_surface() or pygame.display.set_mode((800, 400), pygame.RESIZABLE | pygame.SCALED)
game_map = LevelMap("graphics/Map1", tile_size= 16)
player1_image = pygame.image.load("graphics/characters/scr_guy_blue.png").convert_alpha()
player2_image = pygame.image.load("graphics/characters/scr_guy_purple.png").convert_alpha()

p1_sheet = ui.get_player_texture(player1_image)
p2_sheet = ui.get_player_texture(player2_image)

class Bullets(pygame.sprite.Sprite):
    def __init__(self, spawning_location, direction, owner, weapon: WeponsOptriom, damage: int, is_crit: bool = False):
        super().__init__()
        self.weapon = weapon
        self.damage = damage
        self.hit_effect = weapon.hit_effect
        self.aoe = weapon.aoe
        self.aoe_radius = 80 if self.aoe else 0
        self.is_crit = is_crit
        self.direction = direction
        self.owner = owner
        self.image = pygame.transform.flip(self.weapon.image, True, False) if direction < 0 else self.weapon.image
        if self.weapon.melee:
            offset_x = 35 if direction > 0 else -35
            offset_y = -20
            spawning_location = (spawning_location[0] + offset_x, spawning_location[1] + offset_y)
        self.rect = self.image.get_rect(center=spawning_location)
    def trigger_aoe_explosion(self):
        for target in sprites_list1:
            if target != self.owner:
                # Calculate distance between bullet center and target center
                dist = math.hypot(target.rect.centerx - self.rect.centerx, target.rect.centery - self.rect.centery)
                if dist <= self.aoe_radius:
                    target.take_damage(self.damage, is_aoe=True)
                    if self.hit_effect in effects and self.hit_effect != 1:
                        target.status_effects.append(effects[self.hit_effect].copy())
                    
                    knockback_dir = 1 if target.rect.centerx >= self.rect.centerx else -1
                    target.apply_knockback(knockback_dir, force_x=12, force_y=-6)
                    
                    if target.hearts <= 0:
                        target.kill()
        self.kill()
    def update(self, game_map: LevelMap):
        if self.weapon.melee:
            self.rect.move_ip(2 * self.owner.facing, 15)
        else:
            self.rect.move_ip(self.direction, 0)

        if (
            self.rect.top < 0
            or self.rect.left < 0
            or self.rect.right > game_map.width
            or self.rect.bottom > game_map.height
        ):
            self.kill()
            return

        for wall in game_map.walls:
            if self.rect.colliderect(wall):
                self.kill()
                return

def update_bullets():
    Bullet_list.update(game_map)
    for bullet in Bullet_list:
        hit_players = pygame.sprite.spritecollide(bullet, sprites_list1, False)
        for target in hit_players:
            if target != bullet.owner:
                bullet.owner.money+=5
                bullet.owner.rings+=5
                if bullet.aoe:
                    bullet.trigger_aoe_explosion()
                else:
                    target.take_damage(bullet.damage, is_aoe=False)
                    if bullet.hit_effect in effects and bullet.hit_effect != 1:
                        target.status_effects.append(effects[bullet.hit_effect].copy())
                    knockback_dir = 1 if bullet.direction > 0 else -1
                    target.apply_knockback(knockback_dir, force_x=12, force_y=-6)
                    bullet.kill()
                    if target.hearts <= 0:
                        target.kill()
                break

if gd.current_match == "1v1":
    player1 = player(p1_sheet, "hfud",(100, 400))
    player2 = player(p2_sheet, "wer",  (700, 400))
else:
    player1 = player(p1_sheet, "hfud",(100, 100))
    player2 = player(p2_sheet, "wer",  (700, 100))

sprites_list1 = pygame.sprite.Group(player1,player2)
sprites_list1.add(player1)
sprites_list1.add(player2)

Bullet_list = pygame.sprite.Group()

s_time_round=0
time=0

clock = pygame.time.Clock()
while gameactive:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            gameactive = False
        if rogue_display_timer == 0:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w and player1.on_ground:
                    player1.velocity.y = -15
                    player1.on_ground = False
                if event.key == pygame.K_a:
                    player1.moving_left = True
                if event.key == pygame.K_d:
                    player1.moving_right = True
                if event.key == pygame.K_i and player2.on_ground:
                    player2.velocity.y = -15
                    player2.on_ground = False
                if event.key == pygame.K_j:
                    player2.moving_left = True
                if event.key == pygame.K_l:
                    player2.moving_right = True
                if event.key == pygame.K_s and player1.alive():
                    player1.fire()
                if event.key == pygame.K_k and player2.alive():
                    player2.fire()
                if event.key == pygame.K_e: #temp
                    player1.lunge(1.5)
                if event.key == pygame.K_o: #temp
                    player2.lunge(1.5)
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_a:
                    player1.moving_left = False
                if event.key == pygame.K_d:
                    player1.moving_right = False
                if event.key == pygame.K_j:
                    player2.moving_left = False
                if event.key == pygame.K_l:
                    player2.moving_right = False

    screen1.fill((135, 206, 235)) 
    game_map.draw(screen1)
    player1.update(gravity, game_map.walls)
    player2.update(gravity, game_map.walls)
    update_bullets()
    game_map.update_camera([player1, player2], 800, 400)

    if rogue_display_timer > 0 and active_rogue_img is not None:
        img_rect = active_rogue_img.get_rect(center=(400, 80))
        screen1.blit(active_rogue_img, img_rect)
        rogue_display_timer -= 1
        time += 1
        if time % 60 == 0:
            s_time_round += 1

        if s_time_round == 30 * gd.timexm:
            rogueEvents(player1, player2)
            gd.timexm = 1
            s_time_round = 0

    sprites_list1.draw(screen1)
    Bullet_list.draw(screen1)

    if rogue_display_timer > 0 and active_rogue_img is not None:
        if rogue_y < 90:
            rogue_y += 1.8  # Lower this (e.g., 0.4) for an even slower creep
        img_rect = active_rogue_img.get_rect(center=(400, int(rogue_y)))
        screen1.blit(active_rogue_img, img_rect)
        rogue_display_timer -= 1

    pygame.display.update()
    clock.tick(60)
