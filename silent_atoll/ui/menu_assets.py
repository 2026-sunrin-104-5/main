# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Keep background signs intact and overlay only the selected menu artwork."""

from pathlib import Path

import pygame

from ..storage import DataError
from .drawing import SIZE

# Native background dimensions used by the authored sign and portrait coordinates.
ARTWORK_SIZE = (1024, 572)
# Sign boundaries in native background coordinates, ordered from top-left clockwise.
SIGN_POLYGONS = {
    "new_game": [(12, 79), (215, 66), (218, 116), (18, 136)],
    "continue": [(22, 146), (209, 128), (213, 178), (27, 197)],
    "settings": [(26, 210), (210, 191), (212, 236), (30, 255)],
    "quit": [(33, 271), (201, 246), (205, 287), (38, 311)],
}
# Logical hit polygons shared by sprite clipping and mouse input.
MENU = {
    action: [
        (round(x * SIZE[0] / ARTWORK_SIZE[0]), round(y * SIZE[1] / ARTWORK_SIZE[1]))
        for x, y in polygon
    ]
    for action, polygon in SIGN_POLYGONS.items()
}
# Selected board crops exclude transparent margins and protruding posts.
SELECTED_CROPS = {
    "new_game": (36, 40, 615, 182),
    "continue": (23, 41, 601, 182),
    "settings": (24, 35, 618, 182),
    "quit": (47, 21, 603, 183),
}
# Native arrow centers lie in the clear space to the left of each selected label.
ARROW_CENTERS = {
    "new_game": (39, 101),
    "continue": (44, 163),
    "settings": (48, 224),
    "quit": (53, 280),
}
# Native face crops follow character identities in the replacement background.
PORTRAIT_CROPS = {
    "Eden": (194, 205, 149, 104),
    "Oliver": (714, 242, 138, 97),
    "Emma": (458, 194, 149, 104),
    "Elena": (598, 285, 130, 91),
}
# Logical portrait crops match the scaled background used by the existing cards.
PORTRAITS = {
    character_id: (
        round(x * SIZE[0] / ARTWORK_SIZE[0]),
        round(y * SIZE[1] / ARTWORK_SIZE[1]),
        round(width * SIZE[0] / ARTWORK_SIZE[0]),
        round(height * SIZE[1] / ARTWORK_SIZE[1]),
    )
    for character_id, (x, y, width, height) in PORTRAIT_CROPS.items()
}


def _load_image(path: Path) -> pygame.Surface:
    """Load an alpha-preserving image after the Pygame display is initialized.

    Args:
        path (Path): Required PNG image to load.

    Returns:
        pygame.Surface: A display-compatible image retaining its alpha channel.

    Raises:
        DataError: If the named asset cannot be read or decoded.
    """
    try:
        return pygame.image.load(path).convert_alpha()
    except (OSError, pygame.error) as error:
        raise DataError(
            f"assets/{path.name} 이미지 파일을 읽을 수 없습니다."
        ) from error


class MenuArtwork:
    """Cache the background and selected sprites without replacing ordinary signs."""

    def __init__(self, directory: Path):
        """Load the background and prepare one highlight surface per sign.

        Ordinary and unavailable signs come directly from the background. Standalone
        disabled sprites are not loaded, and availability is enforced by input handling.

        Args:
            directory (Path): Directory containing the background and four highlights.

        Raises:
            DataError: If a required asset is missing, corrupt, or too small.
        """
        self.background = pygame.transform.smoothscale(
            _load_image(directory / "image_background.png"), SIZE
        ).convert()
        self.skins = {
            action: self._load_highlight(directory, action, polygon)
            for action, polygon in MENU.items()
        }

    def _load_highlight(self, directory: Path, action: str, polygon: list) -> tuple:
        """Fit a selected sprite into its background sign boundary.

        Cropping removes each file's different transparent padding. A shared polygon
        clips the result so highlights cannot cover nearby characters or scenery.

        Args:
            directory (Path): Directory containing the button images.
            action (str): Menu action used in the image file names.
            polygon (list): Sign vertices in logical canvas coordinates.

        Returns:
            tuple: Position and selected surface.

        Raises:
            DataError: If an asset is unreadable or its authored crop is out of bounds.
        """
        xs, ys = zip(*polygon)
        bounds = pygame.Rect(
            min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
        )
        clip = pygame.Surface(bounds.size, pygame.SRCALPHA)
        pygame.draw.polygon(
            clip, "white", [(x - bounds.x, y - bounds.y) for x, y in polygon]
        )
        path = directory / f"image_{action}_enabled.png"
        image = _load_image(path)
        crop = SELECTED_CROPS[action]
        if not image.get_rect().contains(pygame.Rect(crop)):
            raise DataError(f"assets/{path.name} 이미지 크기가 올바르지 않습니다.")
        surface = pygame.transform.smoothscale(image.subsurface(crop), bounds.size)
        surface.blit(clip, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        arrow_x, arrow_y = ARROW_CENTERS[action]
        arrow = [
            (arrow_x - 6, arrow_y - 9),
            (arrow_x + 8, arrow_y),
            (arrow_x - 6, arrow_y + 9),
        ]
        pygame.draw.polygon(
            surface,
            (30, 29, 20),
            [
                (
                    round(x * SIZE[0] / ARTWORK_SIZE[0]) - bounds.x,
                    round(y * SIZE[1] / ARTWORK_SIZE[1]) - bounds.y,
                )
                for x, y in arrow
            ],
        )
        return bounds.topleft, surface
