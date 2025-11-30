import re

class InputChecker:
    @staticmethod
    def validate_plate(plate_input):
        if not plate_input or len(plate_input.strip()) == 0:
            return False, "Plate cant be empty"
        
        normalized = plate_input.strip().upper()
        
        if len(normalized) < 4 or len(normalized) > 15:
            return False, "Plate length should be 4-15 chars"
        
        pattern = r'^[A-Z0-9\-]+$'
        if not re.match(pattern, normalized):
            return False, "Use letters, numbers, and hyphens only"
        
        return True, "Plate OK"

    @staticmethod
    def validate_owner_name(name_input):
        if not name_input or len(name_input.strip()) == 0:
            return False, "Name cant be empty"
        
        cleaned = name_input.strip()
        
        if len(cleaned) < 2:
            return False, "Name is too short (min 2 chars)"
        
        if len(cleaned) > 50:
            return False, "Name is too long (max 50)"
        
        if not re.match(r'^[A-Za-z\s]+$', cleaned):
            return False, "Use letters and spaces in name"
        
        return True, "Name OK"

    @staticmethod
    def validate_phone(phone_input):
        if not phone_input or len(phone_input.strip()) == 0:
            return False, "Phone cant be empty"
        
        digits_only = re.sub(r'[\s\-\(\)\.]+', '', phone_input)
        
        if not digits_only.isdigit():
            return False, "Phone should have only digits"
        
        if len(digits_only) < 7 or len(digits_only) > 15:
            return False, "Phone should be 7-15 digits"
        
        return True, "Phone OK"

    @staticmethod
    def validate_spot(spot_input, max_spots):
        try:
            spot_num = int(spot_input)
        except (ValueError, TypeError):
            return False, "Spot must be a number"
        
        if spot_num < 1 or spot_num > max_spots:
            return False, f"Spot must be 1 to {max_spots}"
        
        return True, "Spot OK"

    @staticmethod
    def validate_menu_choice(choice_input, max_choice):
        try:
            choice = int(choice_input)
        except (ValueError, TypeError):
            return False, "Enter a valid number"
        
        if choice < 1 or choice > max_choice:
            return False, f"Choose 1 to {max_choice}"
        
        return True, "Choice OK"

    @staticmethod
    def validate_rate(rate_input):
        try:
            rate_value = float(rate_input)
        except (ValueError, TypeError):
            return False, "Rate must be a number"
        
        if rate_value <= 0:
            return False, "Rate must be positive"
        
        if rate_value > 10000:
            return False, "Rate is too high (max 10000)"
        
        return True, "Rate OK"

    @staticmethod
    def ask_for_input(question, validation_func, *extra_args):
        max_attempts = 5
        attempts = 0
        
        while attempts < max_attempts:
            user_input = input(question)
            is_valid, message = validation_func(user_input, *extra_args)
            
            if is_valid:
                return user_input
            
            print(f"Invalid: {message}")
            attempts += 1
        
        return None
