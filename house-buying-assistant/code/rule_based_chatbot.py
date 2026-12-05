# IMPORTS
import re
import json
import sys
import difflib

# DATOS
with open('/Users/urielgilpalma/Desktop/Uni/3r_any/5e_quatri/TVD/house_data.json') as f:
    data = json.load(f)

# EJ 1: Añadir Casa
house = { "id": 26,
      "type":"rent",
      "bedrooms": "4",
      "bathrooms": "2",
      "price": "8000",
      "square_meters": "170",
      "floor":"1",
      "elevator":"Yes",
      "commercial_use":"Yes",
      "terrace": "Yes",
      "location": "Barcelona"
    }
data['houses'].append(house)

# EJ 6: Añadir preguntas
new_questions = [{
      "question": "Are you looking to buy or rent a house?",
      "type": "multichoice",
      "prompt": "Enter your choice: ",
      "answer_key": "type",
      "weight": 50.0
    },
    {
      "question": "What is your household's monthly income?",
      "type": "numerical",
      "prompt": "Enter your monthly household income in euros: ",
      "answer_key": "income"
    },
    {
      "question": "Which floor would you like to live on?",
      "type": "numerical",
      "prompt": "Enter the floor you would like: ",
      "answer_key": "floor"
    },
    {
    "question": "Would you like a property with a terrace?",
    "type": "multichoice",
    "prompt": "Enter your choice: ",
    "answer_key": "terrace"
    },
    {
      "question": "Would you like a property with an elevator?",
    "type": "multichoice",
    "prompt": "Enter your choice: ",
    "answer_key": "elevator",
    },  
    {"question": "Will you use the property for commercial purposes?",
    "type": "multichoice",
    "prompt": "Enter your choice: ",
    "answer_key": "commercial_use"}
]

data['questions'].extend(new_questions)

# -------------------------
# SISTEMA DE DIÁLOG
# -------------------------
def print_question(question, possible_options = []):
    print('\n'+question)
    if not len(possible_options) == 0:
      print("Options:", ", ".join(sorted(possible_options, reverse=True))) # Reversed para que salga primero el "Yes" y luego el "No"

def initialize_available_options(house_data, available_options):
    for house in house_data['houses']:
        for key, value in house.items():
            available_options.setdefault(key, set()).add(value)

def string2float(str_num):
    """Convierte cadenas numéricas individuales ('10k', '800') a float."""
    if not str_num:
        return None
    
    val_clean = str_num.lower().replace(',', '.').strip()
    multiplier = 1
    
    if val_clean[-1] == 'k':
        val_clean = val_clean[:-1]
        multiplier = 1000
    elif val_clean[-1] == 'm':
        val_clean = val_clean[:-1]
        multiplier = 1000000
    try:
        return float(val_clean) * multiplier
    except ValueError:
        return None
        

def extract_and_parse_number(text):
    """
    Usa expresiones regulares para ENCONTRAR un patrón numérico en una frase,
    usa string2float para CONVERTIRLO, y lo devuelve en formato string.
    """
    pattern = r'(\d+(?:[\.,]\d+)?\s*[kmKM]?)'
    
    match = re.search(pattern, text)
    if match:
        extracted_str = match.group(1).replace(" ", "")
        num = string2float(extracted_str)
        if num is not None:
            return str(int(num)) if num.is_integer() else str(num)
    return ''

# EJ 3: Poder salir en cualquier momento con 'quit'   
def quit_answer(answer):
    if answer.lower().strip() in {"quit", "exit"}:
        while True:
            confirm = input("\nAre you sure you want to exit the dialogue? (Yes/No): ").strip().lower()
            if confirm in {'yes', 'y'}:
                print("\n" + data["end_message"] + "\n")
                sys.exit()
            elif confirm in {'no', 'n'}:
                print("[INFO] Action cancelled. Resuming dialogue...")
                return True 
            else:
                print("[!] Invalid response. Please answer Yes or No.")
    return False

# EJ 5: Poder saltarse una pregunta
def no_matter(answer):  
    return answer.lower().strip() in {"any", "skip"}

# Comprobar si el usuario quiere volver atrás
def is_back_command(answer):
    return answer.lower().strip() in {"back", "undo"}

def is_restart_command(answer):
    return answer.lower().strip() in {"restart", "reset"}

def get_numerical_ranges(house_data):
    """Calcula automáticamente el min y max de cada campo numérico del JSON."""
    ranges = {}
    for house in house_data['houses']:
        for key, val in house.items():
            num_val = string2float(str(val))
            if num_val is not None:
                if key not in ranges:
                    ranges[key] = {'min': num_val, 'max': num_val}
                else:
                    ranges[key]['min'] = min(ranges[key]['min'], num_val)
                    ranges[key]['max'] = max(ranges[key]['max'], num_val)
    return ranges

def process_numerical_question(question, ranges):
    answer_key = question['answer_key']
    prompt = question['prompt']
    
    if answer_key in ranges:
        min_v = int(ranges[answer_key]['min'])
        max_v = int(ranges[answer_key]['max'])
        prompt = f"{prompt.rstrip()} (Available range: {min_v} - {max_v}): "

    print_question(question['question']) 
    while True:
        answer = input(prompt)
        if quit_answer(answer):
            print_question(question['question'])
            continue
            
        if is_back_command(answer):
            return '__BACK__'
        
        if is_restart_command(answer):
            return '__RESTART__'
            
        if no_matter(answer):
            return answer
            
        value = extract_and_parse_number(answer)
        if value != '':
            return value
        
        print("[!] Input not recognized. Please enter a valid number or 'any'.")
        
def match_categorical_option(answer, options):
    """
    Busca la opción más adecuada usando coincidencia exacta, subcadenas o erratas.
    Devuelve (opcion_encontrada, tipo_de_coincidencia).
    """
    answer_clean = answer.lower().strip()
    options_map = {opt.lower().strip(): opt for opt in options}
    
    if answer_clean in options_map.keys():
        return options_map[answer_clean], 'exact'
        
    substring_matches = [opt for opt in options if answer_clean in opt.lower() or opt.lower() in answer_clean]
    
    if len(substring_matches) == 1:
        return substring_matches[0], 'partial'
        
    close_matches = difflib.get_close_matches(answer_clean, list(options_map.keys()), n=1, cutoff=0.6)
    if close_matches:
        return options_map[close_matches[0]], 'errata'
    
    return None, 'none'

def process_multichoice_question(question, options):
    print_question(question['question'], options)
    
    while True:
        answer = input(question['prompt']).strip()
        
        if quit_answer(answer):
            print_question(question['question'], options)
            continue
        
        if is_back_command(answer):
            return '__BACK__'
        
        if is_restart_command(answer):
            return '__RESTART__'
            
        if no_matter(answer):
            return answer
            
        matched_option, match_type = match_categorical_option(answer, options)
        
        if match_type == 'exact':
            return matched_option
            
        elif match_type in ('partial', 'errata'):
            confirm = input(f"Did you mean '{matched_option}'? (Yes/No): ").strip()            
    
            if confirm.lower().strip() in ['yes', 'y']:
                return matched_option
            else:
                print("\nLet's try again.")
                print_question(question['question'], options)
                
        else:
            print(f"\n[!] Option not recognized: '{answer}'.")
            print(f"    Please choose from: {', '.join(options)}")

def home_distance(house, user_preferences, question_map):
    """
    Calcula la distancia k-NN.
    Trata el precio como un límite máximo (budget ceiling).
    """
    distance = 0.0
    matches = []
    mismatches = []
    
    for key, user_val in user_preferences.items():
        if key == 'income':
            continue
            
        house_val = house[key]            
        meta = question_map[key]
        q_type = meta['type']
        weight = meta['weight']
        
        # OTROS CASOS NUMÉRICOS
        if q_type == 'numerical':
            h_num = string2float(str(house_val))
            u_num = string2float(str(user_val))
            
            if h_num is None or u_num is None:
                continue
            
            if key == 'price' and h_num <= u_num: # price y se cumple budget -> dist=0 
                matches.append(f"Price: {int(h_num)}€ (<= max {int(u_num)}€)")
            
            else: 
                diff = abs(h_num - u_num)
        
                if diff == 0:
                    matches.append(f"{key.capitalize()}: {int(h_num)}")
                else:
                    rel_diff = (diff / u_num) if u_num != 0 else diff
                    distance += rel_diff * weight
                    mismatches.append(f"{key.capitalize()} is {int(h_num)} (wanted {int(u_num)})")
                    
        # CASO CATEGÓRICO / MULTICHOICE
        else:
            if str(house_val).lower() == str(user_val).lower():
                matches.append(f"{key.capitalize()}: {house_val}")
            else:
                distance += weight
                mismatches.append(f"{key.capitalize()} is '{house_val}' (wanted '{user_val}')")
                
    return distance, matches, mismatches

# EJ 4: Encontrar la casa más adecuada según las preferencias del usuario
def find_suitable_houses(house_data, user_preferences, questions_data, top_k=3):
    houses_with_distance = []
    exact_matches = []
    
    raw_income = user_preferences.get("income", None)
    income = float(raw_income) if raw_income is not None else None # Obtener income (None si se omitió con 'any' o 'skip')
    
    preferred_type = user_preferences.get("type", "")

    question_map = { question['answer_key']: {'type': question['type'], 'weight': question.get('weight', 1.0)} for question in questions_data }
        
    for house in house_data:
        price = string2float(house["price"])
        house_type = house["type"]

        # Comprobación del tipo de casa (si se pide rent y la casa es sale, se ignora por completo)
        if preferred_type == "rent" and house_type != "rent":
            continue

        # Comprobación del 35% del ingreso para cualquier propiedad de alquiler
        if house_type == "rent" and income is not None:
            if price > 0.35 * income:
                continue

        # Distancia k-NN 
        dist, matches, mismatches = home_distance(house, user_preferences, question_map)

        if dist == 0.0:
            exact_matches.append(house)
        else:
            houses_with_distance.append((dist, house, matches, mismatches))

    # Ordenar las casas similares por distancia
    houses_with_distance.sort(key=lambda x: x[0])
    similar_houses = houses_with_distance[:top_k]
    exact_matches.sort(key=lambda x: string2float(x["price"]))
    
    return exact_matches, similar_houses, income

def print_suitable_houses(suitable_houses, income):
    if suitable_houses:
        for house_result in suitable_houses:
            if isinstance(house_result, tuple):
                _, house, _, mismatches = house_result
            else:
                house = house_result
                mismatches = []
                
            is_rent = house["type"] == "rent"
            
            for key, value in house.items():
                label = "House ID" if key == "id" else key.replace("_", " ").title()

                if key == "price":
                    clean_price = int(string2float(value))
                    if is_rent:
                        if income is not None and income > 0:
                            print(f"{label}: {clean_price}€ <= 35% of household income of {int(income)}€")
                        else:
                            print(f"{label}: {clean_price}€ (Income requirement skipped)")
                    else:
                        # En caso de venta (sale), imprime el precio normal con €
                        print(f"{label}: {clean_price}€")
                
                elif key == "square_meters":
                    print(f"{label}: {value} m^2")
                else: # Caso Normal (no price)
                    print(f"{label}: {value}")
            
            if mismatches:
                print(f"== {len(mismatches)} MISMATCHES ==")
                for mismatch in mismatches:
                    print(f"- {mismatch}")

            print("--------------------------------------------")
    else:
        print("Sorry, no suitable houses match your preferences. \n")

def initial_text():
    print(r"""
     _    _  ____  _    _  _____ ______   ____  _    ___     _______ _   _  _____  
    | |  | |/ __ \| |  | |/ ____|  ____| |  _ \| |  | \ \   / /_   _| \ | |/ ____| 
    | |__| | |  | | |  | | (___ | |__    | |_) | |  | |\ \_/ /  | | |  \| | |  __  
    |  __  | |  | | |  | |\___ \|  __|   |  _ <| |  | | \   /   | | | . ` | | |_ | 
    | |  | | |__| | |__| |____) | |____  | |_) | |__| |  | |   _| |_| |\  | |__| | 
    |_|  |_|\____/ \____/|_____/|______|_|____/_\____/   |_|  |_____|_| \_|\_____| 
             /\    / ____/ ____|_   _|/ ____|__   __|/\   | \ | |__   __|           
            /  \  | (___| (___   | | | (___    | |  /  \  |  \| |  | |              
           / /\ \  \___ \\___ \  | |  \___ \   | | / /\ \ | . ` |  | |              
          / ____ \ ____) |___) |_| |_ ____) |  | |/ ____ \| |\  |  | |              
         /_/    \_\_____/_____/|_____|_____/   |_/_/    \_\_| \_|  |_|                                                                                          
        """)
    print('\n'+data["start_message"])
    print(""" For each of the following questions, enter a valid option or a value within the specified range.

    Other available commands:
    • skip / any  : Pass this question / select any
    • back / undo : Go back and edit your previous response
    • reset / restart : Restart the dialogue from the beginning
    • quit / exit : Exit the program
    
 Let's begin.""")

# ----------------
# PROCEDIMIENTO
# ----------------
user_preferences, available_options = {}, {} 
initialize_available_options(data, available_options)
numerical_ranges = get_numerical_ranges(data)

questions = data['questions']
idx = 0
initial_text()
while True:
    while idx < len(questions):
        question = questions[idx]
        answer_key = question['answer_key']
        possible_options = list(available_options.get(answer_key, set()))

        if question['type'] == 'numerical':
            answer = process_numerical_question(question, numerical_ranges)
        else:
            answer = process_multichoice_question(question, possible_options)

        # OPCIÓN A: El usuario pide ir hacia atrás
        if answer == '__BACK__':
            if idx > 0:
                idx -= 1
                prev_key = questions[idx]['answer_key']
                user_preferences.pop(prev_key, None)
                print(f"\n[INFO] Repeating previous question...")
            else:
                print("\n[INFO] You are already in the first question, you cannot go back.")
            continue

        # OPCIÓN B: El usuario pide reiniciar el diálogo
        if answer == '__RESTART__':
            if input("Are you sure you want to restart the dialogue? (Yes/No): ").strip().lower() in ['yes', 'y']:
                user_preferences.clear()
                idx = 0
                print("\n[INFO] Dialogue restarted. All previous answers have been cleared.")
                initial_text()
                continue
            else:
                print("\n[INFO] Restart cancelled. Resuming dialogue...")
                continue

        # OPCIÓN C: El usuario salta la pregunta
        if no_matter(answer):
            idx += 1
            continue

        # OPCIÓN D: Respuesta válida
        user_preferences[answer_key] = answer
        idx += 1

    print("\n[INFO] Searching for the houses that suit you the most ...")
    exact_matches, similar_houses, income = find_suitable_houses(data["houses"], user_preferences, data['questions'])

    if exact_matches:
        print(f"\n=== {len(exact_matches)} EXACT MATCH(ES) ===")
        print("\nBased on your preferences, the most suitable houses are:\n")
        print_suitable_houses(exact_matches, income)
    else:
        print("\n=== THERE'S NO EXACT MATCHES ===")
        print("\nBased on your preferences, some similar houses are:\n")
        print_suitable_houses(similar_houses, income)

    # MENÚ FINAL
    while True:
        print("\nWhat would you like to do next?")
        print("1. Modify the last answer (back)")
        print("2. Adjust a preference")
        print("3. Restart the search (reset)")
        print("4. Quit")
        
        action = input("Choose 1-4: ").strip().lower()

        if action in {"1", "back", "undo"}:
            idx = len(questions) - 1
            last_key = questions[idx]['answer_key']
            user_preferences.pop(last_key, None)
            print("\n[INFO] Repeating the last question...")
            break

        if action in {"2", "adjust", "edit"}:
            print("\nWhich preference would you like to change?")
            for question_idx, question in enumerate(questions, start=1):
                print(f"{question_idx}. {question['question']}")

            while True:
                selection = input(f"Choose 1-{len(questions)} (or 0 to cancel): ").strip()
                if selection.isdigit() and 0 <= int(selection) <= len(questions):
                    break
                print("[!] Invalid choice. Please select a question number.")

            if int(selection) == 0:
                print("\n[INFO] Action canceled.")
                continue
            
            question = questions[int(selection) - 1]
            answer_key = question['answer_key']
            possible_options = list(available_options.get(answer_key, set()))
            if question['type'] == 'numerical':
                answer = process_numerical_question(question, numerical_ranges)
            else:
                answer = process_multichoice_question(question, possible_options)

            if answer == '__BACK__':
                print("\n[INFO] Preference unchanged.")
                continue
            elif no_matter(answer):
                user_preferences.pop(answer_key, None)
            elif answer == '__RESTART__':
                print("\n[INFO] To restart the search, choose the third option.")
                continue
            else:
                user_preferences[answer_key] = answer
                print("\n[INFO] Preference updated.")
                if answer_key == "type":
                    if answer == "rent":
                        print("[REMINDER] You changed the property type to RENT.")
                        print("[REMINDER] Remember to adjust your household income and rental budget accordingly.")
                    elif answer == "sale":
                        print("[REMINDER] You changed the property type to SALE.")
                        print("[REMINDER] Remember to adjust your budget accordingly.")
            break

        if action in {"3", "reset", "restart"}:
            user_preferences.clear()
            idx = 0
            print("\n[INFO] All preferences cleared. Restarting the search...")
            initial_text()
            break

        if action in {"4", "quit", "exit"}:
            print("\n" + data["end_message"] + "\n")
            sys.exit()

        print("[!] Invalid choice. Please enter 1, 2, 3, or 4.")