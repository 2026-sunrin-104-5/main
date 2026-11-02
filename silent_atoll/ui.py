"""원본 이미지 좌표계에서 그리는 화면과 입력 영역."""

from dataclasses import dataclass
from functools import lru_cache

import pygame

# Logical canvas dimensions matching the original menu artwork.
SIZE = (1832, 858)
# Primary dark RGB color for panel text, borders, and filled controls.
INK = (34, 42, 36)
# Warm paper RGB color used for modal panel backgrounds.
PAPER = (224, 209, 169)
# Light RGB color used for character cards and button text.
LIGHT = (242, 232, 204)
# Shared gold RGB highlight color for selected menu signs and controls.
GOLD = (247, 200, 100)
# Shared dark wood RGB color for unselected menu signs.
MENU_WOOD = (72, 52, 34)
# Muted RGB lettering color for unselected menu signs.
MENU_LABEL = (152, 149, 136)
# Secondary RGB text color used for captions and descriptions.
MUTED = (107, 108, 88)
# Rust RGB accent color used for warnings and selected settings.
RUST = (143, 57, 42)

# Logical sign hit polygons following the artwork tilt and character occlusion.
MENU = {
    "new_game": [
        (24, 114),
        (29, 108),
        (371, 92),
        (378, 96),
        (380, 116),
        (376, 119),
        (382, 124),
        (383, 166),
        (377, 174),
        (40, 196),
        (29, 192),
        (27, 169),
        (31, 165),
        (25, 160),
        (23, 139),
        (27, 134),
    ],
    "continue": [(45, 206), (364, 185), (369, 256), (49, 284)],
    "settings": [(48, 298), (364, 274), (366, 345), (52, 373)],
    # 오른쪽 아래는 인물의 어깨에 가려진 경계를 따라 잘라낸다.
    "quit": [
        (58, 391),
        (338, 365),
        (345, 369),
        (345, 383),
        (339, 386),
        (347, 389),
        (346, 395),
        (330, 400),
        (308, 410),
        (287, 422),
        (270, 434),
        (250, 441),
        (67, 457),
        (63, 451),
        (61, 431),
        (66, 428),
        (60, 426),
    ],
}
# Logical selection-arrow centers keyed by menu action ID.
MENU_ARROWS = {
    "new_game": (87, 146),
    "continue": (87, 240),
    "settings": (91, 329),
    "quit": (101, 417),
}


def menu_skins(background):
    """Build normal and selected sign surfaces from the menu artwork.

    Preserves lettering, outlines, and wood texture while aligning highlight brightness
    and adding selection arrows.

    Args:
        background (pygame.Surface): Original artwork in the logical canvas coordinate
            system.

    Returns:
        dict: Action IDs mapped to a position, normal surface, and selected surface.

    Examples:
        >>> skins = menu_skins(background)
    """
    skins = {}
    for action, polygon in MENU.items():
        bounds = pygame.Rect(
            min(x for x, _ in polygon),
            min(y for _, y in polygon),
            max(x for x, _ in polygon) - min(x for x, _ in polygon) + 1,
            max(y for _, y in polygon) - min(y for _, y in polygon) + 1,
        )
        mask_surface = pygame.Surface(bounds.size, pygame.SRCALPHA)
        pygame.draw.polygon(
            mask_surface, "white", [(x - bounds.x, y - bounds.y) for x, y in polygon]
        )
        mask = pygame.mask.from_surface(mask_surface)
        normal = pygame.Surface(bounds.size, pygame.SRCALPHA)
        selected = pygame.Surface(bounds.size, pygame.SRCALPHA)
        wood = []
        for y in range(bounds.height):
            for x in range(bounds.width):
                if not mask.get_at((x, y)):
                    continue
                source_x, source_y = bounds.x + x, bounds.y + y
                # 원화에 고정된 화살표는 옆 나뭇결로 대체하고 선택 상태에만 다시 그린다.
                if action == "new_game" and pygame.Rect(75, 128, 30, 34).collidepoint(
                    source_x, source_y
                ):
                    source_x -= 28
                color = background.get_at((source_x, source_y))
                r, g, b = color[:3]
                light = (r + g + b) / 3
                if action == "new_game":
                    lettering = inside(
                        (bounds.x + x, bounds.y + y),
                        [(110, 123), (328, 106), (330, 153), (112, 173)],
                    )
                    yellow_wood = r >= 90 and g >= 70 and r >= g and b < g * 0.85
                    # 확장한 경계 안에서도 실제 나무판과 글자만 재색칠한다.
                    # 검은 외곽선과 주변 배경은 원본 픽셀을 그대로 보존한다.
                    if not yellow_wood and not lettering:
                        normal.set_at((x, y), color)
                        selected.set_at((x, y), color)
                        continue
                    ink = light < 85
                    label = lettering and ink
                else:
                    label = light > 82 and max(r, g, b) - min(r, g, b) < 46
                    ink = light < 33 or label
                if ink:
                    normal.set_at((x, y), MENU_LABEL if label else (26, 25, 20))
                    selected.set_at((x, y), (38, 36, 26))
                else:
                    wood.append((x, y, light))
        # 원본의 밝기가 서로 달라도 모든 표지판은 같은 GOLD를 기준으로 그린다.
        # 나뭇결은 평균 밝기를 뺀 작은 명암 차이만 남긴다.
        mean = sum(light for _, _, light in wood) / max(1, len(wood))
        for x, y, light in wood:
            variation = round(max(-10, min(10, (light - mean) * 0.15)))
            normal.set_at((x, y), tuple(channel + variation for channel in MENU_WOOD))
            selected.set_at(
                (x, y), tuple(max(0, min(255, channel + variation)) for channel in GOLD)
            )
        arrow_x, arrow_y = MENU_ARROWS[action]
        arrow = [
            (arrow_x - 7, arrow_y - 13),
            (arrow_x + 12, arrow_y - 2),
            (arrow_x - 7, arrow_y + 13),
        ]
        pygame.draw.polygon(
            selected, (38, 36, 26), [(x - bounds.x, y - bounds.y) for x, y in arrow]
        )
        skins[action] = (bounds.topleft, normal, selected)
    return skins


def inside(point, polygon) -> bool:
    """Test whether a point lies inside a polygon.

    Uses ray crossing for the tilted sign hit regions; the polygon must be nonempty.

    Args:
        point (tuple[float, float]): Point in logical canvas coordinates.
        polygon (list[tuple[int, int]]): Ordered polygon vertices in the same coordinate
            system.

    Returns:
        bool: Whether ray crossing classifies the point as inside.

    Examples:
        >>> inside((1, 1), [(0, 0), (4, 0), (4, 4), (0, 4)])  # True
    """
    x, y = point
    result = False
    previous = polygon[-1]
    for current in polygon:
        x1, y1 = previous
        x2, y2 = current
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            result = not result
        previous = current
    return result


@dataclass
class Button:
    action: str
    area: pygame.Rect | list
    enabled: bool = True

    def contains(self, point) -> bool:
        """Test an enabled button against a logical point.

        Disabled buttons and points outside the viewport cannot be activated. Areas may
        be rectangles or polygons.

        Args:
            point (tuple[float, float] | None): Logical pointer position, or None for
                letterbox margins.

        Returns:
            bool: Whether this enabled button contains the point.

        Examples:
            >>> Button("back", pygame.Rect(0, 0, 20, 20)).contains((10, 10))
        """
        if point is None or not self.enabled:
            return False
        return (
            self.area.collidepoint(point)
            if isinstance(self.area, pygame.Rect)
            else inside(point, self.area)
        )


def _load_font(path, size, bold):
    """Create a font for an instance-owned resource cache.

    Initializes the requested weight before returning the font. Each UI owns its cache
    so a new Pygame session cannot reuse fonts from a closed session.

    Args:
        path (str | None): System font path, or None for Pygame's default font.
        size (int): Font size in logical pixels.
        bold (bool): Whether to render a bold font.

    Returns:
        pygame.font.Font: An initialized font for these resource parameters.

    Examples:
        >>> font = _load_font(None, 26, False)
    """
    font = pygame.font.Font(path, size)
    font.set_bold(bold)
    return font


class UI:
    def __init__(self):
        """Create a logical drawing canvas and discover a system font.

        Starts with no registered buttons or focused action. Pygame must already be
        initialized.

        Examples:
            >>> ui = UI()
        """
        self.canvas = pygame.Surface(SIZE)
        self._font_cache = lru_cache(maxsize=30)(_load_font)
        self.buttons: list[Button] = []
        self.focus = None
        self.font_path = pygame.font.match_font(
            "apple sd gothic neo,malgungothic,noto sans cjk kr,nanumgothic,arial"
        )

    def font(self, size: int, bold: bool = False):
        """Return a cached system font at the requested size and weight.

        Caches up to thirty combinations to avoid constructing fonts during every draw.

        Args:
            size (int): Font size in logical pixels.
            bold (bool, optional): Whether to render a bold font. Defaults to False.

        Returns:
            pygame.font.Font: The cached font for these arguments.

        Examples:
            >>> font = ui.font(26, bold=True)
        """
        return self._font_cache(self.font_path, size, bold)

    def text(self, value, position, size=26, color=INK, *, bold=False, center=False):
        """Render a value onto the logical canvas.

        Converts the value to text and positions its rendered bounds using either a top-
        left point or a center point.

        Args:
            value (Any): Value to convert to text.
            position (tuple[int, int]): Text anchor in logical pixels.
            size (int, optional): Font size in logical pixels. Defaults to 26.
            color (tuple[int, int, int], optional): Text RGB color. Defaults to INK.
            bold (bool, optional): Whether to use a bold font. Defaults to False.
            center (bool, optional): Whether position denotes the text center. Defaults
                to False.

        Returns:
            pygame.Rect: Bounds of the rendered text.

        Examples:
            >>> ui.text("DAY 01", (352, 200), bold=True)
        """
        image = self.font(size, bold).render(str(value), True, color)
        rect = (
            image.get_rect(center=position)
            if center
            else image.get_rect(topleft=position)
        )
        self.canvas.blit(image, rect)
        return rect

    def paragraph(self, value, position, width, size=25, color=INK):
        """Wrap and draw text one character at a time.

        Honors explicit newlines and starts a new line when adding a character would
        exceed the requested width.

        Args:
            value (str): Text to wrap.
            position (tuple[int, int]): Top-left position of the first line.
            width (int): Maximum line width in logical pixels.
            size (int, optional): Font size in logical pixels. Defaults to 25.
            color (tuple[int, int, int], optional): Text RGB color. Defaults to INK.

        Returns:
            int: Vertical position below the last rendered line.

        Examples:
            >>> next_y = ui.paragraph("Hello\\nworld", (40, 40), 300)
        """
        x, y = position
        line = ""
        for char in value:
            if char == "\n" or self.font(size).size(line + char)[0] > width:
                self.text(line, (x, y), size, color)
                y += size + 10
                line = "" if char == "\n" else char
            else:
                line += char
        self.text(line, (x, y), size, color)
        return y + size + 10

    def button(self, action, label, rect, *, enabled=True, secondary=False):
        """Draw a button and register its input area for this frame.

        Focus and enabled state determine the palette. Registration order controls which
        overlapping button is hit first.

        Args:
            action (str): Action ID dispatched when activated.
            label (str): Text shown in the button.
            rect (pygame.Rect | tuple[int, int, int, int]): Logical button bounds.
            enabled (bool, optional): Whether input and focus highlighting are allowed.
                Defaults to True.
            secondary (bool, optional): Whether to use the secondary palette. Defaults
                to False.

        Examples:
            >>> ui.button("back", "Back", (40, 40, 230, 55), secondary=True)
        """
        rect = pygame.Rect(rect)
        self.buttons.append(Button(action, rect, enabled))
        selected = self.focus == action and enabled
        color = GOLD if selected else (INK if not secondary else (205, 190, 151))
        if not enabled:
            color = (183, 176, 153)
        corners = [
            rect.topleft,
            (rect.right - 7, rect.top),
            (rect.right, rect.top + 7),
            rect.bottomright,
            (rect.left + 5, rect.bottom),
            (rect.left, rect.bottom - 5),
        ]
        pygame.draw.polygon(self.canvas, color, corners)
        pygame.draw.polygon(self.canvas, INK, corners, 2)
        label_color = INK if selected or secondary or not enabled else LIGHT
        self.text(label, rect.center, 26, label_color, bold=True, center=True)
        if selected:
            pygame.draw.line(
                self.canvas,
                GOLD,
                (rect.left + 15, rect.bottom + 6),
                (rect.right - 15, rect.bottom + 6),
                2,
            )

    def panel(self, title, subtitle="", *, rect=(306, 92, 1220, 674)):
        """Draw a shaded panel with a title and optional subtitle.

        Dims the existing canvas and paints a bordered paper panel without registering
        input regions.

        Args:
            title (str): Panel heading.
            subtitle (str, optional): Optional text below the heading. Defaults to "".
            rect (tuple[int, int, int, int], optional): Panel bounds in logical pixels.
                Defaults to (306, 92, 1220, 674).

        Returns:
            pygame.Rect: The panel bounds.

        Examples:
            >>> bounds = ui.panel("SETTINGS")
        """
        shade = pygame.Surface(SIZE, pygame.SRCALPHA)
        shade.fill((8, 17, 17, 194))
        self.canvas.blit(shade, (0, 0))
        rect = pygame.Rect(rect)
        pygame.draw.rect(self.canvas, (9, 15, 13), rect.move(9, 10))
        pygame.draw.rect(self.canvas, PAPER, rect)
        pygame.draw.rect(self.canvas, (62, 62, 46), rect, 3)
        pygame.draw.rect(self.canvas, (178, 157, 113), rect.inflate(-16, -16), 1)
        self.text(title, (rect.x + 44, rect.y + 29), 45, bold=True)
        if subtitle:
            self.text(subtitle, (rect.x + 46, rect.y + 86), 23, MUTED)
        pygame.draw.line(
            self.canvas,
            (163, 144, 104),
            (rect.x + 44, rect.y + 127),
            (rect.right - 44, rect.y + 127),
            1,
        )
        return rect

    def hit(self, point):
        """Find the topmost enabled button at a logical point.

        Checks registered regions in reverse drawing order and ignores disabled regions.

        Args:
            point (tuple[float, float] | None): Logical pointer position, or None
                outside the viewport.

        Returns:
            str | None: The matching action ID, or None.

        Examples:
            >>> action = ui.hit((200, 140))
        """
        return next(
            (
                button.action
                for button in reversed(self.buttons)
                if button.contains(point)
            ),
            None,
        )

    def bar(self, label, value, position, color):
        """Draw a labeled character stat and proportional fill.

        Expects an already validated value between zero and one hundred.

        Args:
            label (str): Name of the displayed stat.
            value (int): Validated percentage from zero to one hundred.
            position (tuple[int, int]): Top-left position of the stat display.
            color (tuple[int, int, int]): RGB color of the filled segment.

        Examples:
            >>> ui.bar("Health", 80, (376, 375), (77, 117, 82))
        """
        x, y = position
        self.text(label, (x, y), 20, MUTED)
        self.text(value, (x + 142, y), 20, bold=True)
        pygame.draw.rect(self.canvas, (191, 181, 150), (x, y + 29, 180, 5))
        pygame.draw.rect(self.canvas, color, (x, y + 29, round(180 * value / 100), 5))


def viewport(size) -> pygame.Rect:
    """Fit the logical canvas into a window without changing its ratio.

    Centers the scaled canvas so unused space forms letterbox margins.

    Args:
        size (tuple[int, int]): Positive window dimensions in pixels.

    Returns:
        pygame.Rect: Destination rectangle for the scaled canvas.

    Examples:
        >>> destination = viewport((1280, 600))
    """
    factor = min(size[0] / SIZE[0], size[1] / SIZE[1])
    width, height = round(SIZE[0] * factor), round(SIZE[1] * factor)
    return pygame.Rect((size[0] - width) // 2, (size[1] - height) // 2, width, height)


def logical_position(position, size):
    """Convert a window position into logical canvas coordinates.

    Rejects letterbox margins so they cannot activate buttons in the game artwork.

    Args:
        position (tuple[int, int]): Pointer position in window pixels.
        size (tuple[int, int]): Positive window dimensions in pixels.

    Returns:
        tuple[float, float] | None: Logical coordinates, or None outside the viewport.

    Examples:
        >>> point = logical_position((640, 300), (1280, 600))
    """
    rect = viewport(size)
    if not rect.collidepoint(position):
        return None
    return (
        (position[0] - rect.x) * SIZE[0] / rect.width,
        (position[1] - rect.y) * SIZE[1] / rect.height,
    )
