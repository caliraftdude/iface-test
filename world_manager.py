

import sys
import logging
import importlib
import importlib.util
import inspect
import json

from typing import Dict, Any, Optional, Callable
from pathlib import Path

from game_object import Object, Room, ObjectFlag



# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class WorldManager:
    """
    Central manager for the game world
    Handles all objects, rooms, characters, and their interactions
    """
    
    
    def __init__(self):
        """Initialize world manager with game data"""
        logger.info("World Manager created")

        # self.local_globals: Dict[str, Object] = {}          # local global objects
        # self.global_objects: Dict[str, Object] = {}         # global objects
        # self.global_vars: Dict[str, Any] = {}               # Used to store global variables


        self.objects: Dict[str, Object] = {}                # objects (local)
        self.characters: Dict[str, Object] = {}             # Characters and the player
        self.rooms: Dict[str, Room] = {}

        # Player
        self.player: Optional[Object] = None                # The player
        
        # Subsystem managers
        #self.room_manager = RoomManager()
        #self.character_manager = CharacterManager()
        #self.evidence_manager = EvidenceManager()
            
        # Current state
        self.current_room: Room = None


    def initialize_world(self):
        """Initialize the game world from data"""

        # Load resources in order
        success = True

        # For now, just set up a simple test world
        self.rooms["Plain Room"] = Room("Plain Room",
                                        ObjectFlag.NONE, 
                                        "You have been hee before, the locaction isn't impressive", 
                                        "You are in a very non-descript room that is painfuly uninteresting.  It feels like a cell.")
        self.rooms.get("Plain Room").exits["North"] = None  # No room yet
        self.rooms.get("Plain Room").exits["East"] = None   # No room yet
        self.rooms.get("Plain Room").exits["West"] = None   # No room yet
   
        # Add some objects and characters
        self.characters["Mr. Roper"] = Object("Mr. Roper", True, ObjectFlag.PERSON)
        self.rooms.get("Plain Room").contents.append( self.characters["Mr. Roper"] )

        self.characters["Kermit"] = Object("Kermit the Frog", True, ObjectFlag.PERSON)
        self.rooms.get("Plain Room").contents.append( self.characters["Kermit"] )

        self.objects["Rifle"] = Object("Rifle", True, ObjectFlag.NONE)
        self.rooms.get("Plain Room").contents.append( self.objects["Rifle"] )

        self.objects["Papers"] = Object("Papers", True, ObjectFlag.PLURAL)
        self.rooms.get("Plain Room").contents.append( self.objects["Papers"] )

        self.objects["keys"] = Object("keys", True, ObjectFlag.PLURAL)
        self.rooms.get("Plain Room").contents.append( self.objects["keys"] )
    
        # Create the player
        self.player = Object("Player", True, ObjectFlag.NONE)
        self.characters["Player"] = self.player

        self.objects["Locked Box"] = Object("Locked Box", True, ObjectFlag.NARTICLE)
        self.characters.get("Player").inventory.append( self.objects["Locked Box"] )

        # Set starting room
        self.current_room = self.rooms.get("Plain Room")


        logger.info("World initialized")
        return success
    
    def get_current_room(self) -> Optional[Room]:
        """Get the current room the player is in"""
        return self.current_room
    


