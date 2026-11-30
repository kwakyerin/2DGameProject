from math import cos, tau

from pico2d import get_time, load_image


class UI:
    HEART_COUNT = 5
    HEART_SIZE = 72
    HEART_SPACING = 8
    PANEL_WIDTH = 390
    PANEL_HEIGHT = 130
    PANEL_LEFT_MARGIN = -70
    PANEL_TOP_MARGIN = 20
    PINK_SLOT_X_RATIO = 0.32
    PINK_SLOT_Y_RATIO = 0.50
    PINK_IMAGE_SIZE = 90
    COOLDOWN_START_OPACITY = 0.15
    COOLDOWN_END_OPACITY = 0.65
    LOCK_IMAGE_SIZE = 64
    BLUE_SLOT_X_RATIO = 0.50
    BLUE_IMAGE_WIDTH = 78
    BLUE_IMAGE_HEIGHT = 80
    BLUE_X_OFFSET = 2
    BLUE_Y_OFFSET = -3
    YELLOW_SLOT_X_RATIO = 0.70
    YELLOW_IMAGE_WIDTH = 78
    YELLOW_IMAGE_HEIGHT = 84
    YELLOW_Y_OFFSET = -2
    RIGHT_MARGIN = 20
    TOP_MARGIN = 20
    NEXT_WIDTH = 180
    NEXT_HEIGHT = 120
    NEXT_BOTTOM_MARGIN = 20
    NEXT_BLINK_PERIOD = 1.2
    SCREEN_WIDTH = 1100
    SCREEN_HEIGHT = 670

    def __init__(self):
        self.panel_image = load_image('UI/UI.png')
        self.pink_image = load_image('UI/Pink.png')
        self.blue_image = load_image('UI/Blue.png')
        self.yellow_image = load_image('UI/Yellow.png')
        self.lock_image = load_image('UI/Lock.png')
        self.full_heart_image = load_image('UI/Heart_01.png')
        self.empty_heart_image = load_image('UI/Heart_02.png')
        self.next_image = load_image('UI/Next.png')
        self.next_visible_since = None
        self.lost_hearts = 0
        self.was_hurt = False

    def update(self, is_hurt):
        if is_hurt and not self.was_hurt:
            self.lose_heart()
        self.was_hurt = is_hurt

    def lose_heart(self):
        self.lost_hearts = min(self.HEART_COUNT, self.lost_hearts + 1)

    def heal(self):
        self.lost_hearts = max(0, self.lost_hearts - 1)

    def restore_health(self):
        self.lost_hearts = 0
        self.was_hurt = False

    def _draw_profile(
        self, image, x, y, width, height, progress, is_unlocked
    ):
        if not is_unlocked:
            image.draw(x, y, width, height)
            self.lock_image.draw(
                x, y, self.LOCK_IMAGE_SIZE, self.LOCK_IMAGE_SIZE
            )
            return

        progress = max(0, min(1, progress))
        opacity = (
            1
            if progress >= 1
            else self.COOLDOWN_START_OPACITY
            + (
                self.COOLDOWN_END_OPACITY
                - self.COOLDOWN_START_OPACITY
            ) * progress
        )
        image.opacify(opacity)
        image.draw(x, y, width, height)
        image.opacify(1)

    def draw(self, cooldown_progress=None, unlocked_colors=None):
        cooldown_progress = cooldown_progress or {}
        if unlocked_colors is None:
            unlocked_colors = ('pink', 'blue', 'yellow')
        panel_x = self.PANEL_LEFT_MARGIN + self.PANEL_WIDTH / 2
        panel_y = (
            self.SCREEN_HEIGHT
            - self.PANEL_TOP_MARGIN
            - self.PANEL_HEIGHT / 2
        )
        self.panel_image.draw(
            panel_x,
            panel_y,
            self.PANEL_WIDTH,
            self.PANEL_HEIGHT,
        )
        panel_left = panel_x - self.PANEL_WIDTH / 2
        panel_top = self.SCREEN_HEIGHT - self.PANEL_TOP_MARGIN
        pink_x = (
            panel_left + self.PANEL_WIDTH * self.PINK_SLOT_X_RATIO
        )
        pink_y = (
            panel_top - self.PANEL_HEIGHT * self.PINK_SLOT_Y_RATIO
        )
        self._draw_profile(
            self.pink_image,
            pink_x,
            pink_y,
            self.PINK_IMAGE_SIZE,
            self.PINK_IMAGE_SIZE,
            cooldown_progress.get('pink', 1),
            'pink' in unlocked_colors,
        )
        blue_x = (
            panel_left
            + self.PANEL_WIDTH * self.BLUE_SLOT_X_RATIO
            + self.BLUE_X_OFFSET
        )
        self._draw_profile(
            self.blue_image,
            blue_x,
            pink_y + self.BLUE_Y_OFFSET,
            self.BLUE_IMAGE_WIDTH,
            self.BLUE_IMAGE_HEIGHT,
            cooldown_progress.get('blue', 1),
            'blue' in unlocked_colors,
        )
        yellow_x = (
            panel_left + self.PANEL_WIDTH * self.YELLOW_SLOT_X_RATIO
        )
        self._draw_profile(
            self.yellow_image,
            yellow_x,
            pink_y + self.YELLOW_Y_OFFSET,
            self.YELLOW_IMAGE_WIDTH,
            self.YELLOW_IMAGE_HEIGHT,
            cooldown_progress.get('yellow', 1),
            'yellow' in unlocked_colors,
        )

        y = self.SCREEN_HEIGHT - self.TOP_MARGIN - self.HEART_SIZE / 2
        leftmost_x = (
            self.SCREEN_WIDTH
            - self.RIGHT_MARGIN
            - self.HEART_SIZE / 2
            - (self.HEART_COUNT - 1) * (
                self.HEART_SIZE + self.HEART_SPACING
            )
        )
        for index in range(self.HEART_COUNT):
            x = leftmost_x + index * (self.HEART_SIZE + self.HEART_SPACING)
            image = (
                self.empty_heart_image
                if index < self.lost_hearts
                else self.full_heart_image
            )
            image.draw(x, y, self.HEART_SIZE, self.HEART_SIZE)

    def draw_next(self, visible, *, base_y=0):
        if not visible:
            self.next_visible_since = None
            return

        now = get_time()
        if self.next_visible_since is None:
            self.next_visible_since = now

        elapsed = now - self.next_visible_since
        opacity = (1 + cos(tau * elapsed / self.NEXT_BLINK_PERIOD)) / 2
        x = self.SCREEN_WIDTH - self.RIGHT_MARGIN - self.NEXT_WIDTH // 2
        y = base_y + self.NEXT_BOTTOM_MARGIN + self.NEXT_HEIGHT // 2
        self.next_image.opacify(opacity)
        self.next_image.draw(x, y, self.NEXT_WIDTH, self.NEXT_HEIGHT)
