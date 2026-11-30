from bisect import bisect_right

from pico2d import get_time, load_image
from collision import CHARACTER_HALF_HEIGHT, CHARACTER_HALF_WIDTH


class monster_05:
    MAX_HEALTH = 5
    IDLE_FRAME_LEFTS = (32, 294, 554, 808, 1062, 1318, 1583)
    IDLE_FRAME_BOTTOM = 30
    IDLE_FRAME_WIDTH = 176
    IDLE_FRAME_HEIGHT = 100
    IDLE_FRAME_DURATION = 0.12
    HURT_FRAME_LEFTS = (31, 294, 550, 805, 1064, 1328)
    HURT_FRAME_BOTTOM = 16
    HURT_FRAME_WIDTH = 180
    HURT_FRAME_HEIGHT = 128
    HURT_FRAME_DURATION = 0.08
    HURT_SHEET_HEIGHT = 160
    # Retain the intact impact marks and omit the already-cut marks in the PNG.
    HURT_FRAME_SLICES = {
        1: ((294, 16, 418, 44), (444, 16, 474, 33),
            (438, 33, 474, 44), (294, 44, 474, 144)),
        2: ((550, 16, 654, 43), (682, 16, 730, 30),
            (676, 30, 730, 43), (550, 43, 730, 144)),
    }
    DEATH_FRAME_LEFTS = (34, 296, 556, 803, 1062, 1320, 1587)
    DEATH_FRAME_DURATION = 0.12
    TILE_SIZE = 50
    ATTACK_RANGE_X = 20 * TILE_SIZE
    ATTACK_RANGE_Y = TILE_SIZE
    ATTACK_FRAME_WIDTH = 256
    ATTACK_FRAME_BOTTOM = 20
    ATTACK_FRAME_HEIGHT = 120
    ATTACK_BODY_X = (129, 151, 189, 219, 191, 152)
    # Two windup frames, three dash frames, and one recovery frame.
    ATTACK_FRAME_END_TIMES = (0.12, 0.24, 0.48, 0.72, 0.96, 1.08)
    ATTACK_WINDUP = ATTACK_FRAME_END_TIMES[1]
    ATTACK_DASH_DURATION = ATTACK_FRAME_END_TIMES[4] - ATTACK_WINDUP
    ATTACK_INTERVAL = 1.6
    DASH_HALF_WIDTH = 28
    DASH_HALF_HEIGHT = 20
    DRAW_WIDTH = 110
    DRAW_SCALE = DRAW_WIDTH / IDLE_FRAME_WIDTH
    DRAW_HEIGHT = round(IDLE_FRAME_HEIGHT * DRAW_SCALE)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.health = self.MAX_HEALTH
        self.idle_image = load_image('Monster_05/Idle.png')
        self.hurt_image = load_image('Monster_05/Hurt.png')
        self.death_image = load_image('Monster_05/Die.png')
        self.attack_image = load_image('Monster_05/Attack.png')
        self.animation_started_at = get_time()
        self.next_attack_at = self.animation_started_at
        self.attack_direction = 1
        self.dash_target = None
        self.dash_progress = 0
        self.dash_start = None
        self.dash_hit = False

    def _take_hit(self):
        self.health -= 1
        self.state = 'death' if self.health == 0 else 'hurt'
        self.animation_started_at = get_time()
        self.dash_start = None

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
        self.dash_start = None
        if self.state == 'attack':
            if self.ATTACK_WINDUP <= elapsed and self.dash_progress < 1:
                if self.dash_target is None:
                    self.dash_target = (character.x, character.y)
                    distance_x = character.x - self.x
                    if distance_x:
                        self.attack_direction = -1 if distance_x < 0 else 1

                progress = min(
                    1, (elapsed - self.ATTACK_WINDUP) / self.ATTACK_DASH_DURATION
                )
                step = (progress - self.dash_progress) / (1 - self.dash_progress)
                target_x, target_y = self.dash_target
                self.dash_start = (self.x, self.y)
                self.x += (target_x - self.x) * step
                self.y += (target_y - self.y) * step
                self.dash_progress = progress
            if elapsed >= self.ATTACK_FRAME_END_TIMES[-1]:
                self.state = 'idle'
                self.animation_started_at = now
            return

        if (
            self.state == 'hurt'
            and elapsed >= len(self.HURT_FRAME_LEFTS) * self.HURT_FRAME_DURATION
        ):
            self.state = 'idle'
            self.animation_started_at = now
        elif (
            self.state == 'death'
            and elapsed >= len(self.DEATH_FRAME_LEFTS) * self.DEATH_FRAME_DURATION
        ):
            self.state = 'dead'

        if self.state == 'idle' and now >= self.next_attack_at:
            distance_x = character.x - self.x
            if (
                abs(distance_x) <= self.ATTACK_RANGE_X
                and abs(character.y - self.y) <= self.ATTACK_RANGE_Y
            ):
                self.state = 'attack'
                self.animation_started_at = now
                self.next_attack_at = now + self.ATTACK_INTERVAL
                self.attack_direction = -1 if distance_x < 0 else 1
                self.dash_target = None
                self.dash_progress = 0
                self.dash_hit = False

    def dash_hits(self, character):
        if self.dash_start is None or self.dash_hit:
            return False

        x, y = self.dash_start
        dx, dy = self.x - x, self.y - y
        span = dx * dx + dy * dy
        if span:
            fraction = ((character.x - x) * dx + (character.y - y) * dy) / span
            fraction = max(0, min(1, fraction))
            x += dx * fraction
            y += dy * fraction

        self.dash_hit = (
            abs(character.x - x) <= CHARACTER_HALF_WIDTH + self.DASH_HALF_WIDTH
            and abs(character.y - y) <= CHARACTER_HALF_HEIGHT + self.DASH_HALF_HEIGHT
        )
        return self.dash_hit

    def leave_stage(self):
        self.dash_start = None
        if self.state == 'attack':
            self.state = 'idle'
            self.animation_started_at = get_time()

    def draw(self):
        if self.state == 'dead':
            return

        elapsed = get_time() - self.animation_started_at
        if self.state == 'attack':
            self._draw_attack(elapsed)
            return

        if self.state == 'death':
            frame = min(
                int(elapsed / self.DEATH_FRAME_DURATION), len(self.DEATH_FRAME_LEFTS) - 1
            )
            self.death_image.clip_draw(
                self.DEATH_FRAME_LEFTS[frame], self.IDLE_FRAME_BOTTOM,
                self.IDLE_FRAME_WIDTH, self.IDLE_FRAME_HEIGHT,
                self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
            )
            return

        if self.state == 'hurt':
            frame = min(
                int(elapsed / self.HURT_FRAME_DURATION), len(self.HURT_FRAME_LEFTS) - 1
            )
            self._draw_hurt(frame)
            return

        frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
        self.idle_image.clip_draw(
            self.IDLE_FRAME_LEFTS[frame], self.IDLE_FRAME_BOTTOM,
            self.IDLE_FRAME_WIDTH, self.IDLE_FRAME_HEIGHT,
            self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
        )

    def _draw_attack(self, elapsed):
        frame = min(
            bisect_right(self.ATTACK_FRAME_END_TIMES, elapsed), len(self.ATTACK_BODY_X) - 1
        )
        offset_x = self.ATTACK_FRAME_WIDTH / 2 - self.ATTACK_BODY_X[frame]
        self.attack_image.clip_composite_draw(
            frame * self.ATTACK_FRAME_WIDTH, self.ATTACK_FRAME_BOTTOM,
            self.ATTACK_FRAME_WIDTH, self.ATTACK_FRAME_HEIGHT,
            0, 'h' if self.attack_direction < 0 else '',
            self.x + offset_x * self.DRAW_SCALE * self.attack_direction, self.y,
            round(self.ATTACK_FRAME_WIDTH * self.DRAW_SCALE),
            round(self.ATTACK_FRAME_HEIGHT * self.DRAW_SCALE),
        )

    def _draw_hurt(self, frame):
        left = self.HURT_FRAME_LEFTS[frame]
        right = left + self.HURT_FRAME_WIDTH
        bottom = self.HURT_SHEET_HEIGHT - self.HURT_FRAME_BOTTOM
        top = bottom - self.HURT_FRAME_HEIGHT
        center_x, center_y = (left + right) / 2, (top + bottom) / 2
        slices = self.HURT_FRAME_SLICES.get(frame, ((left, top, right, bottom),))
        for left, top, right, bottom in slices:
            draw_left = round((left - center_x) * self.DRAW_SCALE)
            draw_right = round((right - center_x) * self.DRAW_SCALE)
            draw_bottom = round((center_y - bottom) * self.DRAW_SCALE)
            draw_top = round((center_y - top) * self.DRAW_SCALE)
            self.hurt_image.clip_draw(
                left, self.HURT_SHEET_HEIGHT - bottom, right - left, bottom - top,
                self.x + (draw_left + draw_right) / 2,
                self.y + (draw_bottom + draw_top) / 2,
                draw_right - draw_left, draw_top - draw_bottom,
            )
