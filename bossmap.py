from pico2d import load_image
from boss import Boss
from collision import check_collision

class bossmap:
    def __init__(self):
        self.background=load_image('background/Boss.png')
        self.image=load_image('Map_03/gray_space/G_Tile_11.png')
        
        self.left = 0
        self.right = 1100
        self.bottom = 0
        self.top = 40
        self.boss = Boss(self.right - 300, self.top + Boss.DRAW_HEIGHT / 2 + 12)
        
        pass

    def draw(self):
        self.background.draw(550, 325, 1100, 650)
        self.image.draw(550,10,1200,300)
        self.boss.draw()

        pass

    def update(self, character):
        self.boss.update(character, self.left, self.right)

    def resolve_character_collision(self, character, previous_x, previous_y):
        character.on_ground = False

        platform = (self.left, self.bottom, self.right, self.top)

        check_collision(character, platform, previous_x, previous_y)
