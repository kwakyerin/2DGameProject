from pico2d import get_time, load_image


class Cloud:
    IDLE_FRAME_LEFTS = (47, 313, 578, 842, 1103, 1365, 1630, 1893)
    IDLE_FRAME_BOTTOM = 210
    IDLE_FRAME_WIDTH = 250
    IDLE_FRAME_HEIGHT = 304
    IDLE_FRAME_DURATION = 0.12
    DRAW_WIDTH = 100
    DRAW_HEIGHT = round(DRAW_WIDTH * IDLE_FRAME_HEIGHT / IDLE_FRAME_WIDTH)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.idle_image = load_image('monster/Cloud/Idle.png')
        self.idle_started_at = get_time()

    def draw(self):
        elapsed = get_time() - self.idle_started_at
        frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
        self.idle_image.clip_draw(
            self.IDLE_FRAME_LEFTS[frame], self.IDLE_FRAME_BOTTOM,
            self.IDLE_FRAME_WIDTH, self.IDLE_FRAME_HEIGHT,
            self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
        )
