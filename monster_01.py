from pico2d import draw_rectangle, load_image

class monster_01:
    TILE_SIZE = 50
    CHASE_RANGE_X = TILE_SIZE * 2
    ATTACK_RANGE_X = TILE_SIZE
    ATTACK_RANGE_Y = TILE_SIZE
    FIRE_ATTACK_DAMAGE = 2
    COLLISION_HALF_WIDTH = 25
    PLATFORM_FOOT_OFFSET = 22
    SUPPORT_TOLERANCE = 1

    def __init__(self, x=500, y=55, draw_y_offset=0):
        self.idle_image = load_image('monster/Green_Slime/Green_Slime_Idle.png')
        self.walk_image = load_image('monster/Green_Slime/Green_Slime_Walk.png')
        self.hurt_image = load_image('monster/Green_Slime/Green_Slime_Hurt.png')
        self.death_image = load_image('monster/Green_Slime/Green_Slime_Death.png')
        self.x = x
        self.y = y
        self.draw_y_offset = draw_y_offset
        self.state = 'idle'
        self.frame = 0
        self.animation_time = 0
        self.health = 3
        self.detection_distance = self.CHASE_RANGE_X
        self.stop_distance = self.ATTACK_RANGE_X
        self.speed = 1.2
        self.direction = 1
        self.left_bound = 60
        self.right_bound = 1040
        self.vy = 0
        self.gravity = 0.5
        self.on_ground = False
        self.character_touching = False

    def draw(self):
        if self.state == 'dead':
            return

        draw_y = self.y - self.draw_y_offset
        if self.state == 'walk':
            image = self.walk_image
            source_x = 341 + self.frame * 362
            source_height = 682
        elif self.state == 'hurt':
            image = self.hurt_image
            source_x = 318 + self.frame * 362
            source_height = 682
        elif self.state == 'death':
            image = self.death_image
            source_x = self.frame * 341
            source_height = 682
        else:
            image = self.idle_image
            source_x = (self.frame + 1) * 362
            source_height = 725

        if self.direction < 0:
            image.clip_composite_draw(
                source_x, 0, 362, source_height, 0, 'h',
                self.x, draw_y, 65, 120
            )
        else:
            image.clip_draw(
                source_x, 0, 362, source_height,
                self.x, draw_y, 65, 120
            )

        if self.state != 'death':
            self.draw_health_bar(draw_y)

    def draw_health_bar(self, y):
        bar_width = 48
        bar_height = 3
        left = self.x - bar_width / 2
        bottom = y + 35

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
            abs(self.x - x) > (65 + projectile_width) / 2
            or abs(self.y - y) > (120 + projectile_height) / 2
        ):
            return False

        self.health = max(0, self.health - self.FIRE_ATTACK_DAMAGE)
        self._update_hit_state()
        return True

    def _update_hit_state(self):
        self.state = 'death' if self.health == 0 else 'hurt'
        self.frame = 0
        self.animation_time = 0

    def check_character_contact(self, character):
        if self.state in ('death', 'dead'):
            self.character_touching = False
            return False

        touching = (
            abs(self.x - character.x) <= self.ATTACK_RANGE_X
            and abs(self.y - character.y) <= self.ATTACK_RANGE_Y
        )
        entered_contact = (
            touching
            and not self.character_touching
        )
        self.character_touching = touching
        return entered_contact

    def _apply_gravity_and_platform_collisions(
        self, stage, previous_y
    ):
        self.on_ground = False
        for platform in stage.platforms:
            left, _, right, top = (
                stage._get_platform_collision_box(platform)
            )
            overlaps_x = (
                self.x + self.COLLISION_HALF_WIDTH > left
                and self.x - self.COLLISION_HALF_WIDTH < right
            )
            if (
                overlaps_x
                and abs(
                    self.y - (top + self.PLATFORM_FOOT_OFFSET)
                ) <= self.SUPPORT_TOLERANCE
            ):
                self.vy = 0
                self.on_ground = True
                return

        previous_bottom = previous_y - self.PLATFORM_FOOT_OFFSET
        self.vy -= self.gravity
        self.y += self.vy

        if self.vy <= 0:
            current_bottom = self.y - self.PLATFORM_FOOT_OFFSET
            for platform in stage.platforms:
                left, _, right, top = (
                    stage._get_platform_collision_box(platform)
                )
                overlaps_x = (
                    self.x + self.COLLISION_HALF_WIDTH > left
                    and self.x - self.COLLISION_HALF_WIDTH < right
                )
                if (
                    overlaps_x
                    and previous_bottom >= top
                    and current_bottom <= top
                ):
                    self.y = top + self.PLATFORM_FOOT_OFFSET
                    self.vy = 0
                    self.on_ground = True
                    return

    def update(self, character, stage):
        if self.state == 'dead':
            return

        previous_y = self.y

        if self.state in ('hurt', 'death'):
            self.animation_time += 0.01
            if self.animation_time >= 0.12:
                self.frame += 1
                self.animation_time = 0
                frame_count = 6 if self.state == 'death' else 4
                if self.frame >= frame_count:
                    self.state = 'dead' if self.state == 'death' else 'idle'
                    self.frame = 0
            self._apply_gravity_and_platform_collisions(
                stage, previous_y
            )
            return

        distance_x = character.x - self.x
        absolute_distance = abs(distance_x)
        same_level = abs(self.y - character.y) <= self.ATTACK_RANGE_Y
        next_state = (
            'walk'
            if same_level
            and absolute_distance <= self.detection_distance
            and absolute_distance > self.stop_distance
            else 'idle'
        )

        if (
            same_level
            and absolute_distance <= self.detection_distance
            and distance_x != 0
        ):
            self.direction = 1 if distance_x > 0 else -1

        if next_state != self.state:
            self.state = next_state
            self.frame = 0
            self.animation_time = 0

        if self.state == 'walk':
            self.x += self.speed * self.direction
            self.x = max(self.left_bound, min(self.right_bound, self.x))

        self.animation_time += 0.01
        frame_delay = 0.12 if self.state == 'walk' else 0.15
        if self.animation_time >= frame_delay:
            self.frame = (self.frame + 1) % 4
            self.animation_time = 0

        self._apply_gravity_and_platform_collisions(
            stage, previous_y
        )
