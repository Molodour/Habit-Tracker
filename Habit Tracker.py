import argparse
from datetime import date, timedelta
import json
import os
import uuid

yesterday = (date.today() - timedelta(days=1)).isoformat()
#{  habit skeleton
#    "id": "uuid",
#   "name": "gym",
#    "streak": 3,
#    "last_completed": "2026-07-15"
#} 

parser = argparse.ArgumentParser(description="Habit Tracker")
subparsers = parser.add_subparsers(dest="command")
add_parser = subparsers.add_parser("add", help="Add a habit entry")

add_parser.add_argument("--name", "-n", type=str, help="Name of the habit to track")
delete_parser = subparsers.add_parser("delete", help="Delete a habit entry")
delete_parser.add_argument("--id", "-i", type=str, help="ID of the habit entry to delete")
list_parser = subparsers.add_parser("list", help="List all habit entries")
complete_parser = subparsers.add_parser("complete", help="Mark a habit as completed for today")
complete_parser.add_argument("--name", "-n", type=str, help="Name of the habit to mark as completed")
reset_parser = subparsers.add_parser("reset", help="Reset the streak of a habit")
reset_parser.add_argument("--name", "-n", type=str, help="Name of the habit to reset")

args = parser.parse_args()

CONFIG_FILE = "habits.json"

if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r") as f:
        habit_list = json.load(f)
else:
    habit_list = {"habits": []}

if args.command == "add":
    if args.name is None:
        print("Error: --name is required for adding a habit.")
    else:
        habit_list["habits"].append({
            "id": str(uuid.uuid4()),
            "name": args.name,
            "streak": 0,
            "last_completed": None
        })
        print(f"Habit '{args.name}' added successfully.")

if args.command == "delete":
    initial_length = len(habit_list["habits"])
    habit_list["habits"] = [h for h in habit_list["habits"] if h["id"] != args.id]
    if len(habit_list["habits"]) < initial_length:
        print("Habit deleted successfully.")
    else:
        print("Error: Invalid habit ID.")


if args.command == "list":
    for habit in habit_list["habits"]:
        print(f"[{habit['id'][:8]}] {habit['name']} - Streak: {habit['streak']}")

if args.command == "total":
    total = sum(habit['streak'] for habit in habit_list["habits"])
    print(f"Total streak: {total}")

if args.command == "complete":
    habit_found = False
    for habit in habit_list["habits"]:
        if habit["name"] == args.name:
            habit_found = True
            today = date.today().isoformat()
            if habit["last_completed"] == today:
                print("Already completed today.")
            elif habit["last_completed"] == yesterday or habit["last_completed"] is None:
                habit["streak"] += 1
                print(f"Completed! Current streak: {habit['streak']}")
            else:
                habit["streak"] = 1  # reset
                print(f"Streak reset. New streak: {habit['streak']}")
            habit["last_completed"] = today
            break
    if not habit_found:
        print("Habit not found.")

if args.command == "reset":
    for habit in habit_list["habits"]:
        if habit["name"] == args.name:
            habit["streak"] = 0
            habit["last_completed"] = None
            print(f"Streak for '{args.name}' has been reset.")
            break
    else:
        print(f"Error: Habit '{args.name}' not found.")

if args.command in ("add", "delete", "complete", "reset"):
    with open(CONFIG_FILE, "w") as f:
        json.dump(habit_list, f, indent=4)

if args.command is None:
    parser.print_help()