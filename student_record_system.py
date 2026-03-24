import json
import os

# Configuration
DATA_FILE = "students.json"

def load_data():
    """Load student data from JSON file. Create file if missing."""
    if not os.path.exists(DATA_FILE):
        # Create an empty list if file does not exist
        with open(DATA_FILE, "w") as f:
            json.dump([], f)
        return []

    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            return data
    except (json.JSONDecodeError, IOError):
        # Return empty list if there's an error reading the file
        return []

def save_data(students):
    """Save the list of students into the JSON file."""
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(students, f, indent=4)
    except IOError as e:
        print(f"Error saving data: {e}")

def add_student():
    """Add a new student record."""
    students = load_data()
    
    print("\n--- Add Student ---")
    
    # ID is unique. If list is empty, start with 1, otherwise next higher ID.
    new_id = 1
    if students:
        new_id = max(s['id'] for s in students) + 1
    
    name = input("Enter Name: ").strip()
    if not name:
        print("Name cannot be empty!")
        return

    age_input = input("Enter Age: ").strip()
    if not age_input.isdigit():
        print("Invalid Age! Please enter a numeric value.")
        return
    age = int(age_input)

    course = input("Enter Course: ").strip()
    if not course:
        print("Course cannot be empty!")
        return

    # Create new student dictionary
    new_student = {
        "id": new_id,
        "name": name,
        "age": age,
        "course": course
    }
    
    students.append(new_student)
    save_data(students)
    print(f"Student '{name}' added successfully with ID: {new_id}")

def view_students():
    """Display all student records in a tabular format."""
    students = load_data()
    
    print("\n--- Student Records ---")
    if not students:
        print("No student records found.")
        return

    # Define headers and column widths
    headers = ["ID", "Name", "Age", "Course"]
    # Dynamic width calculation based on content
    id_w = max(len("ID"), max(len(str(s['id'])) for s in students)) + 2
    name_w = max(len("Name"), max(len(str(s['name'])) for s in students)) + 2
    age_w = max(len("Age"), max(len(str(s['age'])) for s in students)) + 2
    course_w = max(len("Course"), max(len(str(s['course'])) for s in students)) + 2

    # Print Table Header
    border = f"+{'-' * id_w}+{'-' * name_w}+{'-' * age_w}+{'-' * course_w}+"
    print(border)
    print(f"|{'ID'.center(id_w)}|{'Name'.center(name_w)}|{'Age'.center(age_w)}|{'Course'.center(course_w)}|")
    print(border)

    # Print Data Rows
    for s in students:
        print(f"|{str(s['id']).center(id_w)}|{s['name'].ljust(name_w)}|{str(s['age']).center(age_w)}|{s['course'].ljust(course_w)}|")
    
    print(border)

def update_student():
    """Update student details by ID."""
    students = load_data()
    if not students:
        print("\nNo records available to update.")
        return

    view_students()
    try:
        user_input = input("\nEnter Student ID to update: ").strip()
        if not user_input:
            return
        target_id = int(user_input)
    except ValueError:
        print("Invalid input! Please enter a numeric ID.")
        return

    # Find the student
    student_to_update = None
    for s in students:
        if s.get('id') == target_id:
            student_to_update = s
            break
    
    if student_to_update is None:
        print(f"No student found with ID: {target_id}")
        return

    # Explicitly check for student_to_update to satisfy linter
    if student_to_update:
        print(f"Updating records for ID {target_id}. Leave blank to keep current value.")
        
        name = input(f"Enter New Name [{student_to_update.get('name')}]: ").strip()
        if name:
            student_to_update['name'] = name
            
        age_str = input(f"Enter New Age [{student_to_update.get('age')}]: ").strip()
        if age_str:
            if age_str.isdigit():
                student_to_update['age'] = int(age_str)
            else:
                print("Invalid age input. Keeping original age.")
                
        course = input(f"Enter New Course [{student_to_update.get('course')}]: ").strip()
        if course:
            student_to_update['course'] = course

        save_data(students)
        print(f"Record for ID {target_id} updated successfully.")

def delete_student():
    """Delete a student record by ID."""
    students = load_data()
    if not students:
        print("\nNo records available to delete.")
        return

    view_students()
    try:
        user_input = input("\nEnter Student ID to delete: ").strip()
        if not user_input:
            return
        target_id = int(user_input)
    except ValueError:
        print("Invalid input! Please enter a numeric ID.")
        return

    # Create new list without the target student
    original_length = len(students)
    students = [s for s in students if s.get('id') != target_id]
    
    if len(students) == original_length:
        print(f"No student found with ID: {target_id}")
    else:
        save_data(students)
        print(f"Student with ID {target_id} deleted successfully.")

def main_menu():
    """Main menu to navigate through operations."""
    while True:
        print("\n=== STUDENT RECORD SYSTEM ===")
        print("1. Add Student")
        print("2. View Students")
        print("3. Update Student")
        print("4. Delete Student")
        print("5. Exit")
        
        choice = input("\nSelect an option (1-5): ").strip()

        if choice == '1':
            add_student()
        elif choice == '2':
            view_students()
        elif choice == '3':
            update_student()
        elif choice == '4':
            delete_student()
        elif choice == '5':
            print("Exiting application. Goodbye!")
            break
        else:
            print("Invalid choice! Please select between 1 and 5.")

if __name__ == "__main__":
    main_menu()
