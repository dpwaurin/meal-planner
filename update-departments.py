import json

def categorize_ingredients():
    """
    Checks all ingredients from meals.json against the existing departments.json.
    Prompts the user to categorize any new ingredients and updates the departments.json file.
    """
    try:
        with open('meals.json', 'r') as f:
            meals_data = json.load(f)
    except FileNotFoundError:
        print("Error: meals.json not found. Please ensure it's in the same directory.")
        return

    try:
        with open('departments.json', 'r') as f:
            department_map = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # Create an empty map if the file doesn't exist or is invalid
        print("departments.json not found or is empty. Creating a new one.")
        department_map = {}

    all_ingredients = set()
    for meal in meals_data:
        if 'ingredients' in meal:
            for ingredient in meal['ingredients']:
                all_ingredients.add(ingredient.lower())
        if 'sides' in meal:
            for side in meal['sides']:
                all_ingredients.add(side.lower())

    new_ingredients = sorted(list(all_ingredients - set(department_map.keys())))
    
    if not new_ingredients:
        print("All ingredients are already categorized. No updates needed.")
        return

    departments = ['dairy', 'produce', 'meat', 'deli', 'frozen', 'house products', 'snacks', 'other']
    department_choices = {str(i + 1): dept for i, dept in enumerate(departments)}

    print("\nThe following new ingredients need to be categorized:")
    for ingredient in new_ingredients:
        print(f"- {ingredient.capitalize()}")

    print("\nAvailable departments:")
    for i, dept in enumerate(departments):
        print(f"{i + 1}. {dept.capitalize()}")
    print("---------------------------------------------------------------------------------------")

    for ingredient in new_ingredients:
        while True:
            choice = input(f"Enter the number for the department for '{ingredient.capitalize()}': ").strip()
            if choice in department_choices:
                department = department_choices[choice]
                department_map[ingredient] = department
                print(f"'{ingredient.capitalize()}' added to '{department}'.")
                break
            else:
                print("Invalid choice. Please enter a number from the list.")

    with open('departments.json', 'w') as f:
        json.dump(department_map, f, indent=4)
    
    print("\ndepartments.json has been updated with the new ingredients.")
    print("You can copy the contents of this file into the web UI's Canvas for use.")

if __name__ == "__main__":
    categorize_ingredients()
