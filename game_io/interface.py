"""
Game interface - handles input/output with the player
"""
from typing import TYPE_CHECKING, Optional, Dict, Any, List
from enum import Enum, Flag, auto

from prompt_toolkit import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.layout.containers import VSplit, HSplit, Window
from prompt_toolkit.widgets import Frame, Box
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl
from prompt_toolkit.layout.layout import Layout
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.styles import Style
from prompt_toolkit.application.current import get_app
from prompt_toolkit.history import InMemoryHistory
import asyncio
from asyncio import sleep

# Need for type checking but this would be circular otherwise
if TYPE_CHECKING:
    from engine import Engine
    from game_object import Object, Room, ObjectFlag

# from core.game_object import Room, GameObject
from .output_formatter import OutputFormatter


class GameUI:
    def __init__(self, engine):
        """ The layout is based on expecting a 120x30 sized terminal window - which is customerary on Windows but hardly
        a standard.  This is crude, and should be more sophisticated and determining the actual window size and trying to
        orgainze the layout accordingly.  But this is a start.
        
        The Main information window is split into two panels, left and right.  The left panel is the main game
        information, the right panel has the exit list and the inventory.  The left panel is 75 characters wide, and 25
        characters high.  The right panel is 40 characters wide and 25 characters high.  There is a 2 character padding between the two panels.
        Below the main window is a single line input for commands.  Below that is a status line that is 120 characters wide.
        The status line has the score, time, and moves.
        The input line has a history, so the up and down arrows can be used to scroll through previous commands.

        """
        # game engine instance
        self.engine  = engine

        # Game state variables
        self.location: Optional[str] = str()
        self.description: Optional[str] = str()
        self.characters_present: Optional[str] = str()
        self.visible_objects: Optional[str] = str()
        self.response = str()
        self.exits = str()
        self.exit_list: str = str()
        self.inventory: str = str()

        # Status line variables
        self.score = 0
        self.time = "00:00:00"
        self.moves = 0

        # ui control default sizes
        self._left_panel_width = 75
        self._right_panel_width = 40
        self._main_height = 25

        # UI Controls
        self.left_control = FormattedTextControl(text=self._build_left_panel())
        self.right_control = FormattedTextControl(text=self._build_right_panel())
        self.status_control = FormattedTextControl(text=self._build_status_line())

        # UI layout and controls
        self.command_history = InMemoryHistory()

        self.command_buffer = Buffer(
            history=self.command_history,
            multiline=False,
            accept_handler=self.engine.main_loop
        )

        self.input_window = Window(
            content=BufferControl(buffer=self.command_buffer),
            height=1,
            style="#4AF262"
        )

        self.main_ui = HSplit([
            VSplit([             
                Window(content=self.left_control, wrap_lines = True, width=self._left_panel_width, height=self._main_height),  # No Frame or title
                Window(content=self.right_control, width=self._right_panel_width, height=self._main_height),  # No Frame or title
            ], padding=2),
            self.input_window
        ], padding=1)

        self.root_container = HSplit([
            Frame(self.main_ui, title="DEADLINE"),  # Red title and border
            Window(content=self.status_control, height=1, style="class:status"),
        ])

        self.layout = Layout(self.root_container, focused_element=self.input_window)

        # Key bindings
        self.kb = KeyBindings()
        self.kb.add("c-q")(self._handle_quit)
        self.kb.add("up")(lambda event: event.current_buffer.history_backward())
        self.kb.add("down")(lambda event: event.current_buffer.history_forward())

        # Style class for the UI elements
        self.style = Style.from_dict({
            "frame.border": "#ff0000",  # Red border
            "frame.label": "bg:#000000 #ff0000",  # Red title for DEADLINE
            "command.label": "bg:#000000 #4AF262",  # Light grey title for command input
            "command.border": "#000000", # Black border for command input (hidden)
            "status": "bg:#000000 #ffffff",
            "text-area": "bg:#000000 #ffffff",
            "location": "#00afff",  # Medium blue
            "character": "#ffff00",  # Yellow
            "object": "#00ff00",  # Green
        })

        # Launch the application instance
        self.app = Application(
            layout=self.layout,
            key_bindings=self.kb,
            style=self.style,
            full_screen=True,
            on_invalidate=self._refresh_ui
        )
        # add on_invalidate - to handle the UI refresh more cleanly
        # app.invalidate() cause the event to get called..

    def run(self):
        asyncio.run(self._run_async())

    async def _run_async(self):
        #self.app.create_background_task(self._game_loop())
        self.app.create_background_task(self.engine.background_loop())
        await self.app.run_async()

    async def _game_loop(self):
        # YYY This is processing when there is no user input
        while True:
            await sleep(10)
            self.time = self._tick_time(self.time)
            #self._refresh_ui()
            self.app.invalidate()

    def _handle_quit(self, event):
        # YYY Called if ctrl+q is pressed to exit game - so other cleanup needs to be called
        event.app.exit()

    def _handle_command(self, buffer):
        # YYY called from the UI event loop if there is user input.

        command = buffer.text.strip().lower()
        buffer.text = ""

        if command:
            self.command_history.append_string(command)  # ✅ Add to history manually

            # Simple command handling
            if command == "look":
                self.description = "You look around. It's still boring."
            elif command == "inventory":
                self.inventory = "You have a key and a map."
            elif command.startswith("move"):
                direction = command.split(" ", 1)[-1]
                self.location = f"Moved {direction.capitalize()}"
                self.moves += 1
            else:
                self.description = f"Unknown command: {command}"

        buffer.text = ""  # Clear the input field
        #self._refresh_ui()
        self.app.invalidate()  # Trigger UI refresh

    def _refresh_ui(self, appObject):
        """Refreshes the UI elements with updated game state"""
        self.left_control.text = self._build_left_panel()
        self.right_control.text = self._build_right_panel()
        self.status_control.text = self._build_status_line()

        #get_app().invalidate()


    def _build_left_panel(self):
        """This builds the left panel content on the main window in the UI"""
        return [
            ("class:location", f"{self.location}\n\n"),
            ("", f"{self.description}\n\n"),
            ("class:character", f"{self.characters_present}\n\n"),
            ("class:object", f"{self.visible_objects}\n\n"),
            ("", f"{self.exits}\n\n"),
            ("", f"{self.response}"),
        ]
       

    def _build_right_panel(self):
        """This builds the right panel content on the main window in the UI.  The Exit list and the Inventory"""
        return [
            ("", "Exits:\n"),
            ("class:location", f"{self.exit_list}\n\n"),
            ("", "Inventory:\n"),
            ("class:object", f"{self.inventory}")
        ]
     

    def _build_status_line(self):
        """This builds the status line at the bottom of the UI"""
        text = f"Score: {self.score}    Time: {self.time}    Moves: {self.moves}"
        return [("", text.center(120))]  # Adjust width as needed


    def _tick_time(self, current_time):
        # XXX not needed....
        h, m, s = map(int, current_time.strip("[]").split(":"))
        s += 1
        if s >= 60:
            s = 0
            m += 1
        if m >= 60:
            m = 0
            h = (h + 1) % 24
        return f"{h:02}:{m:02}:{s:02}"

