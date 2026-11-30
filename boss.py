from math import pi
from random import choice

from pico2d import draw_rectangle, get_time, load_image
from collision import CHARACTER_HALF_HEIGHT, CHARACTER_HALF_WIDTH


class Boss:
    MAX_HEALTH = 50
    INTRO_IDLE_DURATION = 3.0
    DRAW_SCALE = 1.0
    SHEET_HEIGHT = 724
    IDLE_FRAME_TOP = 108
    IDLE_FRAME_SPLIT = 458
    IDLE_FRAME_BOTTOM = 568
    IDLE_FRAME_EDGES = (14, 289, 560, 826, 1094, 1370, 1629, 1893, 2162)
    # The lower flames extend left of the body in some frames.
    IDLE_LOWER_FRAME_EDGES = (14, 289, 560, 826, 1085, 1355, 1617, 1893, 2162)
    IDLE_FRAME_DURATION = 0.12
    IDLE_BANDS = (
        (IDLE_FRAME_TOP, IDLE_FRAME_SPLIT, IDLE_FRAME_EDGES),
        (IDLE_FRAME_SPLIT, IDLE_FRAME_BOTTOM, IDLE_LOWER_FRAME_EDGES),
    )
    RUN_BANDS = (
        (148, 400, (16, 334, 690, 1075, 1467, 1844, 2168)),
        (400, 520, (16, 334, 682, 1044, 1467, 1844, 2168)),
    )
    RUN_BODY_X = (178, 560, 960, 1370, 1735, 2060)
    RUN_BODY_Y = 298
    DASH_SPEED = 1200
    DASH_WARNING_DURATION = 0.60
    DASH_WARNING_Y = 325
    DASH_RECOVERY_DURATION = 3.0
    ATTACK_BANDS = ((88, 584, (4, 361, 725, 1087, 1458, 1812, 2172)),)
    ATTACK_BODY_X = (196, 558, 914, 1272, 1639, 2000)
    ATTACK_BODY_Y = 306
    ATTACK_FRAME_DURATION = 0.12
    ATTACK_DURATION = len(ATTACK_BODY_X) * ATTACK_FRAME_DURATION
    ATTACK_RECOVERY_DURATION = 1.65
    HURT_FRAME_EDGES = (14, 286, 545, 818, 1094, 1365, 1628, 1898, 2168)
    HURT_BANDS = (
        (168, 478, HURT_FRAME_EDGES),
        (478, 576, (14, 286, 545, 818, 1085, 1365, 1628, 1898, 2168)),
    )
    HURT_FRAME_DURATION = 0.08
    HURT_FRAME_COUNT = len(HURT_FRAME_EDGES) - 1
    HURT_DURATION = HURT_FRAME_COUNT * HURT_FRAME_DURATION
    HURT_RECOVERY_DELAY = 0.45
    DEATH_FRAME_EDGES = (0, 310, 581, 851, 1131, 1405, 1674, 1948, 2172)
    DEATH_BANDS = (
        (126, 455, DEATH_FRAME_EDGES),
        (455, 570, (0, 294, 581, 851, 1128, 1405, 1675, 1948, 2172)),
    )
    DEATH_FRAME_DURATION = 0.12
    DEATH_DURATION = (len(DEATH_FRAME_EDGES) - 1) * DEATH_FRAME_DURATION
    HIT_HALF_WIDTH = round(89 * DRAW_SCALE)
    HIT_BELOW_CENTER = round(200 * DRAW_SCALE)
    HIT_ABOVE_CENTER = round(61 * DRAW_SCALE)
    MELEE_REACH = 45
    FIRE_RELEASE_FRAME = 3
    ATTACK_MOUTH_X = 1248
    ATTACK_MOUTH_Y = 425
    FIRE_FRAMES = (
        (16, 388, 204), (220, 300, 452), (478, 180, 744), (750, 124, 1052),
        (1053, 115, 1348), (1349, 174, 1646), (1647, 229, 1917), (1922, 326, 2155),
    )
    FIRE_FRAME_BOTTOM = 536
    FIRE_DRAW_SCALE = 0.56
    FIRE_SPEED = 1150
    # The widest Idle flame extends 147 source pixels from the frame center.
    ARENA_EDGE_MARGIN = round(147 * DRAW_SCALE)
    DRAW_HEIGHT = round((IDLE_FRAME_BOTTOM - IDLE_FRAME_TOP) * DRAW_SCALE)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = 'idle'
        self.health = self.MAX_HEALTH
        self.direction = -1
        self.idle_image = load_image('Boss/Idle.png')
        self.run_image = load_image('Boss/Run.png')
        self.attack_image = load_image('Boss/Attack.png')
        self.hurt_image = load_image('Boss/Hurt.png')
        self.death_image = load_image('Boss/Die.png')
        self.fire_image = load_image('Boss/Fire.png')
        self.animation_started_at = get_time()
        self.updated_at = self.animation_started_at
        self.previous_update_at = self.updated_at
        self.intro_ends_at = self.animation_started_at + self.INTRO_IDLE_DURATION
        self.next_action_at = self.intro_ends_at
        self.dash_start_x = x
        self.dash_end_x = x
        self.dash_duration = 0.0
        self.previous_dash_x = None
        self.dash_hit = False
        self.dash_warning_center_x = x
        self.fire_release_at = None
        self.fire = None

    def _overlaps_hit_height(self, y, half_height):
        return (
            y + half_height >= self.y - self.HIT_BELOW_CENTER
            and y - half_height <= self.y + self.HIT_ABOVE_CENTER
        )

    def hit_by(self, character):
        distance_x = self.x - character.x
        if (
            self.health == 0
            or distance_x * character.dir <= 0
            or abs(distance_x) > self.HIT_HALF_WIDTH + self.MELEE_REACH
            or not self._overlaps_hit_height(character.y, CHARACTER_HALF_HEIGHT)
        ):
            return False

        self._take_hit()
        return True

    def hit_by_fire_attack(self, x, y, projectile_width, projectile_height):
        if (
            self.health == 0
            or abs(self.x - x) > self.HIT_HALF_WIDTH + projectile_width / 2
            or not self._overlaps_hit_height(y, projectile_height / 2)
        ):
            return False

        self._take_hit()
        return True

    def _take_hit(self):
        self.health -= 1
        now = get_time()
        if self.health > 0 and now < self.intro_ends_at:
            return

        self.state = 'death' if self.health == 0 else 'hurt'
        self.animation_started_at = now
        self.fire_release_at = None

    def update(self, character, stage):
        now = get_time()
        self.previous_update_at, self.updated_at = self.updated_at, now
        self.previous_dash_x = None
        if self.fire is not None and self.previous_update_at >= self.fire['ends_at']:
            self.fire = None

        if self.health == 0:
            if self.state == 'death' and now >= self.animation_started_at + self.DEATH_DURATION:
                self.state = 'dead'
            return

        if self.state == 'hurt':
            if now >= self.animation_started_at + self.HURT_DURATION:
                self.state = 'idle'
                self.animation_started_at = now
                self.next_action_at = max(self.next_action_at, now + self.HURT_RECOVERY_DELAY)
            return

        if self.state == 'attack':
            self._update_attack(now, stage.left, stage.right)
            return

        if self.state == 'dash_warning':
            if now >= self.animation_started_at + self.DASH_WARNING_DURATION:
                self.state = 'dash'
                self.animation_started_at = now
                self.previous_dash_x = self.x
                self.dash_hit = False
            return

        if self.state == 'dash':
            self.previous_dash_x = self.x
            if now >= self.animation_started_at + self.dash_duration:
                self.x = self.dash_end_x
                self.state = 'idle'
                self.direction = -self.direction
                self.animation_started_at = now
                self.next_action_at = now + self.DASH_RECOVERY_DURATION
            else:
                elapsed = now - self.animation_started_at
                self.x = self.dash_start_x + self.direction * self.DASH_SPEED * elapsed
            return

        if now < self.next_action_at:
            return

        left_end = stage.left
        right_end = stage.right
        if left_end >= right_end:
            return

        if self.x <= left_end:
            self.direction = 1
        elif self.x >= right_end:
            self.direction = -1
        elif character.x != self.x:
            self.direction = -1 if character.x < self.x else 1

        self.state = choice(('dash_warning', 'attack'))
        self.animation_started_at = now
        if self.state == 'attack':
            self.fire_release_at = now + self.FIRE_RELEASE_FRAME * self.ATTACK_FRAME_DURATION
            return

        self.dash_start_x = self.x
        self.dash_end_x = left_end if self.direction < 0 else right_end
        self.dash_duration = abs(self.dash_end_x - self.dash_start_x) / self.DASH_SPEED
        self.dash_warning_center_x = (left_end + right_end) / 2

    def _update_attack(self, now, arena_left, arena_right):
        release_at = self.fire_release_at
        if release_at is not None and now >= release_at:
            body_x = self.ATTACK_BODY_X[self.FIRE_RELEASE_FRAME]
            mouth_x = self.x + self.direction * (body_x - self.ATTACK_MOUTH_X) * self.DRAW_SCALE
            mouth_y = self.y + (self.ATTACK_BODY_Y - self.ATTACK_MOUTH_Y) * self.DRAW_SCALE
            edge_x = arena_right if self.direction > 0 else arena_left
            flight_duration = abs(edge_x - mouth_x) / self.FIRE_SPEED
            self.fire = {
                'x': mouth_x,
                'y': mouth_y,
                'direction': self.direction,
                'launched_at': release_at,
                'ends_at': release_at + flight_duration,
                'hit_character': False,
            }
            self.fire_release_at = None

        if now >= self.animation_started_at + self.ATTACK_DURATION:
            self.state = 'idle'
            self.animation_started_at = now
            self.next_action_at = now + self.ATTACK_RECOVERY_DURATION

    def attacks_hit(self, character, previous_x):
        if (
            self.previous_dash_x is not None
            and not self.dash_hit
            and self._overlaps_hit_height(character.y, CHARACTER_HALF_HEIGHT)
        ):
            previous_offset = self.previous_dash_x - previous_x
            offset = self.x - character.x
            reach = self.HIT_HALF_WIDTH + CHARACTER_HALF_WIDTH
            if min(previous_offset, offset) <= reach and max(previous_offset, offset) >= -reach:
                self.dash_hit = True
                return True

        fire = self.fire
        if fire is None or fire['hit_character']:
            return False

        _, _, _, old_width, old_height, old_x = self._fire_pose(fire, self.previous_update_at)
        _, _, _, width, height, x = self._fire_pose(fire, self.updated_at)
        if abs(fire['y'] - character.y) > max(old_width, width) / 2 + CHARACTER_HALF_HEIGHT:
            return False

        left = min(old_x - old_height / 2 - previous_x, x - height / 2 - character.x)
        right = max(old_x + old_height / 2 - previous_x, x + height / 2 - character.x)
        if left <= CHARACTER_HALF_WIDTH and right >= -CHARACTER_HALF_WIDTH:
            fire['hit_character'] = True
            return True
        return False

    def draw(self):
        now = get_time()
        if self.state == 'dead':
            self._draw_fire(now)
            return

        elapsed = now - self.animation_started_at
        if self.state == 'dash':
            frame_count = len(self.RUN_BODY_X)
            frame = min(int(elapsed / self.dash_duration * frame_count), frame_count - 1)
            source_direction = -1 if frame == 0 else 1
            self._draw_pose(
                self.run_image, frame, self.RUN_BANDS,
                self.RUN_BODY_X[frame], self.RUN_BODY_Y, self.direction != source_direction,
            )
        elif self.state == 'attack':
            frame = min(int(elapsed / self.ATTACK_FRAME_DURATION), len(self.ATTACK_BODY_X) - 1)
            self._draw_pose(
                self.attack_image, frame, self.ATTACK_BANDS,
                self.ATTACK_BODY_X[frame], self.ATTACK_BODY_Y, self.direction > 0,
            )
        elif self.state in ('hurt', 'death'):
            if self.state == 'death':
                image, edges, bands = self.death_image, self.DEATH_FRAME_EDGES, self.DEATH_BANDS
                frame_duration = self.DEATH_FRAME_DURATION
            else:
                image, edges, bands = self.hurt_image, self.HURT_FRAME_EDGES, self.HURT_BANDS
                frame_duration = self.HURT_FRAME_DURATION
            frame = min(int(elapsed / frame_duration), len(edges) - 2)
            left, right = edges[frame:frame + 2]
            center_y = (self.IDLE_FRAME_TOP + self.IDLE_FRAME_BOTTOM) / 2
            self._draw_pose(
                image, frame, bands,
                (left + right) / 2, center_y, self.direction > 0,
            )
        else:
            frame = int(elapsed / self.IDLE_FRAME_DURATION) % (len(self.IDLE_FRAME_EDGES) - 1)
            left, right = self.IDLE_FRAME_EDGES[frame:frame + 2]
            center_x = (left + right) / 2
            center_y = (self.IDLE_FRAME_TOP + self.IDLE_FRAME_BOTTOM) / 2
            self._draw_pose(self.idle_image, frame, self.IDLE_BANDS, center_x, center_y, self.direction > 0)

        self._draw_fire(now)
        if self.state == 'dash_warning' and elapsed < self.DASH_WARNING_DURATION:
            self._draw_dash_warning(elapsed)

    def _draw_dash_warning(self, elapsed):
        alpha = 225 if int(elapsed / 0.12) % 2 == 0 else 110
        y = self.DASH_WARNING_Y
        tail_x = self.dash_warning_center_x - self.direction * 48
        head_x = self.dash_warning_center_x + self.direction * 12
        left, right = sorted((tail_x, head_x))
        draw_rectangle(left, y - 7, right, y + 7, 245, 45, 55, alpha, True)

        for row in range(-8, 9):
            tip_x = head_x + self.direction * (36 - abs(row) * 4)
            left, right = sorted((head_x, tip_x))
            row_y = y + row * 4
            draw_rectangle(left, row_y - 2, right, row_y + 2, 245, 45, 55, alpha, True)

    def _draw_fire(self, now):
        fire = self.fire
        if fire is None or now >= fire['ends_at']:
            return

        left, top, right, draw_width, draw_height, x = self._fire_pose(fire, now)
        self.fire_image.clip_composite_draw(
            left, self.SHEET_HEIGHT - self.FIRE_FRAME_BOTTOM,
            right - left, self.FIRE_FRAME_BOTTOM - top,
            -fire['direction'] * pi / 2, '', x, fire['y'], draw_width, draw_height,
        )

    def _fire_pose(self, fire, now):
        age = max(0, min(now, fire['ends_at']) - fire['launched_at'])
        duration = fire['ends_at'] - fire['launched_at']
        frame_count = len(self.FIRE_FRAMES)
        frame = min(int(age / duration * frame_count), frame_count - 1)
        left, top, right = self.FIRE_FRAMES[frame]
        width = right - left
        height = self.FIRE_FRAME_BOTTOM - top
        draw_width = round(width * self.FIRE_DRAW_SCALE)
        draw_height = round(height * self.FIRE_DRAW_SCALE)
        direction = fire['direction']
        x = fire['x'] + direction * (self.FIRE_SPEED * age + draw_height / 2)
        return left, top, right, draw_width, draw_height, x

    def _draw_pose(self, image, frame, bands, center_x, center_y, flip):
        for top, bottom, edges in bands:
            left, right = edges[frame:frame + 2]
            draw_left = round((left - center_x) * self.DRAW_SCALE)
            draw_right = round((right - center_x) * self.DRAW_SCALE)
            draw_bottom = round((center_y - bottom) * self.DRAW_SCALE)
            draw_top = round((center_y - top) * self.DRAW_SCALE)
            offset_x = (draw_left + draw_right) / 2
            image.clip_composite_draw(
                left, self.SHEET_HEIGHT - bottom, right - left, bottom - top,
                0, 'h' if flip else '',
                self.x + (-offset_x if flip else offset_x),
                self.y + (draw_bottom + draw_top) / 2,
                draw_right - draw_left, draw_top - draw_bottom,
            )
