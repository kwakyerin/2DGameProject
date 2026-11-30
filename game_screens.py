from pico2d import (
    SDL_KEYDOWN, SDL_QUIT, SDLK_ESCAPE, clear_canvas, delay, get_events,
    load_image, update_canvas,
)


class GameScreens:
    BUTTON_WIDTH = 300
    BUTTON_HEIGHT = 100
    BUTTON_BOTTOM_MARGIN = 35
    BUTTON_GAP = 10

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.backgrounds = {
            'start': load_image('background/Start.png'),
        }
        self.start_button = load_image('UI/Start.png')
        self.end_button = load_image('UI/End.png')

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
            self.start_button.draw(
                center_x, start_y,
                self.BUTTON_WIDTH, self.BUTTON_HEIGHT,
            )
            self.end_button.draw(
                center_x, end_y,
                self.BUTTON_WIDTH, self.BUTTON_HEIGHT,
            )
        update_canvas()

    def show_until_exit(self, screen):
        while True:
            for event in get_events():
                if event.type == SDL_QUIT or (
                    event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE
                ):
                    return
            self.draw(screen)
            delay(0.01)
