from random import randint, sample, uniform

from pico2d import load_image, get_time
from collision import check_platform_collision

class eventmap:
    STAR_FRAME_LEFTS = (36, 282, 535, 810, 1090, 1360, 1621, 1870)
    STAR_FRAME_DELAY = 0.1
    STAR_DRAW_WIDTH = 68
    STAR_DRAW_HEIGHT = 73
    STAR_SCALE_RANGE = (0.7, 1.8)
    STAR_TRAVEL_X = 180
    STAR_TRAVEL_Y = 150
    STAR_WAIT_RANGE = (1.0, 4.0)
    TWINKLE_FRAME_COUNT = 8
    TWINKLE_FRAME_WIDTH = 271
    TWINKLE_FRAME_DELAY = 0.08
    TWINKLE_DRAW_WIDTH = 72
    TWINKLE_DRAW_HEIGHT = 80
    TWINKLE_SCALE_RANGE = (0.2, 1.0)
    TWINKLE_SPAWN_INTERVAL = 2.0

    def __init__(self):
        self.retained_colors = {}
        self.change_time = 0
        self.current_color = 1

        self.background=load_image('Event_Map/black_background.png')
        self.star = load_image('Effect/Star.png')
        self.twinkle = load_image('Effect/Star_02.png')
        
        self.Tile_01=load_image('Event_Map/Pink.png')
        self.Tile_02=load_image('Event_Map/Blue.png')
        self.Tile_03=load_image('Event_Map/Yellow.png')
        self.Tile_04=load_image('Map_03/purple_space/P_Tile_10.png')
        self.Tile_05=load_image('Map_03/gray_space/G_Tile_10.png')
        
        self.platforms = [
            {
                'image': self.Tile_01, 'color': 1,
                'x': 370, 'y': 50, 'width': 250, 'height': 130,
                'collision_width': 163, 'collision_height': 60,
                'collision_offset_x': 0, 'collision_offset_y': -33,
            },
            {
                'image': self.Tile_01, 'color': 1,
                'x': 130, 'y': 200, 'width': 250, 'height': 130,
                'collision_width': 163, 'collision_height': 60,
                'collision_offset_x': 0, 'collision_offset_y': -33,
            },
            {
                'image': self.Tile_01, 'color': 1,
                'x': 900, 'y': 500, 'width': 250, 'height': 130,
                'collision_width': 163, 'collision_height': 60,
                'collision_offset_x': 0, 'collision_offset_y': -33,
            },
            {
                'image': self.Tile_01, 'color': 1,
                'x': 200, 'y': 580, 'width': 250, 'height': 130,
                'collision_width': 163, 'collision_height': 60,
                'collision_offset_x': 0, 'collision_offset_y': -33,
            },
            {
                'image': self.Tile_02, 'color': 2,
                'x': 600, 'y': 250, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -18,
            },
            {
                'image': self.Tile_02, 'color': 2,
                'x': 10, 'y': 500, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -18,
            },
            {
                'image': self.Tile_02, 'color': 2,
                'x': 500, 'y': 660, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -18,
            },
            {
                'image': self.Tile_02, 'color': 2,
                'x': 350, 'y': 350, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -18,
            },
            {
                'image': self.Tile_02, 'color': 2,
                'x': 1000, 'y': 430, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -18,
            },
            {
                'image': self.Tile_03, 'color': 3,
                'x': 750, 'y': 200, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -20,
            },
            {
                'image': self.Tile_03, 'color': 3,
                'x': 1000, 'y': 600, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -20,
            },
            {
                'image': self.Tile_03, 'color': 3,
                'x': 350, 'y': 450, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -20,
            },
            {
                'image': self.Tile_03, 'color': 3,
                'x': 190, 'y': 660, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -20,
            },
            {
                'image': self.Tile_03, 'color': 3,
                'x': 370, 'y': 200, 'width': 200, 'height': 80,
                'collision_width': 165, 'collision_height': 60,
                'collision_offset_x': 5, 'collision_offset_y': -20,
            },
            {
                'image': self.Tile_04, 'color': None,
                'x': 0, 'y': 10, 'width': 500, 'height': 150,
                'collision_width': 480, 'collision_height': 50,
                'collision_offset_x': 0, 'collision_offset_y': -50,
            },
            {
                'image': self.Tile_05, 'color': None,
                'x': 1200, 'y': 10, 'width': 500, 'height': 150,
                'collision_width': 480, 'collision_height': 50,
                'collision_offset_x': 0, 'collision_offset_y': -50,
            },
        ]

        self.star_origin = None
        self.star_start_time = get_time()
        self.twinkles = []
        self.twinkle_start_time = self.star_start_time

    def change_color(self, color):
        if color == self.current_color:
            return

        self.change_time = get_time()
        self.retained_colors[self.current_color] = self.change_time + 1.0
        self.retained_colors.pop(color, None)
        self.current_color = color

    def _is_platform_active(self, platform):
        color = platform['color']
        return (
            color is None
            or color == self.current_color
            or color in self.retained_colors
        )

    def _get_platform_collision_box(self, platform):
        x = platform['x'] + platform['collision_offset_x']
        width = platform['collision_width']
        top = (
            platform['y'] + platform['height'] / 2
            + platform['collision_offset_y']
        )
        height = platform['collision_height']

        left = x - width / 2
        right = x + width / 2
        bottom = top - height
        return left, bottom, right, top

    def draw(self):
        self.update()

        self.background.draw(400,300)

        now = get_time()
        self._draw_twinkles(now)
        self._draw_shooting_star(now)

        for platform in self.platforms:
            if not self._is_platform_active(platform):
                continue

            platform['image'].draw(
                platform['x'], platform['y'],
                platform['width'], platform['height']
            )

    def _draw_shooting_star(self, now):
        if now < self.star_start_time:
            return

        if self.star_origin is None:
            scale = uniform(*self.STAR_SCALE_RANGE)
            width = round(self.STAR_DRAW_WIDTH * scale)
            height = round(self.STAR_DRAW_HEIGHT * scale)
            self.star_draw_size = (width, height)
            margin_x = max(40, (width + 1) // 2)
            margin_y = max(40, (height + 1) // 2)
            self.star_origin = (
                randint(margin_x + self.STAR_TRAVEL_X, 1100 - margin_x),
                randint(margin_y + self.STAR_TRAVEL_Y, 650 - margin_y),
            )
            self.star_start_time = now

        elapsed_frames = (now - self.star_start_time) / self.STAR_FRAME_DELAY
        star_frame = int(elapsed_frames)
        if star_frame >= len(self.STAR_FRAME_LEFTS):
            self.star_origin = None
            self.star_start_time = now + uniform(*self.STAR_WAIT_RANGE)
            return

        progress = elapsed_frames / len(self.STAR_FRAME_LEFTS)
        origin_x, origin_y = self.star_origin
        star_x = origin_x - self.STAR_TRAVEL_X * progress
        star_y = origin_y - self.STAR_TRAVEL_Y * progress
        self.star.clip_draw(
            self.STAR_FRAME_LEFTS[star_frame], 220, 280, 300,
            star_x, star_y, *self.star_draw_size,
        )

    def _spawn_twinkles(self):
        for cell in sample(range(6), randint(1, 6)):
            row, column = divmod(cell, 3)
            scale = uniform(*self.TWINKLE_SCALE_RANGE)
            width = round(self.TWINKLE_DRAW_WIDTH * scale)
            height = round(self.TWINKLE_DRAW_HEIGHT * scale)
            margin_x = max(40, (width + 1) // 2)
            margin_y = max(40, (height + 1) // 2)
            x = randint(1100 * column // 3 + margin_x, 1100 * (column + 1) // 3 - margin_x)
            y = randint(325 * row + margin_y, 325 * (row + 1) - margin_y)
            self.twinkles.append((x, y, width, height))

    def _draw_twinkles(self, now):
        if now < self.twinkle_start_time:
            return

        if not self.twinkles:
            self._spawn_twinkles()
            self.twinkle_start_time = now

        frame = int((now - self.twinkle_start_time) / self.TWINKLE_FRAME_DELAY)
        if frame >= self.TWINKLE_FRAME_COUNT:
            self.twinkles.clear()
            self.twinkle_start_time += self.TWINKLE_SPAWN_INTERVAL
            return

        for x, y, width, height in self.twinkles:
            self.twinkle.clip_draw(
                frame * self.TWINKLE_FRAME_WIDTH, 224, self.TWINKLE_FRAME_WIDTH, 300,
                x, y, width, height,
            )

    def update(self):
        now = get_time()
        expired_colors = [
            color
            for color, expiry_time in self.retained_colors.items()
            if now >= expiry_time
        ]
        for color in expired_colors:
            del self.retained_colors[color]

    def resolve_character_collision(self, character, previous_x, previous_y):
        self.update()
        character.on_ground = False

        for platform in self.platforms:
            if not self._is_platform_active(platform):
                continue

            box = self._get_platform_collision_box(platform)
            if check_platform_collision(character, box, previous_x, previous_y):
                break
