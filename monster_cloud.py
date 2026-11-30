from math import hypot
from random import choice, uniform

from pico2d import get_time, load_image
from collision import CHARACTER_HALF_HEIGHT, CHARACTER_HALF_WIDTH


class Cloud:
    MAX_HEALTH = 5
    IDLE_FRAME_LEFTS = (47, 313, 578, 842, 1103, 1365, 1630, 1893)
    IDLE_FRAME_BOTTOM = 210
    IDLE_FRAME_WIDTH = 250
    IDLE_FRAME_HEIGHT = 304
    IDLE_FRAME_DURATION = 0.12
    HURT_FRAME_EDGES = (35, 296, 552, 799, 1082, 1359, 1632, 1904, 2166)
    HURT_FRAME_COUNT = len(HURT_FRAME_EDGES) - 1
    HURT_SHEET_HEIGHT = 724
    HURT_FRAME_TOP = 190
    HURT_FRAME_BOTTOM = 534
    # The first poses overlap horizontally in the sheet. Split their crops
    # into row bands so impact marks stay with their own pose.
    HURT_FRAME_SLICES = {
        0: ((35, 190, 280, 330), (35, 330, 296, 534)),
        1: ((296, 190, 552, 284), (280, 284, 552, 330), (296, 330, 552, 534)),
        2: ((552, 190, 799, 450), (552, 450, 840, 501), (552, 501, 799, 534)),
        3: ((799, 190, 1082, 450), (840, 450, 1082, 534)),
    }
    HURT_FRAME_DURATION = 0.08
    DEATH_FRAME_EDGES = (35, 292, 567, 828, 1097, 1360, 1626, 1904, 2166)
    DEATH_FRAME_COUNT = len(DEATH_FRAME_EDGES) - 1
    DEATH_FRAME_BOTTOM = 210
    DEATH_FRAME_HEIGHT = 304
    DEATH_FRAME_DURATION = 0.12
    TILE_SIZE = 50
    ATTACK_RANGE_X = 10 * TILE_SIZE
    ATTACK_RANGE_Y = TILE_SIZE
    ATTACK_FRAME_EDGES = (44, 305, 569, 833, 1098, 1363, 1629, 1896, 2154)
    ATTACK_FRAME_COUNT = len(ATTACK_FRAME_EDGES) - 1
    ATTACK_FRAME_SLICES = {
        2: ((569, 190, 800, 330), (569, 330, 833, 534)),
        3: ((800, 190, 1098, 330), (833, 330, 1098, 534)),
    }
    ATTACK_FRAME_DURATION = 0.1
    ATTACK_RELEASE_FRAME = 3
    ATTACK_INTERVAL = 1.6
    TELEPORT_INTERVAL_RANGE = (3.0, 6.0)
    TELEPORT_DISTANCE = 110
    TELEPORT_FRAME_EDGES = (41, 388, 736, 1082, 1468, 1815, 2168)
    TELEPORT_FRAME_COUNT = len(TELEPORT_FRAME_EDGES) - 1
    TELEPORT_FRAME_BOTTOM = 74
    TELEPORT_FRAME_HEIGHT = 585
    TELEPORT_FRAME_DURATION = 0.11
    TELEPORT_MOVE_FRAME = 3
    TELEPORT_BODY_WIDTH = 300
    WATER_FRAMES = (
        (54, 263, 243, 208),
        (357, 232, 195, 230),
        (615, 232, 190, 241),
        (881, 277, 233, 169),
        (1190, 275, 209, 153),
        (1475, 278, 181, 130),
        (1742, 283, 147, 110),
        (1991, 278, 113, 93),
    )
    WATER_FRAME_DURATION = 0.23
    WATER_SPEED = 320
    WATER_DRAW_SCALE = 0.19
    WATER_HIT_RADIUS = 14
    DRAW_WIDTH = 100
    DRAW_HEIGHT = round(DRAW_WIDTH * IDLE_FRAME_HEIGHT / IDLE_FRAME_WIDTH)

    def __init__(self, x, y, screen_width=1100, screen_height=650):
        self.x = x
        self.y = y
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.idle_image = load_image('monster/Cloud/Idle.png')
        self.hurt_image = load_image('monster/Cloud/Hurt.png')
        self.death_image = load_image('monster/Cloud/Die.png')
        self.attack_image = load_image('monster/Cloud/Attack.png')
        self.teleport_image = load_image('monster/Cloud/Teleport.png')
        self.water_image = load_image('monster/Cloud/Water.png')
        self.health = self.MAX_HEALTH
        self.state = 'idle'
        self.animation_started_at = get_time()
        self.direction = -1
        self.next_attack_at = self.animation_started_at
        self.attack_target = None
        self.next_teleport_at = None
        self.teleport_moved = False
        self.water_shots = []

    def _take_hit(self):
        self.health -= 1
        self.state = 'death' if self.health == 0 else 'hurt'
        self.animation_started_at = get_time()
        self.attack_target = None

    def hit_by(self, character):
        distance_x = self.x - character.x
        if (
            self.health == 0
            or distance_x * character.dir <= 0
            or abs(distance_x) > 85
            or abs(self.y - character.y) > 80
        ):
            return False

        self._take_hit()
        return True

    def hit_by_fire_attack(self, x, y, projectile_width, projectile_height):
        if (
            self.health == 0
            or abs(self.x - x) > (self.DRAW_WIDTH + projectile_width) / 2
            or abs(self.y - y) > (self.DRAW_HEIGHT + projectile_height) / 2
        ):
            return False

        self._take_hit()
        return True

    def update(self, character, _stage):
        now = get_time()
        elapsed = now - self.animation_started_at
        if self.next_teleport_at is None:
            self.next_teleport_at = now + uniform(*self.TELEPORT_INTERVAL_RANGE)

        if (
            self.state == 'death'
            and elapsed >= self.DEATH_FRAME_COUNT * self.DEATH_FRAME_DURATION
        ):
            self.state = 'dead'

        if self.state == 'teleport':
            if (
                not self.teleport_moved
                and elapsed >= self.TELEPORT_MOVE_FRAME * self.TELEPORT_FRAME_DURATION
            ):
                self._teleport_next_to(character)
                self.teleport_moved = True
            if elapsed >= self.TELEPORT_FRAME_COUNT * self.TELEPORT_FRAME_DURATION:
                self.state = 'idle'
                self.animation_started_at = now
            return

        if self.state == 'attack':
            if (
                self.attack_target is not None
                and elapsed >= self.ATTACK_RELEASE_FRAME * self.ATTACK_FRAME_DURATION
            ):
                self._fire_water()
            if elapsed >= self.ATTACK_FRAME_COUNT * self.ATTACK_FRAME_DURATION:
                self.state = 'idle'
                self.animation_started_at = now
            return

        if (
            self.state == 'hurt'
            and elapsed >= self.HURT_FRAME_COUNT * self.HURT_FRAME_DURATION
        ):
            self.state = 'idle'
            self.animation_started_at = now

        if self.state != 'idle':
            return
        if now >= self.next_teleport_at:
            self.state = 'teleport'
            self.animation_started_at = now
            self.teleport_moved = False
            self.next_teleport_at = now + uniform(*self.TELEPORT_INTERVAL_RANGE)
            return
        if now < self.next_attack_at:
            return
        distance_x = character.x - self.x
        if (
            abs(distance_x) <= self.ATTACK_RANGE_X
            and abs(character.y - self.y) <= self.ATTACK_RANGE_Y
        ):
            self.direction = -1 if distance_x < 0 else 1
            self.attack_target = (character.x, character.y)
            self.state = 'attack'
            self.animation_started_at = now
            self.next_attack_at = now + self.ATTACK_INTERVAL

    def _teleport_next_to(self, character):
        margin_x = self.DRAW_WIDTH / 2
        positions = [
            x for x in (
                character.x - self.TELEPORT_DISTANCE,
                character.x + self.TELEPORT_DISTANCE,
            )
            if margin_x <= x <= self.screen_width - margin_x
        ]
        if not positions:
            return

        self.x = choice(positions)
        margin_y = self.DRAW_HEIGHT / 2
        self.y = max(margin_y, min(character.y, self.screen_height - margin_y))
        self.direction = 1 if self.x < character.x else -1

    def _fire_water(self):
        target_x, target_y = self.attack_target
        # Keep the muzzle behind the target when the player is very close.
        x = self.x + self.direction * min(24, abs(target_x - self.x) / 2)
        y = self.y - 24
        dx, dy = target_x - x, target_y - y
        distance = hypot(dx, dy)
        if distance:
            dx, dy = dx / distance, dy / distance
        else:
            dx, dy = self.direction, 0
        self.water_shots.append({
            'x': x, 'y': y, 'dx': dx, 'dy': dy,
            'fired_at': None, 'age': 0,
        })
        self.attack_target = None

    def update_water(self, character, is_invincible):
        now = get_time()
        duration = len(self.WATER_FRAMES) * self.WATER_FRAME_DURATION
        active_shots = []
        for shot in self.water_shots:
            if shot['fired_at'] is None:
                shot['fired_at'] = now
                active_shots.append(shot)
                continue
            age = min(now - shot['fired_at'], duration)
            dx, dy = shot['dx'], shot['dy']
            target_x = character.x - shot['x']
            target_y = character.y - shot['y']
            closest = max(
                shot['age'] * self.WATER_SPEED,
                min(age * self.WATER_SPEED, target_x * dx + target_y * dy),
            )
            if (
                abs(target_x - closest * dx) <= CHARACTER_HALF_WIDTH + self.WATER_HIT_RADIUS
                and abs(target_y - closest * dy) <= CHARACTER_HALF_HEIGHT + self.WATER_HIT_RADIUS
            ):
                if not is_invincible:
                    character.hurt()
                continue
            if age < duration:
                shot['age'] = age
                active_shots.append(shot)
        self.water_shots = active_shots

    def leave_stage(self):
        self.water_shots.clear()
        self.attack_target = None
        self.next_teleport_at = None
        if self.state in ('attack', 'teleport'):
            self.state = 'idle'
            self.animation_started_at = get_time()

    def draw(self):
        self._draw_water()
        if self.state == 'dead':
            return

        elapsed = get_time() - self.animation_started_at
        if self.state == 'teleport':
            frame = min(
                int(elapsed / self.TELEPORT_FRAME_DURATION), self.TELEPORT_FRAME_COUNT - 1
            )
            left, right = self.TELEPORT_FRAME_EDGES[frame:frame + 2]
            width = right - left
            scale = self.DRAW_WIDTH / self.TELEPORT_BODY_WIDTH
            self.teleport_image.clip_composite_draw(
                left, self.TELEPORT_FRAME_BOTTOM, width, self.TELEPORT_FRAME_HEIGHT,
                0, 'h' if self.direction > 0 else '',
                self.x, self.y, round(width * scale), round(self.TELEPORT_FRAME_HEIGHT * scale),
            )
            return

        if self.state == 'death':
            frame = min(
                int(elapsed / self.DEATH_FRAME_DURATION), self.DEATH_FRAME_COUNT - 1
            )
            left, right = self.DEATH_FRAME_EDGES[frame:frame + 2]
            width = right - left
            scale = self.DRAW_WIDTH / self.IDLE_FRAME_WIDTH
            self.death_image.clip_composite_draw(
                left, self.DEATH_FRAME_BOTTOM, width, self.DEATH_FRAME_HEIGHT,
                0, 'h' if self.direction > 0 else '',
                self.x, self.y, round(width * scale), round(self.DEATH_FRAME_HEIGHT * scale),
            )
            return

        if self.state == 'hurt':
            frame = min(
                int(elapsed / self.HURT_FRAME_DURATION), self.HURT_FRAME_COUNT - 1
            )
            self._draw_pose(self.hurt_image, self.HURT_FRAME_EDGES, self.HURT_FRAME_SLICES, frame)
            return

        if self.state == 'attack':
            frame = min(
                int(elapsed / self.ATTACK_FRAME_DURATION), self.ATTACK_FRAME_COUNT - 1
            )
            self._draw_pose(self.attack_image, self.ATTACK_FRAME_EDGES, self.ATTACK_FRAME_SLICES, frame)
            return

        frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
        self.idle_image.clip_composite_draw(
            self.IDLE_FRAME_LEFTS[frame], self.IDLE_FRAME_BOTTOM,
            self.IDLE_FRAME_WIDTH, self.IDLE_FRAME_HEIGHT,
            0, 'h' if self.direction > 0 else '',
            self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
        )

    def _draw_pose(self, image, frame_edges, frame_slices, frame):
        left, right = frame_edges[frame:frame + 2]
        top, bottom = self.HURT_FRAME_TOP, self.HURT_FRAME_BOTTOM
        center_x, center_y = (left + right) / 2, (top + bottom) / 2
        scale = self.DRAW_WIDTH / self.IDLE_FRAME_WIDTH
        flip = 'h' if self.direction > 0 else ''
        slices = frame_slices.get(frame, ((left, top, right, bottom),))
        for left, top, right, bottom in slices:
            draw_left = round((left - center_x) * scale)
            draw_right = round((right - center_x) * scale)
            draw_bottom = round((center_y - bottom) * scale)
            draw_top = round((center_y - top) * scale)
            image.clip_composite_draw(
                left, self.HURT_SHEET_HEIGHT - bottom, right - left, bottom - top,
                0, flip,
                self.x - self.direction * (draw_left + draw_right) / 2,
                self.y + (draw_bottom + draw_top) / 2,
                draw_right - draw_left, draw_top - draw_bottom,
            )

    def _draw_water(self):
        for shot in self.water_shots:
            frame = int(shot['age'] / self.WATER_FRAME_DURATION)
            left, bottom, width, height = self.WATER_FRAMES[frame]
            distance = shot['age'] * self.WATER_SPEED
            self.water_image.clip_composite_draw(
                left, bottom, width, height, 0, 'h' if shot['dx'] > 0 else '',
                shot['x'] + shot['dx'] * distance, shot['y'] + shot['dy'] * distance,
                round(width * self.WATER_DRAW_SCALE), round(height * self.WATER_DRAW_SCALE),
            )
