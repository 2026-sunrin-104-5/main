"""Public headless game engine and state-management interfaces."""

from .game import GameEngine
from .state import GameState

# Public session interfaces shared by controllers and storage clients.
__all__ = ["GameEngine", "GameState"]
