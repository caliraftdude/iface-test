from typing import TYPE_CHECKING, Dict, Any, List
from enum import Enum, Flag, auto


##############################################################
# For testing
##############################################################
class ObjectFlag(Flag):
    NONE = 0
    VISITED = auto()
    PERSON = auto()
    PROPER = auto()
    NARTICLE = auto()
    PLURAL = auto()

class Object:
    def __init__(self, n:str, is_vis:bool, flag:ObjectFlag):
        self.name:str = n
        self.is_visible:bool = is_vis
        self.has_flag:ObjectFlag = flag
        self.inventory: List[Object] = list()


    def get_article(self) -> str:
        """Get appropriate article for object"""
        if self.has_flag & ObjectFlag.PROPER or self.has_flag & ObjectFlag.NARTICLE:
            return ""
        if self.has_flag & ObjectFlag.PLURAL:
            return "some"
        
        # Check for vowel start
        if self.name and self.name[0].lower() in 'aeiou':
            return "an"
        
        return "a"
        
class Room:
    def __init__(self, n:str, flag:ObjectFlag, vdesc:str, desc:str):
        self.name = n
        self.has_flag:ObjectFlag = flag
        self.visited_description: str = vdesc
        self.description: str = desc
        self.exits:Dict[str, 'Room'] = dict()   # exits to other rooms
        self.contents:List = list()

##############################################################