from pico2d import get_time, load_image


class monster_06:
    MAX_HEALTH = 6
    FRAME_BOTTOM = 164
    FRAME_HEIGHT = 400
    IDLE_FRAME_LEFTS = (21, 377, 737, 1092, 1445, 1809)
    IDLE_FRAME_WIDTH = 340
    IDLE_FRAME_DURATION = 0.12
    REACTION_FRAME_WIDTH = 360
    HURT_FRAME_LEFTS = (0, 352, 718, 1083, 1455, 1812)
    HURT_FRAME_DURATION = 0.08
    HURT_DURATION = len(HURT_FRAME_LEFTS) * HURT_FRAME_DURATION
    DEATH_FRAME_LEFTS = (9, 389, 750, 1105, 1460, 1812)
    DEATH_FRAME_DURATION = 0.12
    DEATH_DURATION = len(DEATH_FRAME_LEFTS) * DEATH_FRAME_DURATION
    DRAW_WIDTH = 102
    DRAW_HEIGHT = 120
    REACTION_DRAW_WIDTH = round(DRAW_WIDTH * REACTION_FRAME_WIDTH / IDLE_FRAME_WIDTH)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.health = self.MAX_HEALTH
        self.idle_image = load_image('Monster_06/Idle.png')
        self.hurt_image = load_image('Monster_06/Hurt.png')
        self.death_image = load_image('Monster_06/Die.png')
        self.animation_started_at = get_time()

    def _take_hit(self):
        self.health -= 1
        self.state = 'death' if self.health == 0 else 'hurt'
        self.animation_started_at = get_time()

    def hit_by(self, character):
        distance_x = self.x - character.x
        if (
            self.health == 0
            or distance_x * character.dir <= 0
            or abs(distance_x) > 85
            or abs(self.y - character.y) > 80
        ):
            return False

        self._take_hit()
        return True

    def hit_by_fire_attack(self, x, y, projectile_width, projectile_height):
        if (
            self.health == 0
            or abs(self.x - x) > (self.DRAW_WIDTH + projectile_width) / 2
            or abs(self.y - y) > (self.DRAW_HEIGHT + projectile_height) / 2
        ):
            return False

        self._take_hit()
        return True

    def update(self, _character, _stage):
        now = get_time()
        if self.state == 'hurt' and now >= self.animation_started_at + self.HURT_DURATION:
            self.state = 'idle'
            self.animation_started_at = now
        elif self.state == 'death' and now >= self.animation_started_at + self.DEATH_DURATION:
            self.state = 'dead'

    def draw(self):
        if self.state == 'dead':
            return

        elapsed = get_time() - self.animation_started_at
        if self.state == 'idle':
            frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
            self.idle_image.clip_draw(
                self.IDLE_FRAME_LEFTS[frame], self.FRAME_BOTTOM,
                self.IDLE_FRAME_WIDTH, self.FRAME_HEIGHT,
                self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
            )
            return

        if self.state == 'death':
            image = self.death_image
            frame_lefts = self.DEATH_FRAME_LEFTS
            frame_duration = self.DEATH_FRAME_DURATION
        else:
            image = self.hurt_image
            frame_lefts = self.HURT_FRAME_LEFTS
            frame_duration = self.HURT_FRAME_DURATION

        frame = min(int(elapsed / frame_duration), len(frame_lefts) - 1)
        image.clip_draw(
            frame_lefts[frame], self.FRAME_BOTTOM,
            self.REACTION_FRAME_WIDTH, self.FRAME_HEIGHT,
            self.x, self.y, self.REACTION_DRAW_WIDTH, self.DRAW_HEIGHT,
        )
