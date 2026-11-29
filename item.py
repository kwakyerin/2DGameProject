from pico2d import load_image
from collision import CHARACTER_HALF_HEIGHT, CHARACTER_HALF_WIDTH


class Item:
    DRAW_SIZE = 80
    COLLISION_HALF_SIZE = DRAW_SIZE / 4
    IMAGE_PATHS = {
        'pink': 'Item/Pink.png',
        'blue': 'Item/Blue.png',
        'yellow': 'Item/Yellow.png',
    }

    def __init__(self, color, x, y):
        color = color.lower()
        if color not in self.IMAGE_PATHS:
            raise ValueError('Unsupported item color: {}'.format(color))

        self.color = color
        self.image = load_image(self.IMAGE_PATHS[color])
        self.x = x
        self.y = y

    def draw(self):
        self.image.draw(self.x, self.y, self.DRAW_SIZE, self.DRAW_SIZE)

    def check_collision(self, character):
        return (
            abs(character.x - self.x)
            <= CHARACTER_HALF_WIDTH + self.COLLISION_HALF_SIZE
            and abs(character.y - self.y)
            <= CHARACTER_HALF_HEIGHT + self.COLLISION_HALF_SIZE
        )
