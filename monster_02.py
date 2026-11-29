from pico2d import draw_rectangle, load_image


class monster_02:
    TILE_SIZE = 50
    CHASE_RANGE_X = TILE_SIZE * 3
    ATTACK_RANGE_X = TILE_SIZE
    ATTACK_RANGE_Y = TILE_SIZE
    FIRE_ATTACK_DAMAGE = 2
    FRAME_SIZE = 72
    FRAME_X_OFFSET = 11.5
    PLATFORM_FOOT_OFFSET = 21.5
    DRAW_WIDTH = 130
    DRAW_HEIGHT = 110
    DRAW_Y_OFFSET = DRAW_HEIGHT / 2 - PLATFORM_FOOT_OFFSET

    def __init__(self, x=800, y=55):
        self.idle_image = load_image(
            'monster/Centipede/Centipede_idle.png'
        )
        self.walk_image = load_image(
            'monster/Centipede/Centipede_walk.png'
        )
        self.attack_image = load_image(
            'monster/Centipede/Centipede_attack1.png'
        )
        self.hurt_image = load_image(
            'monster/Centipede/Centipede_hurt.png'
        )
        self.death_image = load_image(
            'monster/Centipede/Centipede_death.png'
        )
        self.x = x
        self.y = y
        self.state = 'idle'
        self.frame = 0
        self.animation_time = 0
        self.health = 3
        self.speed = 1.2
        self.direction = -1
        self.left_bound = 60
        self.right_bound = 1040
        self.character_touching = False

    def draw(self):
        if self.state == 'dead':
            return

        if self.state == 'walk':
            image = self.walk_image
            frame_count = 4
        elif self.state == 'attack':
            image = self.attack_image
            frame_count = 4
        elif self.state == 'hurt':
            image = self.hurt_image
            frame_count = 2
        elif self.state == 'death':
            image = self.death_image
            frame_count = 4
        else:
            image = self.idle_image
            frame_count = 4

        source_x = (self.frame % frame_count) * self.FRAME_SIZE
        draw_x = (
            self.x
            - self.direction
            * self.FRAME_X_OFFSET
            * self.DRAW_WIDTH
            / self.FRAME_SIZE
        )
        draw_y = self.y + self.DRAW_Y_OFFSET
        if self.direction < 0:
            image.clip_composite_draw(
                source_x, 0, self.FRAME_SIZE, self.FRAME_SIZE,
                0, 'h', draw_x, draw_y, self.DRAW_WIDTH, self.DRAW_HEIGHT
            )
        else:
            image.clip_draw(
                source_x, 0, self.FRAME_SIZE, self.FRAME_SIZE,
                draw_x, draw_y, self.DRAW_WIDTH, self.DRAW_HEIGHT
            )

        if self.state != 'death':
            self.draw_health_bar()

    def draw_health_bar(self):
        bar_width = 48
        bar_height = 3
        left = self.x - bar_width / 2
        bottom = (
            self.y
            - self.PLATFORM_FOOT_OFFSET
            + self.DRAW_HEIGHT * 35 / self.FRAME_SIZE
            + 3
        )
        draw_rectangle(
            left, bottom, left + bar_width, bottom + bar_height,
            180, 35, 35, 255, True
        )
        if self.health > 0:
            fill_width = bar_width * self.health / 3
            draw_rectangle(
                left, bottom, left + fill_width, bottom + bar_height,
                45, 210, 60, 255, True
            )

    def _update_hit_state(self):
        self.state = 'death' if self.health == 0 else 'hurt'
        self.frame = 0
        self.animation_time = 0

    def hit_by(self, character):
        if self.state in ('death', 'dead'):
            return False

        distance_x = self.x - character.x
        if (
            distance_x * character.dir <= 0
            or abs(distance_x) > 85
            or abs(self.y - character.y) > 80
        ):
            return False

        self.health -= 1
        self._update_hit_state()
        return True

    def hit_by_fire_attack(self, x, y, projectile_width, projectile_height):
        if self.state in ('death', 'dead'):
            return False

        if (
            abs(self.x - x) > (self.DRAW_WIDTH + projectile_width) / 2
            or abs(self.y - y) > (self.DRAW_HEIGHT + projectile_height) / 2
        ):
            return False

        self.health = max(0, self.health - self.FIRE_ATTACK_DAMAGE)
        self._update_hit_state()
        return True

    def check_character_contact(self, character):
        if self.state in ('death', 'dead'):
            self.character_touching = False
            return False

        touching = (
            abs(self.x - character.x) <= self.ATTACK_RANGE_X
            and abs(self.y - character.y) <= self.ATTACK_RANGE_Y
        )
        entered_contact = touching and not self.character_touching
        self.character_touching = touching
        return entered_contact

    def update(self, character, _stage=None):
        if self.state == 'dead':
            return

        if self.state in ('hurt', 'death'):
            self._update_animation(0.12)
            frame_count = 4 if self.state == 'death' else 2
            if self.frame >= frame_count:
                self.state = 'dead' if self.state == 'death' else 'idle'
                self.frame = 0
            return

        distance_x = character.x - self.x
        absolute_distance = abs(distance_x)
        same_level = abs(self.y - character.y) <= self.ATTACK_RANGE_Y
        if same_level and absolute_distance <= self.CHASE_RANGE_X:
            if distance_x:
                self.direction = 1 if distance_x > 0 else -1
            if absolute_distance <= self.ATTACK_RANGE_X:
                next_state = 'attack'
            else:
                next_state = 'walk'
        else:
            next_state = 'idle'

        if next_state != self.state:
            self.state = next_state
            self.frame = 0
            self.animation_time = 0

        if self.state == 'walk':
            self.x += self.speed * self.direction
            self.x = max(self.left_bound, min(self.right_bound, self.x))

        self._update_animation(0.12 if self.state != 'idle' else 0.15)

    def _update_animation(self, frame_delay):
        self.animation_time += 0.01
        if self.animation_time < frame_delay:
            return

        self.frame += 1
        self.animation_time = 0
        if self.state == 'idle':
            self.frame %= 4
        elif self.state == 'walk' or self.state == 'attack':
            self.frame %= 4
