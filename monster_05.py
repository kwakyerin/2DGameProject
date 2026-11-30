from pico2d import get_time, load_image


class monster_05:
    IDLE_FRAME_LEFTS = (32, 294, 554, 808, 1062, 1318, 1583)
    IDLE_FRAME_BOTTOM = 30
    IDLE_FRAME_WIDTH = 176
    IDLE_FRAME_HEIGHT = 100
    IDLE_FRAME_DURATION = 0.12
    DRAW_WIDTH = 110
    DRAW_HEIGHT = round(DRAW_WIDTH * IDLE_FRAME_HEIGHT / IDLE_FRAME_WIDTH)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.idle_image = load_image('Monster_05/Idle.png')
        self.idle_started_at = get_time()

    def draw(self):
        elapsed = get_time() - self.idle_started_at
        frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
        self.idle_image.clip_draw(
            self.IDLE_FRAME_LEFTS[frame], self.IDLE_FRAME_BOTTOM,
            self.IDLE_FRAME_WIDTH, self.IDLE_FRAME_HEIGHT,
            self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
        )
