"""Load separate menu artwork and align sprites with the background signs."""

from pathlib import Path

import pygame

from .storage import DataError
from .ui import SIZE

# Native background dimensions used by the authored sign and portrait coordinates.
ARTWORK_SIZE = (1376, 768)
# Sign boundaries in native background coordinates, ordered from top-left clockwise.
SIGN_POLYGONS = {
    "new_game": [(17, 102), (289, 85), (295, 155), (24, 178)],
    "continue": [(28, 187), (281, 166), (285, 235), (35, 259)],
    "settings": [(36, 268), (282, 246), (288, 309), (42, 335)],
    "quit": [(44, 345), (271, 320), (276, 383), (51, 416)],
}
# Logical hit polygons shared by sprite clipping and mouse input.
MENU = {
    action: [
        (round(x * SIZE[0] / ARTWORK_SIZE[0]), round(y * SIZE[1] / ARTWORK_SIZE[1]))
        for x, y in polygon
    ]
    for action, polygon in SIGN_POLYGONS.items()
}
# Board-body crops exclude transparent margins and protruding posts in each sprite.
SPRITE_CROPS = {
    "new_game": ((61, 83, 386, 122), (36, 40, 615, 182)),
    "continue": ((13, 70, 379, 124), (23, 41, 601, 182)),
    "settings": ((36, 24, 386, 122), (24, 35, 618, 182)),
    "quit": ((42, 52, 387, 127), (47, 21, 603, 183)),
}
# Native arrow centers lie in the clear space to the left of each selected label.
ARROW_CENTERS = {
    "new_game": (53, 137),
    "continue": (60, 216),
    "settings": (65, 292),
    "quit": (73, 371),
}
# Native face crops follow character identities in the replacement background.
PORTRAIT_CROPS = {
    "Eden": (260, 275, 200, 140),
    "Oliver": (960, 325, 185, 130),
    "Emma": (615, 260, 200, 140),
    "Elena": (804, 382, 175, 122),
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
    """Cache authored background and button states without editing source files."""

    def __init__(self, directory: Path):
        """Load all menu images and prepare aligned normal and selected surfaces.

        The authored disabled files are the ordinary unselected state. Actual
        unavailability additionally dims Continue and is enforced by input handling.

        Args:
            directory (Path): Directory containing the background and eight sprites.

        Raises:
            DataError: If a required asset is missing, corrupt, or too small.
        """
        self.background = pygame.transform.smoothscale(
            _load_image(directory / "image_background.png"), SIZE
        ).convert()
        self.skins = {
            action: self._load_skin(directory, action, polygon)
            for action, polygon in MENU.items()
        }
        self.unavailable_continue = self.skins["continue"][1].copy()
        self.unavailable_continue.fill(
            (145, 145, 145), special_flags=pygame.BLEND_RGB_MULT
        )

    def _load_skin(self, directory: Path, action: str, polygon: list) -> tuple:
        """Fit both sprite states into the same sign boundary.

        Cropping removes each file's different transparent padding. A shared polygon
        clips the result so highlights cannot cover nearby characters or scenery.

        Args:
            directory (Path): Directory containing the button images.
            action (str): Menu action used in the image file names.
            polygon (list): Sign vertices in logical canvas coordinates.

        Returns:
            tuple: Position, normal surface, and selected surface.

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
        states = []
        for suffix, crop in zip(
            ("disabled", "enabled"), SPRITE_CROPS[action], strict=True
        ):
            path = directory / f"image_{action}_{suffix}.png"
            image = _load_image(path)
            if not image.get_rect().contains(pygame.Rect(crop)):
                raise DataError(f"assets/{path.name} 이미지 크기가 올바르지 않습니다.")
            surface = pygame.transform.smoothscale(image.subsurface(crop), bounds.size)
            surface.blit(clip, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            states.append(surface)
        arrow_x, arrow_y = ARROW_CENTERS[action]
        arrow = [
            (arrow_x - 6, arrow_y - 9),
            (arrow_x + 8, arrow_y),
            (arrow_x - 6, arrow_y + 9),
        ]
        pygame.draw.polygon(
            states[1],
            (30, 29, 20),
            [
                (
                    round(x * SIZE[0] / ARTWORK_SIZE[0]) - bounds.x,
                    round(y * SIZE[1] / ARTWORK_SIZE[1]) - bounds.y,
                )
                for x, y in arrow
            ],
        )
        return bounds.topleft, states[0], states[1]
