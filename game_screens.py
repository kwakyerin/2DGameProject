from pico2d import (
    SDL_BUTTON_LEFT, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_MOUSEMOTION,
    SDL_QUIT, SDLK_ESCAPE, clear_canvas, delay, get_events, get_time, load_image,
    update_canvas,
)


class GameScreens:
    TITLE_WIDTH = 850
    TITLE_HEIGHT = 349
    STAR_FRAME_DURATION = 0.1
    STAR_LARGEST_FRAME = 4
    STAR_FRAMES = (
        (63, 286, 179, 170),
        (302, 270, 212, 206),
        (551, 253, 248, 246),
        (808, 250, 267, 264),
        (1081, 237, 283, 293),
        (1374, 253, 252, 250),
        (1667, 271, 216, 209),
        (1944, 291, 170, 165),
    )
    # Horizontal offset, vertical offset, maximum width, rotation speed, initial frame.
    TITLE_STARS = (
        (-250, 56, 78, 1.4, 0),
        (-158, 106, 34, 0, 3),
        (195, 92, 45, 0, 5),
        (223, -39, 46, -2.1, 0),
        (-198, -105, 26, 0, 6),
    )
    BUTTON_WIDTH = 300
    BUTTON_HEIGHT = 100
    BUTTON_BOTTOM_MARGIN = 35
    BUTTON_GAP = 10
    BUTTON_HOVER_SCALE = 1.08

    def __init__(self, width, height, on_click):
        self.width = width
        self.height = height
        self.on_click = on_click
        self.backgrounds = {
            'start': load_image('background/Start.png'),
        }
        self.start_title = load_image('UI/StartTitle.png')
        self.title_star = load_image('UI/TitleStar.png')
        self.stars_started_at = get_time()
        end_y = self.BUTTON_BOTTOM_MARGIN + self.BUTTON_HEIGHT // 2
        start_y = end_y + self.BUTTON_HEIGHT + self.BUTTON_GAP
        self.start_buttons = (
            ('start', load_image('UI/Start.png'), start_y),
            ('end', load_image('UI/End.png'), end_y),
        )
        self.mouse_position = None

    def _start_button_at(self, position):
        if position is None:
            return None

        mouse_x, mouse_y = position
        if abs(mouse_x - self.width // 2) < self.BUTTON_WIDTH / 2:
            for action, _, y in self.start_buttons:
                if abs(mouse_y - y) < self.BUTTON_HEIGHT / 2:
                    return action
        return None

    def _draw_title_stars(self, x, y):
        elapsed = get_time() - self.stars_started_at
        frame = int(elapsed / self.STAR_FRAME_DURATION)
        largest_width = self.STAR_FRAMES[self.STAR_LARGEST_FRAME][2]
        for offset_x, offset_y, size, rotation_speed, initial_frame in self.TITLE_STARS:
            frame_index = (
                self.STAR_LARGEST_FRAME if rotation_speed
                else (frame + initial_frame) % len(self.STAR_FRAMES)
            )
            left, bottom, width, height = self.STAR_FRAMES[frame_index]
            scale = size / largest_width
            self.title_star.clip_composite_draw(
                left, bottom, width, height, elapsed * rotation_speed, '',
                x + offset_x, y + offset_y, round(width * scale), round(height * scale),
            )

    def draw(self, screen):
        center_x = self.width // 2
        center_y = self.height // 2
        clear_canvas()
        self.backgrounds[screen].draw(
            center_x, center_y, self.width, self.height,
        )
        if screen == 'start':
            title_y = self.height * 2 // 3
            self.start_title.draw(
                center_x, title_y, self.TITLE_WIDTH, self.TITLE_HEIGHT,
            )
            self._draw_title_stars(center_x, title_y)
            hovered_button = self._start_button_at(self.mouse_position)
            for action, image, y in self.start_buttons:
                scale = self.BUTTON_HOVER_SCALE if action == hovered_button else 1
                image.draw(
                    center_x, y,
                    round(self.BUTTON_WIDTH * scale),
                    round(self.BUTTON_HEIGHT * scale),
                )
        update_canvas()

    def show_start_menu(self):
        while True:
            for event in get_events():
                if event.type == SDL_QUIT or (
                    event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE
                ):
                    return False
                if event.type in (SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN):
                    self.mouse_position = (event.x, self.height - 1 - event.y)
                if (
                    event.type == SDL_MOUSEBUTTONDOWN
                    and event.button == SDL_BUTTON_LEFT
                ):
                    action = self._start_button_at(self.mouse_position)
                    if action is not None:
                        self.on_click()
                        return action == 'start'
            self.draw('start')
            delay(0.01)
