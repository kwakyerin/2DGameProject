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
    TILE_SIZE = 50
    ATTACK_RANGE_X = 6 * TILE_SIZE
    ATTACK_RANGE_Y = 35
    ATTACK_FRAMES = (
        (20, 340), (384, 344), (738, 338),
        (1077, 376), (1455, 344), (1810, 350),
    )
    ATTACK_FRAME_DURATION = 0.12
    ATTACK_DURATION = len(ATTACK_FRAMES) * ATTACK_FRAME_DURATION
    ATTACK_INTERVAL = 1.6
    BLACK_HOLE_RELEASE_DELAY = 3 * ATTACK_FRAME_DURATION
    BLACK_HOLE_OFFSET = 2 * TILE_SIZE
    BLACK_HOLE_FRAME_LEFTS = (17, 283, 554, 822, 1093, 1366, 1636, 1908)
    BLACK_HOLE_FRAME_BOTTOM = 218
    BLACK_HOLE_FRAME_WIDTH = 264
    BLACK_HOLE_FRAME_HEIGHT = 276
    BLACK_HOLE_FRAME_DURATION = 0.12
    BLACK_HOLE_DURATION = len(BLACK_HOLE_FRAME_LEFTS) * BLACK_HOLE_FRAME_DURATION
    DRAW_WIDTH = 102
    DRAW_HEIGHT = 120
    DRAW_SCALE = DRAW_WIDTH / IDLE_FRAME_WIDTH
    REACTION_DRAW_WIDTH = round(REACTION_FRAME_WIDTH * DRAW_SCALE)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.health = self.MAX_HEALTH
        self.idle_image = load_image('Monster_06/Idle.png')
        self.hurt_image = load_image('Monster_06/Hurt.png')
        self.death_image = load_image('Monster_06/Die.png')
        self.attack_image = load_image('Monster_06/Attack.png')
        self.black_hole_image = load_image('Monster_06/BlackHole.png')
        self.animation_started_at = get_time()
        self.next_attack_at = self.animation_started_at
        self.attack_direction = 1
        self.black_hole_release_at = None
        self.black_hole = None

    def _take_hit(self):
        self.health -= 1
        self.state = 'death' if self.health == 0 else 'hurt'
        self.animation_started_at = get_time()
        self.black_hole_release_at = None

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

    def update(self, character, _stage):
        now = get_time()
        self._update_black_hole(now)
        if self.state == 'death' and now >= self.animation_started_at + self.DEATH_DURATION:
            self.state = 'dead'
        elif (
            self.state == 'hurt' and now >= self.animation_started_at + self.HURT_DURATION
        ) or (
            self.state == 'attack' and now >= self.animation_started_at + self.ATTACK_DURATION
        ):
            self.state = 'idle'
            self.animation_started_at = now

        if self.state == 'idle' and now >= self.next_attack_at:
            distance_x = character.x - self.x
            if (
                abs(distance_x) <= self.ATTACK_RANGE_X
                and abs(character.y - self.y) <= self.ATTACK_RANGE_Y
            ):
                self.state = 'attack'
                self.animation_started_at = now
                self.next_attack_at = now + self.ATTACK_INTERVAL
                self.attack_direction = -1 if distance_x < 0 else 1
                self.black_hole_release_at = now + self.BLACK_HOLE_RELEASE_DELAY

    def _update_black_hole(self, now):
        release_at = self.black_hole_release_at
        if release_at is not None and now >= release_at:
            self.black_hole = (
                self.x + self.attack_direction * self.BLACK_HOLE_OFFSET,
                self.y,
                release_at,
            )
            self.black_hole_release_at = None

        if self.black_hole is not None:
            _, _, released_at = self.black_hole
            if now >= released_at + self.BLACK_HOLE_DURATION:
                self.black_hole = None

    def draw(self):
        now = get_time()
        self._draw_black_hole(now)
        if self.state == 'dead':
            return

        elapsed = now - self.animation_started_at
        if self.state == 'idle':
            frame = int(elapsed / self.IDLE_FRAME_DURATION) % len(self.IDLE_FRAME_LEFTS)
            self.idle_image.clip_draw(
                self.IDLE_FRAME_LEFTS[frame], self.FRAME_BOTTOM,
                self.IDLE_FRAME_WIDTH, self.FRAME_HEIGHT,
                self.x, self.y, self.DRAW_WIDTH, self.DRAW_HEIGHT,
            )
            return

        if self.state == 'attack':
            self._draw_attack(elapsed)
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

    def _draw_attack(self, elapsed):
        frame = min(int(elapsed / self.ATTACK_FRAME_DURATION), len(self.ATTACK_FRAMES) - 1)
        left, width = self.ATTACK_FRAMES[frame]
        self.attack_image.clip_composite_draw(
            left, self.FRAME_BOTTOM, width, self.FRAME_HEIGHT,
            0, 'h' if self.attack_direction < 0 else '',
            self.x, self.y, round(width * self.DRAW_SCALE), self.DRAW_HEIGHT,
        )

    def _draw_black_hole(self, now):
        if self.black_hole is None:
            return

        x, y, released_at = self.black_hole
        if now >= released_at + self.BLACK_HOLE_DURATION:
            return

        frame = int((now - released_at) / self.BLACK_HOLE_FRAME_DURATION)
        self.black_hole_image.clip_draw(
            self.BLACK_HOLE_FRAME_LEFTS[frame], self.BLACK_HOLE_FRAME_BOTTOM,
            self.BLACK_HOLE_FRAME_WIDTH, self.BLACK_HOLE_FRAME_HEIGHT,
            x, y, round(self.BLACK_HOLE_FRAME_WIDTH * self.DRAW_SCALE),
            round(self.BLACK_HOLE_FRAME_HEIGHT * self.DRAW_SCALE),
        )
