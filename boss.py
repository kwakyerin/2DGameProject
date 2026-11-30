from pico2d import get_time, load_image


class Boss:
    IDLE_SHEET_HEIGHT = 724
    IDLE_FRAME_TOP = 108
    IDLE_FRAME_SPLIT = 458
    IDLE_FRAME_BOTTOM = 568
    IDLE_FRAME_EDGES = (14, 289, 560, 826, 1094, 1370, 1629, 1893, 2162)
    # The lower flames extend left of the body in some frames.
    IDLE_LOWER_FRAME_EDGES = (14, 289, 560, 826, 1085, 1355, 1617, 1893, 2162)
    IDLE_FRAME_DURATION = 0.12
    DRAW_SCALE = 0.68
    DRAW_HEIGHT = round((IDLE_FRAME_BOTTOM - IDLE_FRAME_TOP) * DRAW_SCALE)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.idle_image = load_image('Boss/Idle.png')
        self.animation_started_at = get_time()

    def draw(self):
        elapsed = get_time() - self.animation_started_at
        frame = int(elapsed / self.IDLE_FRAME_DURATION) % (len(self.IDLE_FRAME_EDGES) - 1)
        left, right = self.IDLE_FRAME_EDGES[frame:frame + 2]
        center_x = (left + right) / 2
        center_y = (self.IDLE_FRAME_TOP + self.IDLE_FRAME_BOTTOM) / 2
        bands = (
            (self.IDLE_FRAME_TOP, self.IDLE_FRAME_SPLIT, self.IDLE_FRAME_EDGES),
            (self.IDLE_FRAME_SPLIT, self.IDLE_FRAME_BOTTOM, self.IDLE_LOWER_FRAME_EDGES),
        )
        for top, bottom, edges in bands:
            left, right = edges[frame:frame + 2]
            draw_left = round((left - center_x) * self.DRAW_SCALE)
            draw_right = round((right - center_x) * self.DRAW_SCALE)
            draw_bottom = round((center_y - bottom) * self.DRAW_SCALE)
            draw_top = round((center_y - top) * self.DRAW_SCALE)
            self.idle_image.clip_draw(
                left, self.IDLE_SHEET_HEIGHT - bottom, right - left, bottom - top,
                self.x + (draw_left + draw_right) / 2,
                self.y + (draw_bottom + draw_top) / 2,
                draw_right - draw_left, draw_top - draw_bottom,
            )
