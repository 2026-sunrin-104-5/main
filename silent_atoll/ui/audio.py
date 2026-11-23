# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""외부 음원 없이 만드는 낮은 파도 소리와 메뉴 효과음."""

import math
import random
from array import array

import pygame


class Audio:
    def __init__(self, enabled=True):
        """Generate looping wave noise and a short menu click.

        Uses deterministic noise and fades loop boundaries. Disabled audio or mixer
        failures leave the game usable without sound.

        Args:
            enabled (bool, optional): Whether to initialize and generate audio. Defaults
                to True.

        Examples:
            >>> audio = Audio(enabled=False)
        """
        self.available = False
        self.ambient = self.click_sound = None
        if not enabled:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            frequency, _, channels = pygame.mixer.get_init()
            noise = random.Random(17)
            samples = array("h")
            filtered = 0
            length = frequency * 8
            for index in range(length):
                filtered = filtered * 0.94 + noise.uniform(-1, 1) * 0.06
                envelope = 0.4 + 0.6 * (
                    0.5 + 0.5 * math.sin(2 * math.pi * index / length)
                )
                # 짧은 교차 지점에서의 클릭을 줄이기 위한 시작/끝 페이드.
                fade = min(1, index / 900, (length - index - 1) / 900)
                value = int(filtered * envelope * fade * 7000)
                samples.extend([value] * channels)
            self.ambient = pygame.mixer.Sound(buffer=samples.tobytes())
            click = array("h")
            for index in range(int(frequency * 0.045)):
                value = int(
                    math.sin(index / frequency * 2 * math.pi * 430)
                    * math.exp(-index / frequency * 80)
                    * 4000
                )
                click.extend([value] * channels)
            self.click_sound = pygame.mixer.Sound(buffer=click.tobytes())
            self.ambient.play(loops=-1)
            self.available = True
        except pygame.error:
            # 음성 출력 장치가 없어도 메뉴를 사용할 수 있다.
            pass

    def update(self, settings):
        """Apply volume and ambience preferences to generated sounds.

        Does nothing when audio is unavailable. Disabling ambience leaves menu clicks
        enabled.

        Args:
            settings (dict): Preferences containing volume and ambience values.

        Examples:
            >>> audio.update({"volume": 0.5, "ambience": True})
        """
        if self.available:
            self.ambient.set_volume(settings["volume"] if settings["ambience"] else 0)
            self.click_sound.set_volume(settings["volume"] * 0.6)

    def click(self):
        """Play a menu click when audio is available.

        Unavailable audio is ignored so input handling does not require an output
        device.

        Examples:
            >>> audio.click()
        """
        if self.available:
            self.click_sound.play()
