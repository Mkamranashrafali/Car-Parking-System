from parking_system import ParkingManager
from cli_menu import UserInterface
from utilities import clear_screen, success_msg, error_msg, pause_for_user

def main_program():
 try:
     psys = ParkingManager(total_slots=50)
     ui = UserInterface(psys)

     while True:
         x = ui.display_main_menu()

         if x=="1":
             ui.park_vehicle()
         elif x=='2':
             ui.remove_vehicle()
         elif x=="3":
             ui.lookup_vehicle()
         elif x=='4':
             ui.show_all_vehicles()
         elif x=="5":
             ui.show_lot_status()
         elif x=='6':
             ui.calculate_parking_fee()
         elif x=="7":
             ui.show_all_history()
         elif x=='8':
             ui.settings_menu()
         elif x=="9":
             clear_screen()
             print("\n---------------- THANK YOU ----------------\n")
             print("Saving stuff...")
             try:
                 psys.save()
                 success_msg("Saved ok.")
             except:
                 error_msg("Saving failed")
             print("\nBye!\n")
             break
         else:
             error_msg("Wrong input!")
             pause_for_user()

 except KeyboardInterrupt:
     clear_screen()
     print("\nStopped by user")
     print("Trying to save...")
     try:
         psys.save()
         success_msg("Saved ok")
     except:
         error_msg("Save failed")
     print("Exiting...\n")

 except Exception as e:
     error_msg("Something went wrong: "+str(e))
     print("Closing...")
     pause_for_user()

if __name__=="__main__":
    main_program()
