from pico2d import get_time, load_image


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
        self.animation_started_at = get_time()

    def _take_hit(self):
        self.health -= 1
        self.state = 'death' if self.health == 0 else 'hurt'
        self.animation_started_at = get_time()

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

    def update(self, _character, _stage):
        now = get_time()
        elapsed = now - self.animation_started_at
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

    def draw(self):
        if self.state == 'dead':
            return

        elapsed = get_time() - self.animation_started_at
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
