from pico2d import get_time, load_image


class monster_06:
    IDLE_FRAME_LEFTS = (21, 377, 737, 1092, 1445, 1809)
    IDLE_FRAME_BOTTOM = 164
    IDLE_FRAME_WIDTH = 340
    IDLE_FRAME_HEIGHT = 400
    IDLE_FRAME_DURATION = 0.12
    DRAW_WIDTH = 102
    DRAW_HEIGHT = 120

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.idle_image = load_image('Monster_06/Idle.png')
        self.animation_started_at = get_time()

    def draw(self):
        elapsed = get_time() - self.animation_started_at
        frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
        self.idle_image.clip_draw(
            self.IDLE_FRAME_LEFTS[frame], self.IDLE_FRAME_BOTTOM,
            self.IDLE_FRAME_WIDTH, self.IDLE_FRAME_HEIGHT,
            self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
        )
