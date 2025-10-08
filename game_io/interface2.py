from typing import TYPE_CHECKING, Dict, Any, List
from enum import Enum, Flag, auto
from prompt_toolkit import prompt
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.live import Live

# from core.game_object import Room, GameObject
from .output_formatter import OutputFormatter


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
        self.contents:List = list()

##############################################################




class GameInterface:
    """
    Main interface for player interaction
    Handles input, output, and display formatting
    """
    
    def __init__(self):
        """Initialize interface"""
        self.console = Console()
        self.formatter = OutputFormatter()
        self.command_history = InMemoryHistory()
        
        # Display settings
        self.use_color = True
        self.width = 80
        
    def display_intro(self):
        """Display game introduction"""
        intro_text = 'Welcome to Deadline.'
        
        panel = Panel(
            intro_text,
            title="[bold red]DEADLINE[/bold red]",
            border_style="red",
            padding=(1, 2)
        )
        
        self.console.print(panel)
        self.console.print()
    
    def get_input(self, prompt_text: str = "> ") -> str:
        """
        Get input from player with enhanced features
        Includes command history and auto-suggestions
        """
        try:
            user_input = prompt(
                prompt_text,
                history=self.command_history,
                auto_suggest=AutoSuggestFromHistory(),
            )
            return user_input.strip()
        except (EOFError, KeyboardInterrupt):
            return "quit"

    def display_room(self, room: Room):
        """Display room description with objects and exits"""
        if not room:
            return
        
        # Room name
        self.console.print(f"[bold cyan]{room.name}[/bold cyan]")
        
        # Room description
        if room.has_flag & ObjectFlag.VISITED:
            description = room.visited_description or room.description
        else:
            description = room.description
        
        self.console.print(self.formatter.wrap_text(description))
        
        # List visible objects
        visible_objects = []
        for obj in room.contents:
            if obj.is_visible: #and obj != self.engine.world_manager.player:
                visible_objects.append(obj)
        
        if visible_objects:
            self.console.print()
            for obj in visible_objects:
                if obj.has_flag & ObjectFlag.PERSON:
                    self.console.print(f"[yellow]{obj.name} is here.[/yellow]")
                else:
                    article = obj.get_article()
                    if article:
                        self.console.print(f"There is {article} [green]{obj.name}[/green] here.")
                    else:
                        self.console.print(f"[green]{obj.name}[/green] is here.")
        
        # Show exits
        self.console.print()
        exit_text = "There is a simple door to the North"
        self.console.print(f"[dim]{exit_text}[/dim]")
        
        # Show time
        self.console.print()
        self.display_status_line()        
   
    def display_result(self, result: Dict[str, Any]):
        """Display command execution result"""
        message = result.get('message', '')
        status = result.get('status', 'success')
        
        if message:
            if status == 'error':
                self.console.print(f"[red]{message}[/red]")
            elif status == 'warning':
                self.console.print(f"[yellow]{message}[/yellow]")
            else:
                self.console.print(self.formatter.wrap_text(message))
    
    def display_error(self, error_msg: str):
        """Display an error message"""
        self.console.print(f"[bold red]Error: {error_msg}[/bold red]")
    
    def display_status_line(self):
        """Display status line with time, location, and score"""
        from datetime import datetime

        # Get the current date and time as a datetime object, and format to string
        current_datetime = datetime.now()
   
        time_str = current_datetime.strftime("%H:%M:%S")
        score_str = f"Score: {125}"
        moves_str = f"Moves: {35}"
        
        status = f"[{time_str}] | {score_str} | {moves_str}"
        self.console.print(f"[dim]{status}[/dim]")
    
    def display_inventory(self):
        """Display player inventory"""
        inventory = ["Paper", "pencil", "wad of blue lint", "hammer"]
        
        if not inventory:
            self.console.print("You are carrying nothing.")
        else:
            self.console.print("You are carrying:")
            for item in inventory:
                self.console.print(f"  - {item}")
    
    def display_victory(self, score: int):
        """Display victory message"""
        victory_text = 'You have won!'
        
        panel = Panel(
            f"{victory_text}\n\nFinal Score: {score}",
            title="[bold green]CASE SOLVED![/bold green]",
            border_style="green",
            padding=(1, 2)
        )
        
        self.console.print(panel)
    
    def display_failure(self):
        """Display failure message"""
        failure_text = 'You have failed.'
        
        panel = Panel(
            failure_text,
            title="[bold red]CASE UNSOLVED[/bold red]",
            border_style="red",
            padding=(1, 2)
        )
        
        self.console.print(panel)
    
    def display_timeout(self):
        """Display timeout message"""
        timeout_text = 'Time has run out.'
        
        panel = Panel(
            timeout_text,
            title="[bold yellow]TIME'S UP[/bold yellow]",
            border_style="yellow",
            padding=(1, 2)
        )
        
        self.console.print(panel)
    
    def display_quit(self):
        """Display quit message"""
        self.console.print("\n[italic]Thanks for playing Deadline![/italic]")
    
    def confirm(self, message: str) -> bool:
        """Get yes/no confirmation from player"""
        while True:
            response = self.get_input(f"{message} (yes/no) > ")
            response = response.lower()
            if response in ['yes', 'y']:
                return True
            elif response in ['no', 'n']:
                return False
            else:
                self.console.print("Please answer yes or no.")

