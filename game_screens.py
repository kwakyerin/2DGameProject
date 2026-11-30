from pico2d import (
    SDL_BUTTON_LEFT, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_MOUSEMOTION,
    SDL_QUIT, SDLK_ESCAPE, clear_canvas, delay, get_events, load_image,
    update_canvas,
)


class GameScreens:
    BUTTON_WIDTH = 300
    BUTTON_HEIGHT = 100
    BUTTON_BOTTOM_MARGIN = 35
    BUTTON_GAP = 10
    BUTTON_HOVER_SCALE = 1.08

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.backgrounds = {
            'start': load_image('background/Start.png'),
        }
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

    def draw(self, screen):
        center_x = self.width // 2
        center_y = self.height // 2
        clear_canvas()
        self.backgrounds[screen].draw(
            center_x, center_y, self.width, self.height,
        )
        if screen == 'start':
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
                        return action == 'start'
            self.draw('start')
            delay(0.01)
