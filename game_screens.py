from pico2d import (
    SDL_KEYDOWN, SDL_MOUSEMOTION, SDL_QUIT, SDLK_ESCAPE, clear_canvas,
    delay, get_events, load_image, update_canvas,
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
        self.start_button = load_image('UI/Start.png')
        self.end_button = load_image('UI/End.png')
        self.mouse_position = None

    def _draw_button(self, image, x, y):
        width = self.BUTTON_WIDTH
        height = self.BUTTON_HEIGHT
        if self.mouse_position is not None:
            mouse_x, mouse_y = self.mouse_position
            if abs(mouse_x - x) < width / 2 and abs(mouse_y - y) < height / 2:
                width = round(width * self.BUTTON_HOVER_SCALE)
                height = round(height * self.BUTTON_HOVER_SCALE)
        image.draw(x, y, width, height)

    def draw(self, screen):
        center_x = self.width // 2
        center_y = self.height // 2
        clear_canvas()
        self.backgrounds[screen].draw(
            center_x, center_y, self.width, self.height,
        )
        if screen == 'start':
            end_y = self.BUTTON_BOTTOM_MARGIN + self.BUTTON_HEIGHT // 2
            start_y = end_y + self.BUTTON_HEIGHT + self.BUTTON_GAP
            self._draw_button(self.start_button, center_x, start_y)
            self._draw_button(self.end_button, center_x, end_y)
        update_canvas()

    def show_until_exit(self, screen):
        while True:
            for event in get_events():
                if event.type == SDL_QUIT or (
                    event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE
                ):
                    return
                if event.type == SDL_MOUSEMOTION:
                    self.mouse_position = (event.x, self.height - 1 - event.y)
            self.draw(screen)
            delay(0.01)
