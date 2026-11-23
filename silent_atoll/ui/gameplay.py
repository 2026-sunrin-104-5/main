# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Present the playable camp, supplies, encounters, and campaign ending."""

import pygame

from ..engine.abilities import carry_capacity
from ..errors import DataError
from .drawing import GOLD, INK, LIGHT, MUTED, RUST
from .menu_assets import PORTRAITS

# Shared card palette and consumables used by the camp ration planner.
GREEN = (67, 103, 77)
BLUE = (59, 113, 130)
CONSUMABLES = ("water", "food", "medkit")


class Gameplay:
    """Connect real engine actions to a keyboard- and pointer-accessible camp."""

    def __init__(self, app):
        """Keep the owning app and initialize transient view selections.

        Args:
            app (GameApp): App owning the engine, drawing canvas, and save slot.
        """
        self.app = app
        self.reset()

    def reset(self):
        """Clear unsent plans when starting or restoring a session."""
        self.page = "camp"
        self.character = next(iter(self.app.content.characters))
        self.location = next(iter(self.app.content.loot_tables))
        self.allocations = {}
        self.selection = {}
        self.notice = (
            "물자를 배급하고 주변을 탐사하세요. 허기와 갈증은 낮을수록 좋습니다."
        )
        self.outcome = ""
        self.log_page = 0

    @property
    def engine(self):
        """Return the app's current live engine."""
        return self.app.engine

    def persist(self):
        """Save completed actions and refresh Continue availability.

        Raises:
            OSError: If atomic persistence fails; in-memory progress remains available.
        """
        self.app.store.save(self.engine.snapshot())
        self.app.refresh_save()

    def free(self):
        """Report whether ordinary camp actions can currently run."""
        return (
            self.engine.state["game_status"] == "playing"
            and self.engine.current_event is None
            and self.engine.pending_loot is None
        )

    def dispatch(self, action):
        """Execute one camp control and save each committed engine action.

        Args:
            action (str): Control ID without the gameplay prefix.

        Raises:
            DataError: If a stale or invalid selection cannot be applied.
            OSError: If the updated progress cannot be saved.
        """
        parts = action.split(":")
        command = parts[0]
        if command == "tab":
            self.page = parts[1]
            self.log_page = 0
            return
        if command == "person":
            self.character = parts[1]
            return
        if command == "place":
            self.location = parts[1]
            return
        if command == "log":
            self.log_page += int(parts[1])
            return
        if command == "ration":
            _, char_id, item_id, step = parts
            plan = self.allocations.setdefault(char_id, {})
            quantity = plan.get(item_id, 0) + int(step)
            total = sum(row.get(item_id, 0) for row in self.allocations.values())
            if quantity >= 0 and total + int(step) <= self.engine.state[
                "inventory"
            ].get(item_id, 0):
                plan[item_id] = quantity
            return
        if command == "loot":
            _, item_id, step = parts
            trip = self.engine.pending_loot
            if trip is None:
                raise DataError("선택할 탐사 물자가 없습니다.")
            quantity = self.selection.get(item_id, 0) + int(step)
            if (
                0 <= quantity <= trip["available"][item_id]
                and sum(self.selection.values()) + int(step) <= trip["capacity"]
            ):
                self.selection[item_id] = quantity
            return
        if command == "apply":
            self.engine.ration(self.allocations)
            self.allocations = {}
            self.notice = "배급을 마쳤습니다. 생존자들의 상태가 회복되었습니다."
        elif command == "depart":
            self.engine.begin_exploration(self.location, self.character)
            self.selection = {}
            self.notice = "탐사를 시작했습니다. 현장에서 행동을 선택하세요."
        elif command == "choose":
            result = self.engine.choose(parts[1])
            self.outcome = result["text"] or "생존 기록이 갱신되었습니다."
            changes = " · ".join(
                f"{self.app.content.items[item]['name']} {amount:+d}"
                for item, amount in result["inventory_changes"].items()
            )
            if changes:
                self.outcome += "\n\n물자 변화: " + changes
            if result["loot"] is not None:
                self.outcome += (
                    "\n발견한 물자는 다음 화면에서 운반할 수량을 선택하세요."
                )
            for event in result["scheduled_events"][:2]:
                self.outcome += f"\n{event['execute_day'] - self.engine.state['day']}일 뒤 (DAY {event['execute_day']:02d}) 후속 사건 예약"
            self.selection = {}
        elif command == "ack":
            self.outcome = ""
            if self.engine.pending_loot is None:
                self.engine.next_event()
        elif command == "claim":
            result = self.engine.claim_loot(self.selection)
            self.selection = {}
            self.notice = "가져온 물자: " + (
                self.app.inventory_text(result["items"]) or "없음"
            )
        elif command == "discard":
            self.engine.discard_loot()
            self.selection = {}
            self.notice = (
                "물자를 두고 야영지로 돌아왔습니다. 오늘의 탐사 횟수는 사용되었습니다."
            )
        elif command == "day":
            self.engine.advance_day()
            self.allocations = {}
            self.notice = "새로운 하루입니다. 생존자들의 허기와 갈증을 확인하세요."
            self.page = "camp"
        else:
            raise DataError("알 수 없는 야영지 행동입니다.")
        self.persist()

    def button(self, action, label, rect, **options):
        """Register a control in the gameplay action namespace.

        Args:
            action (str): Local action identifier.
            label (str): Visible Korean label.
            rect (tuple): Logical control bounds.
            **options: Enabled and secondary styling passed to the UI.
        """
        self.app.ui.button("g:" + action, label, rect, **options)

    def draw(self):
        """Draw one camp frame, prioritizing endings and unfinished decisions."""
        ui, state = self.app.ui, self.engine.state
        if state["game_status"] != "playing":
            self.draw_ending()
            return
        rescue_day = self.app.content.config["campaign_rules"]["rescue_day"]
        ui.panel(
            f"DAY {state['day']:02d}   /   해변 야영지",
            f"구조선 도착까지 {max(0, rescue_day - state['day'])}일 · {rescue_day}일째 아침까지 생존하세요",
            rect=(60, 32, 1712, 794),
        )
        for index, (page, label) in enumerate(
            (
                ("camp", "생존자"),
                ("rations", "배급 / 치료"),
                ("explore", "주변 탐사"),
                ("journal", "생존 일지"),
                ("queue", "이벤트 큐"),
            )
        ):
            self.button(
                "tab:" + page,
                label,
                (105 + index * 230, 177, 215, 50),
                secondary=self.page != page,
                enabled=self.free() and not self.outcome,
            )
        self.draw_inventory()
        if self.outcome:
            ui.text("탐사 / 사건 보고", (115, 266), 32, bold=True)
            ui.paragraph(self.outcome, (115, 330), 1080, 30)
            self.button("ack", "확인하고 계속", (860, 600, 365, 60))
        elif self.engine.current_event is not None:
            self.draw_event()
        elif self.engine.pending_loot is not None:
            self.draw_loot()
        elif self.page in ("camp", "rations"):
            self.draw_survivors()
        elif self.page == "explore":
            self.draw_exploration()
        elif self.page == "queue":
            self.draw_queue()
        else:
            self.draw_journal()
        pygame.draw.line(ui.canvas, (178, 157, 113), (105, 713), (1720, 713))
        ui.text(
            "행동 후 자동 저장 · Tab / 방향키 선택 · Enter 실행 · Esc 저장 후 메인",
            (110, 783),
            20,
            MUTED,
        )
        ui.button(
            "save_and_menu", "저장하고 메인으로", (1330, 733, 370, 48), secondary=True
        )
        self.button(
            "day",
            "하루 마치기 →",
            (910, 733, 320, 48),
            enabled=self.free() and not self.outcome,
        )
        ui.paragraph(self.notice, (110, 733), 750, 20, MUTED)

    def draw_inventory(self):
        """Show actual stored supplies and explain the daily survival cost."""
        ui = self.app.ui
        pygame.draw.rect(ui.canvas, INK, (1300, 245, 420, 447))
        ui.text("공동 물자", (1330, 266), 30, LIGHT, bold=True)
        ui.text("야영지의 모두가 함께 사용합니다", (1330, 311), 20, (193, 195, 171))
        for index, (item_id, item) in enumerate(self.app.content.items.items()):
            y = 358 + index * 43
            quantity = self.engine.state["inventory"].get(item_id, 0)
            ui.text(item["name"], (1330, y), 24, LIGHT)
            ui.text(
                f"{quantity:02d} / {item['max_stack']}", (1560, y), 24, GOLD, bold=True
            )
        ui.text("하루 변화", (1330, 626), 21, GOLD, bold=True)
        rules = self.app.content.config["daily_rules"]
        ui.text(
            f"허기 +{rules['hunger_increase']}   갈증 +{rules['thirst_increase']}",
            (1330, 658),
            21,
            LIGHT,
        )

    def portrait(self, char_id, rect):
        """Draw a character crop from the existing menu illustration.

        Args:
            char_id (str): Character whose portrait is requested.
            rect (tuple): Destination rectangle on the logical canvas.
        """
        crop = self.app.background.subsurface(PORTRAITS[char_id])
        self.app.ui.canvas.blit(pygame.transform.smoothscale(crop, rect[2:]), rect[:2])

    def draw_survivors(self):
        """Display vital statistics or an explicit per-person consumable plan."""
        ui = self.app.ui
        rationing = self.page == "rations"
        for index, char in enumerate(self.engine.state["characters"]):
            x, char_id = 105 + index * 290, char["id"]
            alive = char["status"] == "alive"
            pygame.draw.rect(
                ui.canvas, LIGHT if alive else (198, 188, 160), (x, 245, 270, 400)
            )
            self.portrait(char_id, (x + 12, 257, 246, 118))
            ui.text(
                self.app.content.characters[char_id]["name"],
                (x + 18, 388),
                32,
                bold=True,
            )
            ui.text(
                "생존" if alive else f"DAY {char['death']['day']} 사망",
                (x + 174, 398),
                20,
                GREEN if alive else RUST,
            )
            if rationing and alive:
                ui.text(
                    f"체력 {char['health']} · 허기 {char['hunger']} · 갈증 {char['thirst']}",
                    (x + 16, 435),
                    18,
                    MUTED,
                )
                for row, item_id in enumerate(CONSUMABLES):
                    y = 477 + row * 51
                    count = self.allocations.get(char_id, {}).get(item_id, 0)
                    total = sum(
                        plan.get(item_id, 0) for plan in self.allocations.values()
                    )
                    ui.text(
                        self.app.content.items[item_id]["name"], (x + 16, y + 6), 21
                    )
                    self.button(
                        f"ration:{char_id}:{item_id}:-1",
                        "-",
                        (x + 118, y, 38, 38),
                        enabled=count > 0,
                        secondary=True,
                    )
                    ui.text(count, (x + 181, y + 19), 24, center=True)
                    self.button(
                        f"ration:{char_id}:{item_id}:1",
                        "+",
                        (x + 205, y, 38, 38),
                        enabled=total < self.engine.state["inventory"].get(item_id, 0),
                        secondary=True,
                    )
            else:
                ui.bar("체력", char["health"], (x + 22, 445), GREEN)
                ui.bar("허기", char["hunger"], (x + 22, 502), (168, 115, 57))
                ui.bar("갈증", char["thirst"], (x + 22, 559), BLUE)
        if rationing:
            has_plan = any(any(row.values()) for row in self.allocations.values())
            self.button(
                "apply", "선택한 물자 배급", (860, 659, 365, 42), enabled=has_plan
            )
            ui.text(
                "생수: 갈증 -30 / 통조림: 허기 -30 / 구급상자: 체력 +30",
                (110, 670),
                20,
                MUTED,
            )
        else:
            ui.text(
                "허기·갈증 100부터 매일 체력이 줄어듭니다. 배급과 치료로 관리하세요.",
                (110, 668),
                23,
                MUTED,
            )

    def draw_exploration(self):
        """Select a living explorer and a real location within the daily quota."""
        ui, state = self.app.ui, self.engine.state
        ui.text("01  탐사할 생존자", (110, 252), 27, bold=True)
        usage = state["exploration_usage"]["characters"]
        quota = self.app.content.config["exploration_rules"]["max_trips_per_character"]
        eligible = []
        for index, char in enumerate(state["characters"]):
            x, char_id = 105 + index * 290, char["id"]
            available = char["status"] == "alive" and usage.get(char_id, 0) < quota
            if available:
                eligible.append(char_id)
            capacity = (
                carry_capacity(self.app.content.characters[char_id], char)
                if char["status"] == "alive"
                else 0
            )
            self.button(
                "person:" + char_id,
                self.app.content.characters[char_id]["name"],
                (x, 300, 270, 55),
                enabled=available,
                secondary=self.character != char_id,
            )
            ui.text(
                f"운반 {capacity}개 · 남은 탐사 {max(0, quota - usage.get(char_id, 0)) if char['status'] == 'alive' else 0}회",
                (x + 8, 369),
                21,
                MUTED,
            )
        ui.text("02  탐사 장소", (110, 425), 27, bold=True)
        for index, (table_id, table) in enumerate(self.app.content.loot_tables.items()):
            x = 105 + index * 385
            self.button(
                "place:" + table_id,
                table["name"],
                (x, 473, 365, 60),
                secondary=self.location != table_id,
            )
            names = " · ".join(
                self.app.content.items[row["item_id"]]["name"]
                for row in table["entries"][:3]
            )
            ui.paragraph(names, (x + 8, 551), 340, 21, MUTED)
        ui.text(
            "주의: 탐사 중 부상이나 사망이 발생할 수 있습니다.", (110, 625), 23, RUST
        )
        self.button(
            "depart",
            "선택한 생존자 출발",
            (860, 655, 365, 48),
            enabled=self.character in eligible,
        )

    def draw_event(self):
        """Render available event choices with their actual inventory requirements."""
        ui, event = self.app.ui, self.engine.current_event
        exploring = self.engine.state.get("pending_exploration") is not None
        ui.text(
            "탐사 중 마주친 사건" if exploring else "오늘의 사건",
            (115, 263),
            30,
            bold=True,
        )
        names = " · ".join(
            self.app.content.characters[value]["name"]
            for value in event["context"].values()
        )
        ui.text(names, (115, 311), 22, MUTED)
        ui.paragraph(event["text"], (115, 359), 1080, 28)
        definition = self.app.content.events[event["id"]]
        for index, choice in enumerate(event["choices"]):
            requirements = (
                definition["choices"][index].get("requires", {}).get("items", {})
            )
            label = choice["text"]
            if requirements:
                label += "  [" + self.app.inventory_text(requirements) + "]"
            self.button(
                "choose:" + choice["id"],
                label,
                (115, 487 + index * 85, 1110, 62),
                enabled=choice["enabled"],
                secondary=index > 0,
            )

    def draw_loot(self):
        """Let the player choose every carried item within capacity and stack room."""
        ui, trip = self.app.ui, self.engine.pending_loot
        ui.text("발견한 물자", (115, 255), 32, bold=True)
        ui.text(
            f"운반량 {sum(self.selection.values())} / {trip['capacity']}개 · 남겨 둔 물자는 사라집니다",
            (115, 306),
            24,
            MUTED,
        )
        for index, (item_id, rolled) in enumerate(trip["rolled"].items()):
            y = 355 + index * 45
            count = self.selection.get(item_id, 0)
            ui.text(self.app.content.items[item_id]["name"], (120, y + 6), 23)
            ui.text(
                f"발견 {rolled} · 보관 가능 {trip['available'][item_id]}",
                (390, y + 6),
                22,
                MUTED,
            )
            self.button(
                f"loot:{item_id}:-1",
                "-",
                (920, y, 45, 36),
                enabled=count > 0,
                secondary=True,
            )
            ui.text(count, (1010, y + 18), 24, center=True)
            self.button(
                f"loot:{item_id}:1",
                "+",
                (1055, y, 45, 36),
                enabled=count < trip["available"][item_id]
                and sum(self.selection.values()) < trip["capacity"],
                secondary=True,
            )
        self.button("discard", "모두 두고 귀환", (115, 651, 360, 48), secondary=True)
        self.button(
            "claim",
            "선택한 물자 가져오기",
            (860, 651, 365, 48),
            enabled=trip["can_claim"] and sum(self.selection.values()) > 0,
        )

    def draw_journal(self):
        """Page through actual campaign history in reverse chronological order."""
        ui = self.app.ui
        entries = []
        for row in reversed(self.engine.state["history"]):
            kind = row["type"]
            text = None
            if kind == "event_choice":
                text = (
                    row.get("text") or self.app.content.events[row["event_id"]]["text"]
                )
            elif kind == "character_death":
                text = (
                    self.app.content.characters[row["character_id"]]["name"]
                    + "이(가) 세상을 떠났습니다."
                )
            elif kind == "loot_collected":
                text = "탐사 물자 확보: " + (
                    self.app.inventory_text(row["items"]) or "없음"
                )
            elif kind == "rations_given":
                text = "생존자들에게 배급과 치료를 마쳤습니다."
            elif kind == "day_advanced":
                text = "새로운 하루가 밝았습니다."
            elif kind == "landed":
                text = "기내에서 가져온 물자와 함께 해변에 착륙했습니다."
            if text:
                entries.append((row["day"], text))
        pages = max(1, (len(entries) + 4) // 5)
        self.log_page = max(0, min(self.log_page, pages - 1))
        ui.text("우리가 남긴 기록", (115, 255), 30, bold=True)
        for index, (day, text) in enumerate(
            entries[self.log_page * 5 : self.log_page * 5 + 5]
        ):
            y = 310 + index * 66
            ui.text(f"DAY {day:02d}", (115, y), 20, RUST, bold=True)
            ui.paragraph(text, (230, y), 970, 21)
        if not entries:
            ui.text(
                "첫 기록을 기다리고 있습니다. 배급하거나 탐사를 시작해 보세요.",
                (115, 330),
                25,
                MUTED,
            )
        self.button(
            "log:-1",
            "최근 기록",
            (115, 655, 250, 45),
            enabled=self.log_page > 0,
            secondary=True,
        )
        ui.text(f"{self.log_page + 1} / {pages}", (650, 668), 22, MUTED)
        self.button(
            "log:1",
            "이전 기록",
            (975, 655, 250, 45),
            enabled=self.log_page < pages - 1,
            secondary=True,
        )

    def draw_queue(self):
        """Show the real persisted event queue by due date and registration order."""
        ui = self.app.ui
        queue = sorted(
            self.engine.state["pending_events"], key=lambda row: row["execute_day"]
        )
        pages = max(1, (len(queue) + 3) // 4)
        self.log_page = max(0, min(self.log_page, pages - 1))
        ui.text(f"예약된 사건 {len(queue)}개", (115, 255), 30, bold=True)
        if not queue:
            ui.text(
                "이벤트 결과에서 예약한 후속 사건이 여기에 표시됩니다.",
                (115, 330),
                25,
                MUTED,
            )
        for index, event in enumerate(queue[self.log_page * 4 : self.log_page * 4 + 4]):
            y = 315 + index * 83
            remaining = max(0, event["execute_day"] - self.engine.state["day"])
            ui.text(
                f"DAY {event['execute_day']:02d} · {remaining}일 뒤",
                (115, y),
                22,
                RUST,
                bold=True,
            )
            ui.paragraph(
                self.app.content.events[event["event_id"]]["text"], (375, y), 840, 22
            )
        ui.text(
            "예약일에 조건이 맞으면 일일 무작위 사건보다 먼저 발생합니다.",
            (115, 665),
            21,
            MUTED,
        )
        self.button(
            "log:-1",
            "이전",
            (790, 650, 200, 48),
            enabled=self.log_page > 0,
            secondary=True,
        )
        self.button(
            "log:1",
            "다음",
            (1010, 650, 200, 48),
            enabled=self.log_page < pages - 1,
            secondary=True,
        )

    def draw_ending(self):
        """Show an honest saved victory or defeat with survivor and supply counts."""
        ui, state = self.app.ui, self.engine.state
        rescued = state["game_status"] == "rescued"
        ui.panel(
            "마침내, 섬을 떠나다" if rescued else "섬에 남겨진 기록",
            "S I L E N T   A T O L L   /   생존 결과",
            rect=(306, 92, 1220, 674),
        )
        ui.text(
            "RESCUED" if rescued else "GAME OVER",
            (916, 306),
            64,
            GREEN if rescued else RUST,
            bold=True,
            center=True,
        )
        alive = len(state.living_characters())
        ui.text(
            f"DAY {state['day']:02d}  ·  생존자 {alive} / {len(state['characters'])}명",
            (916, 397),
            32,
            center=True,
        )
        ui.paragraph(
            "구조선이 해변에 닿았습니다. 버텨 낸 날들이 생존자들의 기록으로 남습니다."
            if rescued
            else "더 이상 야영지에 살아 있는 사람이 없습니다. 새로운 표류에서 다시 도전하세요.",
            (410, 460),
            1000,
            28,
        )
        for index, char in enumerate(state["characters"]):
            label = self.app.content.characters[char["id"]]["name"]
            label += (
                " · 구조"
                if char["status"] == "alive"
                else f" · {char['death']['day']}일 사망"
            )
            ui.text(
                label,
                (410 + index * 260, 580),
                23,
                GREEN if char["status"] == "alive" else MUTED,
            )
        ui.button("save_and_menu", "기록을 남기고 메인으로", (1000, 670, 420, 60))
