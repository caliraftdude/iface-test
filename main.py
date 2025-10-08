from game_io import GameUI
from engine import Engine




def main():
    # Set up some objects to work with..

    # gi = GameInterface()
    # gi.display_intro()
    # gi.display_room(room)
    
    # i:int = 1
    # while(i):
    #     input:str = gi.get_input()
    #     gi.display_result({"message":"You have got to be kidding", "status":"success"})
    #     i = i - 1

    # gi.display_error("You have shit the bed!")
    # gi.display_inventory()
    # gi.display_victory(101)
    # gi.display_failure()
    # gi.display_timeout()
    # gi.display_quit()
    # gi.confirm("Are you seriously going to stick that in there?")

    engine = Engine()
    engine.initialize_subsystems()
    engine.start_game()


    # gi = GameUI()
    # gi.run()



if __name__ == "__main__":
    main()

