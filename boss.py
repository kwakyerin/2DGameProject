from pico2d import get_time, load_image


class Boss:
    SHEET_HEIGHT = 724
    IDLE_FRAME_TOP = 108
    IDLE_FRAME_SPLIT = 458
    IDLE_FRAME_BOTTOM = 568
    IDLE_FRAME_EDGES = (14, 289, 560, 826, 1094, 1370, 1629, 1893, 2162)
    # The lower flames extend left of the body in some frames.
    IDLE_LOWER_FRAME_EDGES = (14, 289, 560, 826, 1085, 1355, 1617, 1893, 2162)
    IDLE_FRAME_DURATION = 0.12
    IDLE_BANDS = (
        (IDLE_FRAME_TOP, IDLE_FRAME_SPLIT, IDLE_FRAME_EDGES),
        (IDLE_FRAME_SPLIT, IDLE_FRAME_BOTTOM, IDLE_LOWER_FRAME_EDGES),
    )
    RUN_BANDS = (
        (148, 400, (16, 334, 690, 1075, 1467, 1844, 2168)),
        (400, 520, (16, 334, 682, 1044, 1467, 1844, 2168)),
    )
    RUN_BODY_X = (178, 560, 960, 1370, 1735, 2060)
    RUN_BODY_Y = 298
    DASH_SPEED = 1200
    DASH_COOLDOWN = 1.4
    DRAW_SCALE = 0.90
    # The widest Idle flame extends 147 source pixels from the frame center.
    ARENA_EDGE_MARGIN = round(147 * DRAW_SCALE)
    DRAW_HEIGHT = round((IDLE_FRAME_BOTTOM - IDLE_FRAME_TOP) * DRAW_SCALE)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.direction = -1
        self.idle_image = load_image('Boss/Idle.png')
        self.run_image = load_image('Boss/Run.png')
        self.animation_started_at = get_time()
        self.next_dash_at = self.animation_started_at + self.DASH_COOLDOWN
        self.dash_start_x = x
        self.dash_end_x = x
        self.dash_duration = 0.0

    def update(self, character, arena_left, arena_right):
        now = get_time()
        if self.state == 'dash':
            if now >= self.animation_started_at + self.dash_duration:
                self.x = self.dash_end_x
                self.state = 'idle'
                self.animation_started_at = now
                self.next_dash_at = now + self.DASH_COOLDOWN
            else:
                elapsed = now - self.animation_started_at
                self.x = self.dash_start_x + self.direction * self.DASH_SPEED * elapsed
            return

        if now < self.next_dash_at:
            return

        left_end = arena_left + self.ARENA_EDGE_MARGIN
        right_end = arena_right - self.ARENA_EDGE_MARGIN
        if left_end >= right_end:
            return

        if self.x <= left_end:
            direction = 1
        elif self.x >= right_end:
            direction = -1
        elif character.x == self.x:
            return
        else:
            direction = -1 if character.x < self.x else 1

        self.state = 'dash'
        self.direction = direction
        self.animation_started_at = now
        self.dash_start_x = self.x
        self.dash_end_x = left_end if direction < 0 else right_end
        self.dash_duration = abs(self.dash_end_x - self.dash_start_x) / self.DASH_SPEED

    def draw(self):
        elapsed = get_time() - self.animation_started_at
        if self.state == 'dash':
            frame_count = len(self.RUN_BODY_X)
            frame = min(int(elapsed / self.dash_duration * frame_count), frame_count - 1)
            source_direction = -1 if frame == 0 else 1
            self._draw_pose(
                self.run_image, frame, self.RUN_BANDS,
                self.RUN_BODY_X[frame], self.RUN_BODY_Y, self.direction != source_direction,
            )
            return

        frame = int(elapsed / self.IDLE_FRAME_DURATION) % (len(self.IDLE_FRAME_EDGES) - 1)
        left, right = self.IDLE_FRAME_EDGES[frame:frame + 2]
        center_x = (left + right) / 2
        center_y = (self.IDLE_FRAME_TOP + self.IDLE_FRAME_BOTTOM) / 2
        self._draw_pose(self.idle_image, frame, self.IDLE_BANDS, center_x, center_y, self.direction > 0)

    def _draw_pose(self, image, frame, bands, center_x, center_y, flip):
        for top, bottom, edges in bands:
            left, right = edges[frame:frame + 2]
            draw_left = round((left - center_x) * self.DRAW_SCALE)
            draw_right = round((right - center_x) * self.DRAW_SCALE)
            draw_bottom = round((center_y - bottom) * self.DRAW_SCALE)
            draw_top = round((center_y - top) * self.DRAW_SCALE)
            offset_x = (draw_left + draw_right) / 2
            image.clip_composite_draw(
                left, self.SHEET_HEIGHT - bottom, right - left, bottom - top,
                0, 'h' if flip else '',
                self.x + (-offset_x if flip else offset_x),
                self.y + (draw_bottom + draw_top) / 2,
                draw_right - draw_left, draw_top - draw_bottom,
            )
