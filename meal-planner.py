# meal_planner.py
import json
import random
from collections import Counter

def load_data(filename):
    """
    Loads data from a JSON file.

    Args:
        filename (str): The name of the JSON file to load.

    Returns:
        dict or list: The data loaded from the JSON file.
                      Returns None if the file is not found.
    """
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from '{filename}'. Please check the file format.")
        return None

def generate_meal_plan(meals, num_meals, tag_constraints=None):
    """
    Generates a meal plan with specified tag constraints.

    Args:
        meals (list): A list of meal dictionaries.
        num_meals (int): The number of meals to select for the plan.
        tag_constraints (dict): A dictionary of tag limits, e.g., {'chicken': 2, 'slow-cooker': 1}.

    Returns:
        list: A list of selected meal dictionaries.
    """
    if not meals:
        print("Error: No meals available to generate a plan.")
        return []

    # Filter out meals with tags that exceed the constraints in the initial pool
    available_meals = list(meals)
    plan = []
    
    # Process constraints to ensure they are handled properly
    if tag_constraints:
        tag_constraints = {k.lower(): v for k, v in tag_constraints.items()}
    else:
        tag_constraints = {}
    
    # Track the number of each tag used in the current plan
    used_tags = Counter()

    for _ in range(num_meals):
        eligible_meals = []
        for meal in available_meals:
            # Check if adding this meal would violate any constraint
            is_eligible = True
            for tag in meal.get('tags', []):
                tag_lower = tag.lower()
                if tag_lower in tag_constraints and used_tags[tag_lower] >= tag_constraints[tag_lower]:
                    is_eligible = False
                    break
            if is_eligible:
                eligible_meals.append(meal)
        
        if not eligible_meals:
            print("Could not find a meal that satisfies all constraints. Regenerating with current plan.")
            # If no eligible meals found, we have to break the loop or change logic.
            # For this simple script, we'll just stop and return what we have.
            break

        # Select a random meal from the eligible list
        selected_meal = random.choice(eligible_meals)
        plan.append(selected_meal)
        
        # Update the used tags counter
        for tag in selected_meal.get('tags', []):
            used_tags[tag.lower()] += 1

        # Remove the selected meal from the available pool to avoid duplicates
        available_meals.remove(selected_meal)

    return plan

def generate_grocery_list(meal_plan, essentials):
    """
    Generates a consolidated grocery list from the meal plan and essentials.

    Args:
        meal_plan (list): A list of meal dictionaries.
        essentials (list): A list of essential grocery items.

    Returns:
        list: A sorted list of unique grocery items.
    """
    grocery_list = set(essentials)
    for meal in meal_plan:
        for ingredient in meal.get('ingredients', []):
            grocery_list.add(ingredient)
        for side in meal.get('sides', []):
            grocery_list.add(side)
            
    return sorted(list(grocery_list))

def display_plan_and_list(plan, grocery_list):
    """
    Prints the generated meal plan and grocery list to the console.

    Args:
        plan (list): The list of meal dictionaries.
        grocery_list (list): The list of grocery items.
    """
    if not plan:
        print("\nMeal plan could not be generated.")
        return

    print("\n--- Your Weekly Meal Plan ---")
    for i, meal in enumerate(plan):
        print(f"Day {i+1}: {meal['name']} (Tags: {', '.join(meal.get('tags', []))})")

    print("\n--- Your Grocery List ---")
    for item in grocery_list:
        print(f"- {item}")

def main():
    """Main function to run the meal planner script."""
    meals_data = load_data('meals.json')
    essentials_data = load_data('grocery_essentials.json')

    if not meals_data:
        return

    print("Welcome to the Meal Planner!")
    num_meals = 7
    
    while True:
        # Get user input for tag constraints
        constraints_input = input("\nEnter tag constraints (e.g., 'chicken:2, slow-cooker:1') or press Enter to skip: ")
        tag_constraints = {}
        if constraints_input:
            try:
                for item in constraints_input.split(','):
                    tag, count = item.strip().split(':')
                    tag_constraints[tag.strip()] = int(count.strip())
            except ValueError:
                print("Invalid format. Please use 'tag:number' and separate with commas.")
                continue

        # Generate a new meal plan
        meal_plan = generate_meal_plan(meals_data, num_meals, tag_constraints)
        grocery_list = generate_grocery_list(meal_plan, essentials_data or [])
        
        display_plan_and_list(meal_plan, grocery_list)

        # Allow user to keep or regenerate the plan
        choice = input("\nKeep this plan? (yes/no/keep-some): ").lower()
        if choice == 'yes':
            print("Great! Enjoy your meals!")
            break
        elif choice == 'keep-some':
            kept_meals_indices_str = input("Enter the day numbers to keep (e.g., '1, 3, 5'): ")
            try:
                kept_indices = [int(i.strip()) - 1 for i in kept_meals_indices_str.split(',')]
                
                # Create a new list of meals to regenerate from
                meals_to_regenerate = list(meals_data)
                
                # Keep the selected meals and remove them from the regeneration pool
                new_plan = []
                for i in kept_indices:
                    if 0 <= i < len(meal_plan):
                        kept_meal = meal_plan[i]
                        new_plan.append(kept_meal)
                        # Remove the kept meal from the available regeneration pool
                        try:
                            meals_to_regenerate.remove(kept_meal)
                        except ValueError:
                            pass # Meal already removed or not in the main list
                
                # Recalculate constraints for the remaining spots
                num_to_generate = num_meals - len(new_plan)
                
                # Recalculate used tags based on kept meals
                used_tags = Counter()
                for meal in new_plan:
                    for tag in meal.get('tags', []):
                        used_tags[tag.lower()] += 1
                
                # Update tag constraints for the new generation round
                new_constraints = {}
                for tag, limit in tag_constraints.items():
                    remaining = limit - used_tags.get(tag, 0)
                    if remaining > 0:
                        new_constraints[tag] = remaining

                # Generate the rest of the plan
                remaining_meals = generate_meal_plan(meals_to_regenerate, num_to_generate, new_constraints)
                final_plan = new_plan + remaining_meals
                
                # Final display
                final_grocery_list = generate_grocery_list(final_plan, essentials_data or [])
                display_plan_and_list(final_plan, final_grocery_list)

                # Prompt to exit or continue
                final_choice = input("\nKeep this final plan? (yes/no): ").lower()
                if final_choice == 'yes':
                    print("Enjoy your meals!")
                    break
                else:
                    print("Starting over to generate a new plan.")
                    
            except (ValueError, IndexError):
                print("Invalid input. Please enter valid day numbers separated by commas.")
                continue
        elif choice == 'no':
            print("Generating a new plan...")
        else:
            print("Invalid choice. Please enter 'yes', 'no', or 'keep-some'.")

if __name__ == "__main__":
    main()
