import json
from pathlib import Path
import pygame
import global_data as gd
pygame.init()


class LevelMap:

    def __init__(self, map_folder: str = "graphics/Map1", tile_size: int = 16):
        map_dir = Path(map_folder)
        data_path = next(map_dir.rglob("data.json"))
        level_dir = data_path.parent

        with open(data_path) as f:
            self.data = json.load(f)

        # Get level dimensions from data.json
        self.width = self.data["width"]
        self.height = self.data["height"]

        # Create a blank transparent surface and draw ONLY colored tile layers
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # LDtk lists layers top-to-bottom in data.json, so reverse to draw bottom-to-top
        layers = self.data.get("layers", [])
        for layer_filename in reversed(layers):
            # Skip IntGrid / collision PNGs so dark brown boxes aren't drawn
            if "intgrid" in layer_filename.lower() or "collision" in layer_filename.lower():
                continue

            layer_path = level_dir / layer_filename
            if layer_path.exists():
                layer_img = pygame.image.load(str(layer_path)).convert_alpha()
                self.image.blit(layer_img, (0, 0))

        # Extract Player Spawns from LDtk entities
        entities = self.data.get("entities", {})
        player_spawns = entities.get("Player", [])
        self.p1_spawn = (
            (player_spawns[0]["x"], player_spawns[0]["y"])
            if len(player_spawns) > 0
            else (150, 100)
        )
        self.p2_spawn = (
            (player_spawns[1]["x"], player_spawns[1]["y"])
            if len(player_spawns) > 1
            else (650, 100)
        )
        # Load CSV IntGrid Collisions
        self.walls = []
        csv_files = list(level_dir.glob("*.csv"))
        if csv_files:
            with open(csv_files[0]) as f:
                for row_idx, line in enumerate(f):
                    for col_idx, val in enumerate(line.strip().split(",")):
                        if val == "1":  # '1' = solid wall
                            self.walls.append(
                                pygame.Rect(
                                    col_idx * tile_size,
                                    row_idx * tile_size,
                                    tile_size,
                                    tile_size,
                                )
                            )

        self.cam_x = 0
        self.cam_y = 0

    def update_camera(self, targets: list, screen_w: int, screen_h: int):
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

    def draw(self, surface: pygame.Surface):
        surface.blit(self.image, (-self.cam_x, -self.cam_y))

    def draw_group(self, surface: pygame.Surface, group: pygame.sprite.Group):
        for sprite in group:
            surface.blit(
                sprite.image,
                (sprite.rect.x - self.cam_x, sprite.rect.y - self.cam_y),
            )
