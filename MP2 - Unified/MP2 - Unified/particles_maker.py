import global_data as gd
import random
import pygame
import hud_ui as ui

particle_list = []
max_particle_count = 10

particles_spritsheet = pygame.image.load("graphics/hazard_effects.png").convert_alpha()
particle_textures = [ui.gather_frames(particles_spritsheet, 9, 9, 3, 5), ui.gather_frames(particles_spritsheet, 9, 9, 3, 5, 1)]


class particle_object():
    def __init__(self, pos, effect_type: int, lifetime: int = 300, wobble: bool = False):
        self.pos = pos
        self.lifetime = lifetime
        self.type = effect_type
        self.wobble = wobble

    def check_if_small(self):
        if self.lifetime >= 100:
            return 0
        else:
            return 1
        
    def blit(self):
        ui.Screen1.blit(particle_textures[self.check_if_small()][self.type], self.pos)

    def tick(self):
        print("we are very ticking rn")
        self.lifetime -= 1
        if self.wobble:
            for x in range(2):
                self.pos[x] += random.randint(-3, 3)

def blit_all_particles():
    for x in particle_list:
        x.blit()
        x.tick()
        if x.lifetime <= 0 or len(particle_list) > max_particle_count:
            particle_list.pop(0)

def add_new_particle(type: int, lifetime, x_pos, y_pos, wobble: bool = False):
    particle_list.append(particle_object([x_pos, y_pos], type, lifetime, wobble))