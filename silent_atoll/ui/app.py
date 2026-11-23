# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Run the illustrated menu and the playable survival campaign."""

from pathlib import Path

import pygame

from ..engine import GameEngine, GameState
from ..storage import ROOT, Content, DataError, SaveStore, atomic_json
from .audio import Audio
from .drawing import (
    GOLD,
    INK,
    LIGHT,
    MUTED,
    RUST,
    UI,
    Button,
    logical_position,
    viewport,
)
from .gameplay import Gameplay
from .menu_assets import MENU, PORTRAITS, MenuArtwork
from .prologue import PrologueView

# Shared logical bounds for rendering and interpreting volume-bar clicks.
VOLUME_BAR = (650, 305, 520, 32)


class GameApp:
    def __init__(self, *, save_dir: Path | None = None, audio=True, size=(1920, 1080)):
        """Initialize Pygame, content, settings, and the first menu frame.

        Loads artwork and cached sign skins, probes the save slot, and restores the
        preferred display mode.

        Args:
            save_dir (Path | None, optional): Save directory override; None uses the
                project saves directory. Defaults to None.
            audio (bool, optional): Whether to generate menu audio. Defaults to True.
            size (tuple[int, int], optional): Initial window dimensions in pixels.
                Defaults to (1920, 1080).

        Raises:
            DataError: Raised when required content or artwork cannot be loaded.
            pygame.error: Raised when display initialization fails.

        Examples:
            >>> app = GameApp(save_dir=Path("/tmp/silent-atoll-check"), audio=False)
        """
        pygame.mixer.pre_init(22050, -16, 2, 512)
        pygame.init()
        pygame.key.stop_text_input()
        self.content = Content()
        self.store = SaveStore(
            self.content, Path(save_dir) if save_dir is not None else ROOT / "saves"
        )
        self.settings = self.store.settings()
        self.windowed_size = size
        self.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        pygame.display.set_caption("SILENT ATOLL")
        try:
            artwork = MenuArtwork(ROOT / "assets")
        except DataError:
            pygame.quit()
            raise
        self.background = artwork.background
        self.ui = UI()
        self.menu_skins = artwork.skins
        self.audio = Audio(enabled=audio)
        self.audio.update(self.settings)
        self.overlay = None
        self.input_mode = "mouse"
        self.running = True
        self.engine: GameEngine | None = None
        self.session: GameState | None = None
        self.gameplay = Gameplay(self)
        self.prologue_view = PrologueView(self)
        self.window_focused = True
        self.saved = None
        self.save_error = ""
        self.error_message = ""
        self.error_return = None
        self.pressed = None
        self.clock = pygame.time.Clock()
        self.elapsed = 0.0
        self.scaled_background = None
        self._cursor = None
        self.refresh_save()
        if self.settings["fullscreen"]:
            self.apply_display()
        self.draw()

    def refresh_save(self):
        """Refresh the cached save and its validation error.

        Read failures disable Continue and retain the original file for recovery.

        Examples:
            >>> app.refresh_save()
        """
        try:
            self.saved = self.store.load()
            self.save_error = ""
        except DataError as error:
            self.saved = None
            self.save_error = str(error)

    @property
    def can_continue(self):
        """Report whether the cached slot contains a playable session.

        Completed games and invalid or missing saves cannot be continued.

        Returns:
            bool: Whether Continue can be enabled.

        Examples:
            >>> available = app.can_continue
        """
        return self.saved is not None and self.saved["game_status"] == "playing"

    def open(self, overlay, focus):
        """Switch overlays and reset any pending mouse press.

        Restores focus for overlays or keyboard navigation; mouse return to the menu
        clears focus.

        Args:
            overlay (str | None): Overlay ID, or None for the main menu.
            focus (str | None): Action to focus when the input mode permits it.

        Examples:
            >>> app.open("settings", "volume_bar")
        """
        self.overlay = overlay
        self.ui.focus = (
            focus if overlay is not None or self.input_mode == "keyboard" else None
        )
        self.pressed = None

    def show_error(self, error):
        """Open an error dialog while remembering the previous overlay.

        Converts the error to display text and provides a return destination for
        dismissal.

        Args:
            error (Exception | str): Error or message to show.

        Examples:
            >>> app.show_error("Unable to save progress.")
        """
        if self.overlay != "error":
            self.error_return = self.overlay
        self.error_message = str(error)
        self.open("error", "dismiss_error")

    def persist_settings(self):
        """Write current preferences and display recoverable write failures.

        Uses the shared atomic writer. The in-memory preferences remain available if
        writing fails.

        Examples:
            >>> app.persist_settings()
        """
        try:
            atomic_json(self.store.directory / "settings.json", self.settings)
        except (OSError, ValueError) as error:
            self.show_error(f"설정을 저장하지 못했어요.\n{error}")

    def apply_display(self):
        """Apply the current fullscreen preference.

        Remembers the current window size when entering fullscreen and restores that
        size when leaving it.

        Raises:
            pygame.error: Raised when the requested display mode is unavailable.

        Examples:
            >>> app.settings["fullscreen"] = True
            >>> app.apply_display()
        """
        if self.settings["fullscreen"]:
            self.windowed_size = self.screen.get_size()
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)

    def change_volume(self, amount):
        """Adjust, clamp, apply, and persist the master volume.

        Rounds the updated volume to two decimal places and keeps it between zero and
        one.

        Args:
            amount (float): Signed change to the current volume.

        Examples:
            >>> app.change_volume(0.1)
        """
        self.settings["volume"] = round(
            max(0, min(1, self.settings["volume"] + amount)), 2
        )
        self.audio.update(self.settings)
        self.persist_settings()

    def back(self):
        """Handle context-sensitive back navigation.

        Saves a camp session before leaving, unwinds overwrite and error dialogs, and
        opens quit confirmation from the menu.

        Examples:
            >>> app.back()
        """
        if self.overlay in ("camp", "prologue"):
            self.activate("save_and_menu")
        elif self.overlay == "overwrite":
            self.open("new_game", "start")
        elif self.overlay == "error":
            self.activate("dismiss_error")
        elif self.overlay is not None:
            focus = "settings" if self.overlay == "settings" else "new_game"
            self.open(None, focus)
        else:
            self.open("quit", "cancel_quit")

    def start_game(self, *, prologue=False):
        """Create and save a new session before showing its camp.

        Only updates the active session after a successful save; recoverable failures
        open an error dialog.

        Args:
            prologue (bool): Whether to begin in the airplane with an empty backpack.
                The menu enables this; direct engine fixtures can start at camp.

        Examples:
            >>> app.start_game()
        """
        try:
            engine = GameEngine(self.content)
            if prologue:
                engine.prologue.start()
            self.store.save(engine.snapshot())
            self.engine = engine
            self.session = engine.state
            self.gameplay.reset()
            self.refresh_save()
            self.open(
                "prologue" if prologue else "camp",
                "p:next" if prologue else "save_and_menu",
            )
        except (OSError, ValueError) as error:
            self.show_error(f"새 게임을 저장하지 못했어요.\n{error}")

    def activate(self, action, point=None):
        """Dispatch an action from an enabled input region.

        Handles navigation, explicit save replacement, settings, and quit actions.
        Callers enforce button availability before dispatch.

        Args:
            action (str | None): Action ID to execute; empty values are ignored.
            point (tuple[float, float] | None, optional): Logical click position for
                pointer-dependent controls. Defaults to None.

        Examples:
            >>> app.activate("settings")
        """
        if not action:
            return
        self.audio.click()
        if action.startswith("p:"):
            if self.overlay == "prologue":
                try:
                    self.prologue_view.dispatch(action[2:])
                except (OSError, ValueError) as error:
                    self.show_error(f"도입부 진행을 저장하지 못했어요.\n{error}")
            return
        if action.startswith("g:"):
            if self.overlay == "camp" and self.engine is not None:
                try:
                    self.gameplay.dispatch(action[2:])
                except (OSError, ValueError) as error:
                    self.show_error(
                        f"행동 또는 자동 저장을 완료하지 못했어요.\n{error}"
                    )
            return
        if action == "new_game":
            self.open("new_game", "start")
        elif action == "continue":
            self.refresh_save()
            if self.can_continue:
                try:
                    engine = GameEngine(self.content, self.saved)
                    self.engine = engine
                    self.session = engine.state
                    self.gameplay.reset()
                    in_flight = engine.state.get("prologue") is not None
                    self.open(
                        "prologue" if in_flight else "camp",
                        "p:next" if in_flight else "save_and_menu",
                    )
                except DataError as error:
                    self.show_error(error)
            elif self.save_error:
                self.show_error(self.save_error)
        elif action == "settings":
            self.open("settings", "volume_bar")
        elif action == "quit":
            self.open("quit", "cancel_quit")
        elif action == "start":
            if self.store.slot.exists():
                self.open("overwrite", "cancel_overwrite")
            else:
                self.start_game(prologue=True)
        elif action == "confirm_overwrite":
            self.start_game(prologue=True)
        elif action == "cancel_overwrite":
            self.open("new_game", "start")
        elif action == "save_and_menu":
            try:
                if self.session is None:
                    raise DataError("저장할 진행 상태가 없습니다.")
                self.store.save(self.session.snapshot())
                self.refresh_save()
                self.open(None, "continue")
            except (OSError, ValueError) as error:
                self.show_error(f"진행 상태를 저장하지 못했어요.\n{error}")
        elif action in ("back", "cancel_quit"):
            self.open(None, "settings" if self.overlay == "settings" else "new_game")
        elif action == "confirm_quit":
            self.running = False
        elif action == "volume_down":
            self.change_volume(-0.1)
        elif action == "volume_up":
            self.change_volume(0.1)
        elif action == "volume_bar" and point:
            self.settings["volume"] = round(
                max(0, min(1, (point[0] - VOLUME_BAR[0]) / VOLUME_BAR[2])), 2
            )
            self.audio.update(self.settings)
            self.persist_settings()
        elif action == "ambience":
            self.settings["ambience"] = not self.settings["ambience"]
            self.audio.update(self.settings)
            self.persist_settings()
        elif action == "fullscreen":
            self.settings["fullscreen"] = not self.settings["fullscreen"]
            self.apply_display()
            self.persist_settings()
        elif action == "dismiss_error":
            self.open(
                self.error_return,
                "save_and_menu"
                if self.error_return == "camp"
                else ("back" if self.error_return == "settings" else "new_game"),
            )

    def cycle(self, direction):
        """Move keyboard focus between enabled actions.

        Wraps at either end and skips disabled buttons in the current frame.

        Args:
            direction (int): Signed step; one moves forward and minus one moves
                backward.

        Examples:
            >>> app.cycle(1)
        """
        actions = [button.action for button in self.ui.buttons if button.enabled]
        if actions:
            current = (
                actions.index(self.ui.focus)
                if self.ui.focus in actions
                else (0 if direction < 0 else -1)
            )
            self.ui.focus = actions[(current + direction) % len(actions)]
            self.audio.click()

    def handle_event(self, event):
        """Route a Pygame event to navigation, display, or pointer handling.

        Maps pointer coordinates through the viewport and only activates a left click
        when press and release hit the same action.

        Args:
            event (pygame.event.Event): Window, keyboard, or mouse event to process.

        Examples:
            >>> app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0))
        """
        if event.type in (pygame.KEYDOWN, pygame.KEYUP) and hasattr(event, "scancode"):
            if event.type == pygame.KEYDOWN:
                self.prologue_view.held_scancodes.add(event.scancode)
            else:
                self.prologue_view.held_scancodes.discard(event.scancode)
        if event.type == pygame.QUIT:
            active_camp = self.overlay in ("camp", "prologue") or (
                self.overlay == "error" and self.error_return in ("camp", "prologue")
            )
            if self.engine is not None and active_camp:
                try:
                    self.gameplay.persist()
                except (OSError, ValueError) as error:
                    self.show_error(f"종료 전에 저장하지 못했어요.\n{error}")
                    return
            self.running = False
        elif event.type == pygame.VIDEORESIZE and not self.settings["fullscreen"]:
            self.windowed_size = (max(640, event.w), max(360, event.h))
            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.window_focused = False
            self.prologue_view.held_scancodes.clear()
        elif event.type == pygame.WINDOWFOCUSGAINED:
            self.window_focused = True
            if self.overlay is None:
                self.refresh_save()
        elif event.type == pygame.WINDOWLEAVE and self.overlay is None:
            self.input_mode = "mouse"
            self.ui.focus = None
        elif event.type == pygame.KEYDOWN:
            self.input_mode = "keyboard"
            if event.key == pygame.K_F11:
                self.activate("fullscreen")
            elif event.key == pygame.K_ESCAPE:
                self.back()
            elif self.overlay == "prologue" and (
                event.key == pygame.K_e
                or getattr(event, "scancode", None) == pygame.KSCAN_E
                or (
                    event.key == pygame.K_SPACE
                    and self.prologue_view.progress["stage"] == "collect"
                )
            ):
                self.activate("p:interact")
            elif (
                self.overlay == "prologue"
                and event.key in (pygame.K_RETURN, pygame.K_SPACE)
                and self.prologue_view.progress["stage"] in ("intro", "landing")
            ):
                self.activate("p:next")
            elif (
                self.overlay == "prologue"
                and self.prologue_view.progress["stage"] in ("collect", "parachute")
                and event.key
                in (
                    pygame.K_UP,
                    pygame.K_DOWN,
                    pygame.K_LEFT,
                    pygame.K_RIGHT,
                    pygame.K_w,
                    pygame.K_a,
                    pygame.K_s,
                    pygame.K_d,
                )
            ):
                pass
            elif self.overlay == "settings" and event.key in (
                pygame.K_LEFT,
                pygame.K_RIGHT,
            ):
                self.change_volume(-0.1 if event.key == pygame.K_LEFT else 0.1)
            elif event.key in (pygame.K_DOWN, pygame.K_UP, pygame.K_TAB):
                direction = (
                    -1
                    if event.key == pygame.K_UP
                    or (event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT)
                    else 1
                )
                self.cycle(direction)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                enabled = {
                    button.action for button in self.ui.buttons if button.enabled
                }
                if self.ui.focus in enabled:
                    if self.ui.focus == "volume_bar":
                        self.change_volume(0.1)
                    else:
                        self.activate(self.ui.focus)
        elif event.type in (
            pygame.MOUSEMOTION,
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP,
        ):
            self.input_mode = "mouse"
            point = logical_position(event.pos, self.screen.get_size())
            action = self.ui.hit(point)
            if event.type == pygame.MOUSEMOTION:
                if action or self.overlay is None:
                    self.ui.focus = action
                cursor = (
                    pygame.SYSTEM_CURSOR_HAND if action else pygame.SYSTEM_CURSOR_ARROW
                )
                if cursor != self._cursor:
                    try:
                        pygame.mouse.set_cursor(cursor)
                    except pygame.error:
                        pass
                    self._cursor = cursor
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.pressed = action
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if action and action == self.pressed:
                    self.activate(action, point)
                self.pressed = None

    def draw_menu(self):
        """Draw the artwork and register the main menu signs.

        Keeps ordinary and unavailable signs from the background. Only the focused,
        available sign receives a cached highlight; save metadata remains separate.

        Examples:
            >>> app.draw_menu()
        """
        ui = self.ui
        ui.canvas.blit(self.background, (0, 0))
        for action, polygon in MENU.items():
            enabled = action != "continue" or self.can_continue
            ui.buttons.append(Button(action, polygon, enabled))
            if enabled and ui.focus == action:
                position, selected = self.menu_skins[action]
                ui.canvas.blit(selected, position)
        if self.can_continue:
            ui.text(f"DAY {self.saved['day']:02d}", (386, 215), 20, GOLD, bold=True)
        elif self.save_error:
            ui.text("저장 파일을 읽을 수 없습니다", (53, 520), 19, GOLD)

    def draw_settings(self):
        """Draw the settings panel and register its controls.

        Shows the shared volume bar geometry, ambience and display toggles, and audio
        availability.

        Examples:
            >>> app.draw_settings()
        """
        ui = self.ui
        ui.panel(
            "SETTINGS",
            "파도 소리와 화면을 원하는 대로 설정하세요.",
            rect=(416, 115, 1000, 628),
        )
        ui.text("전체 음량", (470, 298), 29, bold=True)
        bar = pygame.Rect(VOLUME_BAR)
        ui.buttons.append(Button("volume_bar", bar.inflate(0, 28)))
        pygame.draw.rect(ui.canvas, (171, 160, 128), (bar.x, bar.centery - 3, bar.w, 6))
        value = self.settings["volume"]
        pygame.draw.rect(
            ui.canvas, INK, (bar.x, bar.centery - 3, round(bar.w * value), 6)
        )
        pygame.draw.circle(
            ui.canvas,
            RUST if ui.focus == "volume_bar" else INK,
            (bar.x + round(bar.w * value), bar.centery),
            10,
        )
        ui.text(f"{round(value * 100)}%", (1203, 298), 27)
        ui.button("volume_down", "-", (652, 358, 65, 47), secondary=True)
        ui.button("volume_up", "+", (732, 358, 65, 47), secondary=True)
        ui.text("파도 소리", (470, 443), 29, bold=True)
        ui.button(
            "ambience",
            "켜짐" if self.settings["ambience"] else "꺼짐",
            (1080, 431, 250, 53),
            secondary=True,
        )
        ui.text("화면 모드", (470, 532), 29, bold=True)
        ui.button(
            "fullscreen",
            "전체 화면" if self.settings["fullscreen"] else "창 모드",
            (1080, 518, 250, 53),
            secondary=True,
        )
        ui.text("설정은 자동으로 저장됩니다", (470, 650), 22, MUTED)
        if not self.audio.available:
            ui.text("오디오 출력 장치가 연결되지 않았어요", (470, 608), 20, RUST)
        ui.button("back", "돌아가기", (1080, 636, 250, 59))

    def draw_characters(self, *, preview):
        """Draw character previews or saved vital-state cards.

        Preview cards crop portraits from the artwork; camp cards show saved status
        without removing deceased characters.

        Args:
            preview (bool): Whether to show static definitions instead of the active
                session.

        Examples:
            >>> app.draw_characters(preview=True)
        """
        ui = self.ui
        states = (
            {row["id"]: row for row in self.session["characters"]}
            if not preview
            else {}
        )
        for index, (char_id, character) in enumerate(self.content.characters.items()):
            x = 352 + index * 278
            pygame.draw.rect(ui.canvas, LIGHT, (x, 258, 254, 359))
            pygame.draw.rect(ui.canvas, (180, 163, 122), (x, 258, 254, 359), 1)
            if preview:
                # 같은 원화의 인물 부분을 화면에 직접 잘라 그린다.
                crop = self.background.subsurface(
                    PORTRAITS.get(char_id, (0, 0, 180, 180))
                )
                ui.canvas.blit(
                    pygame.transform.smoothscale(crop, (230, 137)), (x + 12, 270)
                )
                ui.text(character["name"], (x + 22, 424), 32, bold=True)
                ui.text(character.get("archetype", "생존자"), (x + 22, 466), 23, MUTED)
                ui.text(
                    "힘  {strength}   지능  {intelligence}   민첩  {agility}".format(
                        **character["abilities"]
                    ),
                    (x + 20, 510),
                    19,
                    bold=True,
                )
                ui.paragraph(character["description"], (x + 22, 550), 210, 19, MUTED)
            else:
                state = states.get(char_id)
                ui.text(character["name"], (x + 22, 281), 32, bold=True)
                ui.text(character.get("archetype", "생존자"), (x + 22, 325), 22, MUTED)
                if state:
                    ui.bar("체력", state["health"], (x + 24, 375), (77, 117, 82))
                    ui.bar("허기", state["hunger"], (x + 24, 433), (168, 115, 57))
                    ui.bar("갈증", state["thirst"], (x + 24, 491), (70, 118, 131))
                    ui.text(
                        "생존" if state["status"] == "alive" else "사망",
                        (x + 24, 560),
                        24,
                        RUST if state["status"] == "dead" else MUTED,
                    )
                else:
                    ui.text("기록 없음", (x + 24, 375), 24, MUTED)

    def inventory_text(self, inventory):
        """Format positive inventory quantities with their content names.

        Retains inventory order and omits zero quantities; IDs must exist in loaded item
        definitions.

        Args:
            inventory (dict[str, int]): Item IDs mapped to validated quantities.

        Returns:
            str: A single-line inventory description, possibly empty.

        Examples:
            >>> label = app.inventory_text({"water": 4, "food": 0})
        """
        return "   ·   ".join(
            f"{self.content.items[item_id]['name']} {quantity}"
            for item_id, quantity in inventory.items()
            if quantity > 0
        )

    def draw_game(self):
        """Draw the new-game preview or active camp overlay.

        Shows the correct character and inventory sources and registers start or save-
        and-menu controls. Camp rendering requires an active session.

        Examples:
            >>> app.open("new_game", "start")
            >>> app.draw_game()
        """
        ui = self.ui
        preview = self.overlay == "new_game"
        title = (
            "낯선 섬, 네 명의 생존자"
            if preview
            else f"DAY {self.session['day']:02d}  /  생존 기록"
        )
        subtitle = (
            "바다 너머의 구조를 기다리며, 함께 살아남아야 합니다."
            if preview
            else "야영지의 생존자 상태와 확보한 물자를 확인하세요."
        )
        ui.panel(title, subtitle)
        self.draw_characters(preview=preview)
        inventory = (
            self.content.config["starting_inventory"]
            if preview
            else self.session["inventory"]
        )
        ui.text(
            "기내에서 직접 수집한 물자로 시작합니다 · 가방 8개"
            if preview
            else (self.inventory_text(inventory) or "보유한 물자가 없습니다"),
            (352, 638),
            24,
            MUTED,
        )
        if preview:
            ui.button("back", "돌아가기", (352, 687, 230, 55), secondary=True)
            ui.button("start", "표류 시작", (1240, 687, 240, 55))
        else:
            alive = sum(
                character["status"] == "alive"
                for character in self.session["characters"]
            )
            ui.text(f"해변 야영지 · 생존자 {alive}명", (352, 704), 22, MUTED)
            ui.button("save_and_menu", "저장하고 메인으로", (1150, 687, 330, 55))

    def draw_confirmation(self):
        """Draw the active quit, overwrite, or error dialog.

        Registers only the controls belonging to the current confirmation overlay.

        Examples:
            >>> app.open("quit", "cancel_quit")
            >>> app.draw_confirmation()
        """
        ui = self.ui
        rect = (516, 218, 800, 422)
        if self.overlay == "quit":
            ui.panel(
                "섬을 떠날까요?",
                "다시 돌아올 때까지 기록은 이곳에 남아 있어요.",
                rect=rect,
            )
            ui.text("게임을 종료합니다.", (565, 399), 28)
            ui.button("cancel_quit", "머무르기", (565, 535, 310, 59), secondary=True)
            ui.button("confirm_quit", "종료", (947, 535, 310, 59))
        elif self.overlay == "overwrite":
            ui.panel(
                "새로운 표류를 시작할까요?",
                "기존 슬롯의 저장 기록이 새 게임으로 교체됩니다.",
                rect=rect,
            )
            ui.text(
                "이 작업 후에는 이전 기록으로 돌아갈 수 없어요.", (565, 399), 25, RUST
            )
            ui.button(
                "cancel_overwrite", "돌아가기", (565, 535, 310, 59), secondary=True
            )
            ui.button("confirm_overwrite", "새로 시작", (947, 535, 310, 59))
        else:
            ui.panel(
                "기록을 확인해 주세요",
                "파일을 변경하지 않고 이전 화면으로 돌아갈 수 있어요.",
                rect=rect,
            )
            ui.paragraph(self.error_message[:200], (565, 383), 690, 21, RUST)
            ui.button("dismiss_error", "확인", (947, 553, 310, 54))

    def draw(self):
        """Compose and present the current frame.

        Rebuilds input regions, blocks background controls while an overlay is open, and
        scales the logical canvas into the window viewport.

        Examples:
            >>> app.draw()
        """
        self.ui.buttons.clear()
        self.draw_menu()
        if self.overlay:
            # 다이얼로그가 열려 있을 때 배경 표지판은 입력을 받지 않는다.
            self.ui.buttons.clear()
        if self.overlay == "settings":
            self.draw_settings()
        elif self.overlay == "prologue":
            self.prologue_view.draw()
        elif self.overlay == "camp":
            self.gameplay.draw()
        elif self.overlay == "new_game":
            self.draw_game()
        elif self.overlay in ("quit", "overwrite", "error"):
            self.draw_confirmation()
        destination = viewport(self.screen.get_size())
        self.screen.fill((8, 13, 13))
        pygame.transform.smoothscale(
            self.ui.canvas, destination.size, self._scaled_surface(destination.size)
        )
        self.screen.blit(self.scaled_background, destination)
        pygame.display.flip()

    def _scaled_surface(self, size):
        """Reuse or resize the cached destination surface.

        Recreates the display-compatible surface only when the viewport dimensions
        change.

        Args:
            size (tuple[int, int]): Required destination dimensions in window pixels.

        Returns:
            pygame.Surface: The reusable surface for the scaled logical canvas.

        Examples:
            >>> surface = app._scaled_surface((1280, 599))
        """
        if self.scaled_background is None or self.scaled_background.get_size() != size:
            self.scaled_background = pygame.Surface(size).convert()
        return self.scaled_background

    def run(self):
        """Process input and render frames until the game exits.

        Redraws after each event so later events in the same frame use current controls.
        Always releases Pygame resources on exit.

        Examples:
            >>> GameApp().run()
        """
        try:
            while self.running:
                delta = self.clock.tick(60) / 1000
                self.elapsed += delta
                if self.overlay == "prologue" and self.window_focused:
                    try:
                        self.prologue_view.update(delta)
                    except (OSError, ValueError) as error:
                        self.show_error(f"도입부 진행을 저장하지 못했어요.\n{error}")
                for event in pygame.event.get():
                    self.handle_event(event)
                    # 같은 프레임에 이어지는 입력도 현재 화면의 버튼을 사용한다.
                    self.draw()
                self.draw()
        finally:
            pygame.quit()
