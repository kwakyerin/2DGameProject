from pico2d import get_time, load_image


class Cloud:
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
    DRAW_WIDTH = 100
    DRAW_HEIGHT = round(DRAW_WIDTH * IDLE_FRAME_HEIGHT / IDLE_FRAME_WIDTH)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.idle_image = load_image('monster/Cloud/Idle.png')
        self.hurt_image = load_image('monster/Cloud/Hurt.png')
        self.state = 'idle'
        self.animation_started_at = get_time()

    def _start_hurt(self):
        self.state = 'hurt'
        self.animation_started_at = get_time()

    def hit_by(self, character):
        distance_x = self.x - character.x
        if (
            distance_x * character.dir <= 0
            or abs(distance_x) > 85
            or abs(self.y - character.y) > 80
        ):
            return False

        self._start_hurt()
        return True

    def hit_by_fire_attack(self, x, y, projectile_width, projectile_height):
        if (
            abs(self.x - x) > (self.DRAW_WIDTH + projectile_width) / 2
            or abs(self.y - y) > (self.DRAW_HEIGHT + projectile_height) / 2
        ):
            return False

        self._start_hurt()
        return True

    def update(self, _character, _stage):
        now = get_time()
        if (
            self.state == 'hurt'
            and now - self.animation_started_at
            >= self.HURT_FRAME_COUNT * self.HURT_FRAME_DURATION
        ):
            self.state = 'idle'
            self.animation_started_at = now

    def draw(self):
        elapsed = get_time() - self.animation_started_at
        if self.state == 'hurt':
            frame = min(
                int(elapsed / self.HURT_FRAME_DURATION), self.HURT_FRAME_COUNT - 1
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
        left, right = self.HURT_FRAME_EDGES[frame:frame + 2]
        top, bottom = self.HURT_FRAME_TOP, self.HURT_FRAME_BOTTOM
        center_x, center_y = (left + right) / 2, (top + bottom) / 2
        scale = self.DRAW_WIDTH / self.IDLE_FRAME_WIDTH
        slices = self.HURT_FRAME_SLICES.get(frame, ((left, top, right, bottom),))
        for left, top, right, bottom in slices:
            draw_left = round((left - center_x) * scale)
            draw_right = round((right - center_x) * scale)
            draw_bottom = round((center_y - bottom) * scale)
            draw_top = round((center_y - top) * scale)
            self.hurt_image.clip_draw(
                left, self.HURT_SHEET_HEIGHT - bottom, right - left, bottom - top,
                self.x + (draw_left + draw_right) / 2,
                self.y + (draw_bottom + draw_top) / 2,
                draw_right - draw_left, draw_top - draw_bottom,
            )
