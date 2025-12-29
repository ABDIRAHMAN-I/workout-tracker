#!/usr/bin/env python3
"""
Workout Tracker Exercise Manager
Easy way to add/edit/remove exercises without manually editing HTML
"""

import json
import re

def read_exercises_from_html(filepath='index.html'):
    """Extract exercise database from HTML file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the EXERCISE_DATABASE section
    match = re.search(r'const EXERCISE_DATABASE = ({[\s\S]*?});', content)
    if not match:
        raise ValueError("Could not find EXERCISE_DATABASE in HTML file")
    
    # Convert JS object to JSON-parseable format
    js_object = match.group(1)
    # Replace single quotes with double quotes for JSON
    js_object = re.sub(r"'", '"', js_object)
    # Remove trailing commas before closing braces/brackets
    js_object = re.sub(r',(\s*[}\]])', r'\1', js_object)
    
    exercises = json.loads(js_object)
    return exercises, content

def write_exercises_to_html(exercises, content, filepath='index.html'):
    """Write updated exercise database back to HTML file"""
    
    # Convert exercises dict to JavaScript object format
    js_lines = ["        const EXERCISE_DATABASE = {"]
    
    for muscle_group, exercise_list in exercises.items():
        js_lines.append(f"            {muscle_group}: [")
        for exercise in exercise_list:
            notes_str = exercise.get('notes', '')
            js_lines.append(f"                {{ id: '{exercise['id']}', name: '{exercise['name']}', notes: '{notes_str}' }},")
        js_lines.append("            ],")
    
    js_lines.append("        };")
    
    js_code = '\n'.join(js_lines)
    
    # Replace the old EXERCISE_DATABASE with new one
    new_content = re.sub(
        r'const EXERCISE_DATABASE = {[\s\S]*?};',
        js_code,
        content
    )
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"✅ Updated {filepath}")

def list_exercises(exercises):
    """Display all exercises organized by muscle group"""
    for muscle_group, exercise_list in exercises.items():
        print(f"\n🔹 {muscle_group.upper()}")
        for i, exercise in enumerate(exercise_list, 1):
            notes = f" ({exercise['notes']})" if exercise['notes'] else ""
            print(f"  {i}. {exercise['name']}{notes}")

def add_exercise(exercises, muscle_group, name, notes=''):
    """Add a new exercise to a muscle group"""
    if muscle_group not in exercises:
        print(f"❌ Muscle group '{muscle_group}' not found")
        return False
    
    # Generate new ID
    existing_ids = [ex['id'] for ex in exercises[muscle_group]]
    id_nums = [int(id.split('_')[1]) for id in existing_ids if '_' in id]
    new_id_num = max(id_nums) + 1 if id_nums else 1
    new_id = f"{muscle_group}_{new_id_num}"
    
    new_exercise = {
        'id': new_id,
        'name': name,
        'notes': notes
    }
    
    exercises[muscle_group].append(new_exercise)
    print(f"✅ Added: {name} to {muscle_group}")
    return True

def rename_exercise(exercises, muscle_group, old_name, new_name):
    """Rename an existing exercise"""
    if muscle_group not in exercises:
        print(f"❌ Muscle group '{muscle_group}' not found")
        return False
    
    for exercise in exercises[muscle_group]:
        if exercise['name'] == old_name:
            exercise['name'] = new_name
            print(f"✅ Renamed: '{old_name}' → '{new_name}'")
            return True
    
    print(f"❌ Exercise '{old_name}' not found in {muscle_group}")
    return False

def remove_exercise(exercises, muscle_group, name):
    """Remove an exercise"""
    if muscle_group not in exercises:
        print(f"❌ Muscle group '{muscle_group}' not found")
        return False
    
    original_length = len(exercises[muscle_group])
    exercises[muscle_group] = [ex for ex in exercises[muscle_group] if ex['name'] != name]
    
    if len(exercises[muscle_group]) < original_length:
        print(f"✅ Removed: {name} from {muscle_group}")
        return True
    else:
        print(f"❌ Exercise '{name}' not found in {muscle_group}")
        return False

def interactive_menu():
    """Interactive menu for managing exercises"""
    exercises, content = read_exercises_from_html()
    
    while True:
        print("\n" + "="*50)
        print("💪 WORKOUT TRACKER - EXERCISE MANAGER")
        print("="*50)
        print("\n1. List all exercises")
        print("2. Add new exercise")
        print("3. Rename exercise")
        print("4. Remove exercise")
        print("5. Save and exit")
        print("6. Exit without saving")
        
        choice = input("\nChoose option (1-6): ").strip()
        
        if choice == '1':
            list_exercises(exercises)
        
        elif choice == '2':
            muscle_group = input("\nMuscle group (chest/back/shoulders/arms/legs/core/traps): ").strip().lower()
            name = input("Exercise name: ").strip()
            notes = input("Notes (optional): ").strip()
            add_exercise(exercises, muscle_group, name, notes)
        
        elif choice == '3':
            muscle_group = input("\nMuscle group: ").strip().lower()
            old_name = input("Current exercise name: ").strip()
            new_name = input("New exercise name: ").strip()
            rename_exercise(exercises, muscle_group, old_name, new_name)
        
        elif choice == '4':
            muscle_group = input("\nMuscle group: ").strip().lower()
            name = input("Exercise name to remove: ").strip()
            confirm = input(f"Are you sure you want to remove '{name}'? (yes/no): ").strip().lower()
            if confirm == 'yes':
                remove_exercise(exercises, muscle_group, name)
        
        elif choice == '5':
            write_exercises_to_html(exercises, content)
            print("\n✅ Changes saved! Refresh your browser to see updates.")
            break
        
        elif choice == '6':
            print("\n❌ Exiting without saving changes.")
            break
        
        else:
            print("\n❌ Invalid option. Please choose 1-6.")

if __name__ == '__main__':
    print("💪 Workout Tracker Exercise Manager")
    print("\nThis script helps you manage exercises without editing HTML directly.")
    
    try:
        interactive_menu()
    except FileNotFoundError:
        print("\n❌ Error: index.html not found. Make sure you're in the correct directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
