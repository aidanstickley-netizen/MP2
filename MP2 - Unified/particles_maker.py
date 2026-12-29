import global_data as gd
import random
import pygame
import hud_ui as ui

particle_list = []
max_particle_count = 20

particles_spritsheet = pygame.image.load("graphics/hazard_effects.png").convert_alpha()
particle_textures = [ui.gather_frames(particles_spritsheet, 9, 9, 3, 5), ui.gather_frames(particles_spritsheet, 9, 9, 3, 5, 1)]


class particle_object():
    def __init__(self, pos, effect_type: int, lifetime: int = 300, wobble: bool = False, target=None):
        self.pos = list(pos)
        self.lifetime = lifetime
        self.type = effect_type
        self.wobble = wobble
        self.target = target

    def check_if_small(self):
        return 0 if self.lifetime >= 100 else 1
        
    def blit(self, camera_offset=(0, 0)):
        if self.target is not None:
            # Follow the target's center + local offset - camera scroll
            draw_x = self.target.rect.centerx + self.pos[0] - camera_offset[0] - 13
            draw_y = self.target.rect.centery + self.pos[1] - camera_offset[1] - 13
        else:
            # Standard screen-space coordinates (for title screen/UI)
            draw_x = self.pos[0]
            draw_y = self.pos[1]
            
        ui.Screen1.blit(particle_textures[self.check_if_small()][self.type], (draw_x, draw_y))

    def tick(self):
        print("we are very ticking rn")
        self.lifetime -= 1
        if self.wobble:
            for x in range(2):
                self.pos[x] += random.randint(-3, 3)

def blit_all_particles(camera_offset=(0, 0)):
    for i in range(len(particle_list) - 1, -1, -1):
        p = particle_list[i]
        p.blit(camera_offset)
        p.tick()
        if p.lifetime <= 0:
            particle_list.pop(i)
            
    while len(particle_list) > max_particle_count:
        particle_list.pop(0)

def add_new_particle(type: int, lifetime, x_pos=0, y_pos=0, wobble: bool = False, target=None):
    particle_list.append(particle_object([x_pos, y_pos], type, lifetime, wobble, target))
