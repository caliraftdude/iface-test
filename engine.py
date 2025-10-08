import logging
from enum import Flag, auto, Enum
from typing import Optional, Dict, Any, Union, List
from dataclasses import dataclass
import asyncio
from asyncio import sleep


from game_io.interface import GameUI
from world_manager import WorldManager
from game_object import Object, Room, ObjectFlag



# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

    

class GameState(Enum):
    """Game state enumeration - matches ZIL game states"""
    PLAYING = auto()
    PAUSED = auto()
    ENDED = auto()
    WON = auto()
    LOST = auto()
    QUIT = auto()


class Engine:
    """ Test Engine class to work out how to integrate UI into game code"""
    def __init__(self):
        # Other game state variables as needed
        self.state = GameState.PLAYING

        self.ui: GameUI = None
        self.world_manager: WorldManager = None

        logger.info(f"Game Engine started")


    def initialize_subsystems(self)-> bool:
        """Initialize game state and objects"""
        logger.info(f"Initializing game...")

        try:    
            # Initialize world manager
            self.world_manager = WorldManager()
            self.world_manager.initialize_world()

            # Initialize user interface
            self.ui = GameUI(self)

            logger.info("All subsystems initialized")

        # XXX Need a better exception...
        except Exception as e:
            pass

    def _xxx_get_chars(self) -> str:
        """Get list of characters in the current room"""
        if not self.world_manager or not self.world_manager.current_room:
            return []
        
        chars: List[Object] = [obj for obj in self.world_manager.current_room.contents if obj.has_flag & ObjectFlag.PERSON]

        if len(chars) == 0:
            char_str = "No one else is here."
        elif len(chars) == 1:
            char_str = f"{chars[0].name} is here."
        elif len(chars) == 2:
            char_str = f"{chars[0].name} and {chars[1].name} are here."
        else:
            char_str = ", ".join(f"{char.name}" for char in chars[:-1]) + f", and {chars[-1].name} are here."

        return char_str

    def _xxx_get_objects(self) -> str:
        """Get list of visible objects in the current room"""
        if not self.world_manager or not self.world_manager.current_room:
            return []
        
        objs: List[Object] = [obj for obj in self.world_manager.current_room.contents if not (obj.has_flag & ObjectFlag.PERSON) and obj.is_visible]

        if len(objs) == 0:
            obj_str = "No objects are visible."
        elif len(objs) == 1:
            obj_str = f"{objs[0].get_article()} {objs[0].name} is here."
        elif len(objs) == 2:
            obj_str = f"{objs[0].get_article()} {objs[0].name} and {objs[1].get_article()} {objs[1].name} are here."
        else:
           obj_str = ", ".join(f"{obj.get_article()} {obj.name}" for obj in objs[:-1]) + f", and {objs[-1].get_article()} {objs[-1].name} are here."

        return obj_str
    
    def _xxx_get_exits(self) -> str:
        """Get list of exits from the current room"""
        if not self.world_manager or not self.world_manager.current_room:
            return []
        
        exits = list(self.world_manager.current_room.exits.keys())

        if len(exits) == 0:
            exit_str = "There are no visible exits."
        elif len(exits) == 1:
            exit_str = f"An exit is {exits[0]}."
        elif len(exits) == 2:
            exit_str = f"Exits are {exits[0]} and {exits[1]}."
        else:
            exit_str = "Exits are " + ", ".join(f"{exit}" for exit in exits[:-1]) + f", and {exits[-1]}."

        return exit_str
    
    def _xxx_get_exit_list(self) -> str:
        """Get list of exits from the current room as a list"""
        if not self.world_manager or not self.world_manager.current_room:
            return []
        
        exits: List = list(self.world_manager.current_room.exits.keys())
        exit_str = "".join(f"   {exit}\n" for exit in exits) if exits else "   None"

        return exit_str

    def _xxx_get_player_inventory(self) -> str:
        """Get list of objects in player's inventory"""
        if not self.world_manager or not self.world_manager.player:
            return []
        
        items = self.world_manager.player.inventory
        inventory_str: str = "".join(f"   {item.get_article()} {item.name}\n" for item in items) if items else "   None"
        
        return inventory_str    

    def _xxx_update_ui(self):
        """Update UI state from game state"""
        if not self.ui or not self.world_manager:
            return

        current_room = self.world_manager.get_current_room()

        if current_room:
            self.ui.location = current_room.name
            self.ui.description = current_room.description
            self.ui.characters_present = self._xxx_get_chars()
            self.ui.visible_objects = self._xxx_get_objects()
            self.ui.exits = self._xxx_get_exits()
            self.ui.exit_list = self._xxx_get_exit_list()
            self.ui.inventory = self._xxx_get_player_inventory()

        # Update status line
        # self.ui.score = self.world_manager.evidence_manager.get_evidence_value() if self.world_manager.evidence_manager else 0
        # self.ui.time = self.world_manager.time_manager.get_time_string() if self.world_manager.time_manager else "00:00:00"
        self.ui.score = 125
        self.ui.time = "23:51:56"
        self.ui.moves += 1  # Placeholder, need to track moves in game state


    async def background_loop(self):
        """Becuause prompt_toolkit is async, we need a background loop to run alongside it
           This will handle some time events and other non-critical tasks that need to
           run outside of the main game loop (which are currently not many since the game 
           is turn-based))

           We will take advantage of this to finish up game initialization and get things
           "started" before entering the loop since starting the UI essentially hijacks all
           control flow.
        """

        # Finish any initialization here if needed
        self._xxx_update_ui()
        self.ui.app.invalidate()
        await sleep(1)

        # setup game state..
        pass

        # Any other background tasks can be added
        pass
        
        while self.state == GameState.PLAYING:
            # Update any real-time elements, if any

            # For now, just sleep
            await sleep(2)

            # background tasks, if any
            self._xxx_update_ui()
            self.ui.app.invalidate()  # Force UI refresh
            


    def main_loop(self, buffer:Any):
        """ Main game loop - runs alongside the UI event loop 
            Since the UI hijacks all the control flow, we have to wait until
            user input is provided and then this callback is executed - which will
            then process a 'game turn'.  Anything that should be run outside of
            this 'loop' should happen in the background_loop() function which uses
            async to cooperatively multitask."""
        
        # Presume we are still playing..
        if self.state == GameState.PLAYING:
            # Get player input, noralize it and then clear the b
            command = buffer.text.strip().lower()
            
            if command:

                # Simple command handling
                if command == "look":
                    self.ui.response = "You look around. It's still boring."
                elif command == "inventory":
                    self.ui.response =  "You are carrying:\n" + self._xxx_get_player_inventory()
                elif command.startswith("move"):
                    direction = command.split(" ", 1)[-1]
                    self.location = f"Moved {direction.capitalize()}"
                    self.moves += 1
                else:
                    self.description = f"Unknown command: {command}"

            self.ui.app.invalidate()  # Trigger UI refresh


    def start_game(self):
        """
        Start the game - main game loop Equivalent to ZIL's main routine
        """
        self.ui.run()

        # XXX need to exit and clean up here...
        pass


        # Display intro
        self.interface.display_intro()
        
        # Display initial room
        current_room = self.world_manager.get_current_room()

        if current_room:
            self.interface.display_room(current_room)
        
        # Main game loop
        while self.state == GameState.PLAYING:
            try:
                # Get player input
                command = self.interface.get_input()
                
                if not command:
                    continue
                
                # Process command
                result = self.process_command(command)
                
                # Display result
                if result:
                    self.interface.display_result(result)
                
                # Update game state only if command consumed time
                if result and result.get('consumed_time', True):
                    self.update_game_state()
                
                # Check win/lose conditions
                self.check_game_conditions()
                
            except KeyboardInterrupt:
                self.quit_game()
                break
            except Exception as e:
                logger.error(f"Game error: {e}", exc_info=True)
                self.interface.display_error(str(e))
        
        # Game ended - display appropriate ending
        self.display_ending()

    def process_command(self, command_text: str) -> Dict[str, Any]:
        
        try:
            # Parse the command
            parse_result = self.parser.parse(command_text)
            
            if not parse_result.is_valid:
                return {
                    'status': 'error',
                    'message': parse_result.error_message or "I don't understand that.",
                    'consumed_time': False
                }
            
            # Execute the command
            command_result = self.command_processor.execute(parse_result)
 
            return command_result
            
        except Exception as e:
            pass


    def update_game_state(self):
        """
        Update game state after each turn
        Equivalent to ZIL's per-turn updates
        """
        # Increment move counter
        self.moves += 1
        
        # Advance game time
        self.current_time += 1
        self.time_manager.advance_time(1)
        
        # Process scheduled events
        events = self.time_manager.get_current_events()
        for event in events:
            self.process_event(event)
        
        # Update NPCs
        self.world_manager.update_characters(self.current_time)
        
        # Update score based on evidence collected
        evidence_value = self.world_manager.evidence_manager.get_evidence_value()
        if evidence_value > self.score:
            self.score = evidence_value