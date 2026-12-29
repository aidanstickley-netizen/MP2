import json
import random
from pathlib import Path
import pygame
import global_data as gd

pygame.init()


class LevelMap:

    def __init__(self, level_name=None, tile_size=16):
        self.tile_size = tile_size
        self.cam_x = 0
        self.cam_y = 0
        self.image = None
        self.current_level = None
        self.load_level(level_name)

    def _get_base_folder(self):
        if gd.current_match == "1v1":
            return Path("graphics/MapPvP")
        return Path("graphics/Map1")

    def get_available_levels(self):
        base_folder = self._get_base_folder()
        return sorted([p.parent.name for p in base_folder.rglob("data.json")])

    def load_random_level(self):
        levels = self.get_available_levels()
        if not levels:
            return
        if len(levels) > 1 and self.current_level in levels:
            levels.remove(self.current_level)
        self.load_level(random.choice(levels))

    def load_level(self, level_name=None):
        base_folder = self._get_base_folder()
        all_data_files = sorted(base_folder.rglob("data.json"))

        data_path = next(
            (p for p in all_data_files if p.parent.name == level_name),
            all_data_files[0],
        )

        level_dir = data_path.parent
        self.current_level = level_dir.name

        with open(data_path) as f:
            self.data = json.load(f)

        self.width = self.data["width"]
        self.height = self.data["height"]

        if self.image is None or self.image.get_size() != (self.width, self.height):
            self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        else:
            self.image.fill((0, 0, 0, 0))

        layers = self.data.get("layers", [])
        for layer_filename in reversed(layers):
            if "intgrid" in layer_filename.lower() or "collision" in layer_filename.lower():
                continue

            layer_path = level_dir / layer_filename
            if layer_path.exists():
                layer_img = pygame.image.load(str(layer_path)).convert_alpha()
                self.image.blit(layer_img, (0, 0))

        entities = self.data.get("entities", {})
        player_spawns = entities.get("Player", [])
        self.p1_spawn = (
            (player_spawns[0]["x"], player_spawns[0]["y"])
            if len(player_spawns) > 0
            else (100, 100)
        )
        self.p2_spawn = (
            (player_spawns[1]["x"], player_spawns[1]["y"])
            if len(player_spawns) > 1
            else (700, 80)
        )

        self.walls = []
        csv_files = list(level_dir.glob("*.csv"))
        if csv_files:
            with open(csv_files[0]) as f:
                for row_idx, line in enumerate(f):
                    for col_idx, val in enumerate(line.strip().split(",")):
                        if val == "1":
                            self.walls.append(
                                pygame.Rect(
                                    col_idx * self.tile_size,
                                    row_idx * self.tile_size,
                                    self.tile_size,
                                    self.tile_size,
                                )
                            )

    def update_camera(self, targets, screen_w, screen_h):
        if screen_w >= self.width:
            self.cam_x = -(screen_w - self.width) // 2
        else:
            alive = [t for t in targets if t.alive()]
            focus_x = sum(t.rect.centerx for t in alive) // len(alive) if alive else self.width // 2
            self.cam_x = max(0, min(focus_x - screen_w // 2, self.width - screen_w))

        if screen_h >= self.height:
            self.cam_y = -(screen_h - self.height) // 2
        else:
            alive = [t for t in targets if t.alive()]
            focus_y = sum(t.rect.centery for t in alive) // len(alive) if alive else self.height // 2
            self.cam_y = max(0, min(focus_y - screen_h // 2, self.height - screen_h))

    def draw(self, surface):
        surface.blit(self.image, (-self.cam_x, -self.cam_y))

    def draw_group(self, surface, group):
        for sprite in group:
            surface.blit(
                sprite.image,
                (sprite.rect.x - self.cam_x, sprite.rect.y - self.cam_y),
            )
