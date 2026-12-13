from pico2d import pico2d as pico2d_core

from pico2d import (
    Mix_HaltChannel, Mix_PlayChannel, load_music, load_wav,
)


class GameAudio:
    MUSIC_FILES = {
        'stage_01': 'sound/Stage_01.mp3',
        'space': 'sound/space.mp3',
        'boss_background': 'sound/Boss_background.mp3',
        'game_over': 'sound/gameover.mp3',
    }
    EFFECT_FILES = {
        'bat_dead': 'sound/bat_dead.mp3',
        'boss_dead': 'sound/Boss_Dead.mp3',
        'boss_run': 'sound/Boss_run.mp3',
        'change': 'sound/change.mp3',
        'click': 'sound/Click.mp3',
        'rain': 'sound/Rain.mp3',
        'slime_dead': 'sound/Slime_Dead.mp3',
        'stage_01_01_dead': 'sound/Stage_01_01_dead.mp3',
        'thunder': 'sound/Thunder.mp3',
    }

    def __init__(self):
        self.enabled = pico2d_core.audio_on
        self.current_music = None
        self.rain_channel = -1
        self.thunder_active = False
        if not self.enabled:
            print('Audio playback disabled because Pico2D could not initialize audio.')
            self.music = {}
            self.effects = {}
            return

        self.music = {
            name: load_music(path)
            for name, path in self.MUSIC_FILES.items()
        }
        self.effects = {
            name: load_wav(path)
            for name, path in self.EFFECT_FILES.items()
        }

    def play_effect(self, name):
        if not self.enabled:
            return
        self.effects[name].play()

    def set_music(self, name, *, repeat=True):
        if not self.enabled:
            return
        if self.current_music == name:
            return

        if self.current_music is not None:
            self.music[self.current_music].stop()

        self.current_music = name
        if name is not None:
            music = self.music[name]
            if repeat:
                music.repeat_play()
            else:
                music.play()

    def sync_game_state(
        self, stage_index, *, game_over, game_cleared, raining, thunder_active
    ):
        if not self.enabled:
            return
        if game_over:
            self.set_music('game_over', repeat=False)
        elif game_cleared:
            self.set_music(None)
        elif stage_index <= 3:
            self.set_music('stage_01')
        elif stage_index <= 5:
            self.set_music('space')
        else:
            self.set_music('boss_background')

        should_play_rain = raining and not game_over and not game_cleared
        if should_play_rain and self.rain_channel < 0:
            self.rain_channel = Mix_PlayChannel(
                -1, self.effects['rain'].wav, -1,
            )
            if self.rain_channel < 0:
                raise RuntimeError('Could not start looping rain sound')
        elif not should_play_rain and self.rain_channel >= 0:
            Mix_HaltChannel(self.rain_channel)
            self.rain_channel = -1

        should_play_thunder = (
            thunder_active and not game_over and not game_cleared
        )
        if should_play_thunder and not self.thunder_active:
            self.play_effect('thunder')
        self.thunder_active = should_play_thunder
