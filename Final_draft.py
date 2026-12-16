# COURSE CATALOG (Requirement 1: Codes, Credits, Prereqs, Availability)
COURSES = {
    "Python": {
        "code": "CS101",
        "credits": 4,
        "prereqs": [],
        "sem_avail": "All"
    },
    "Mathematics": {
        "code": "MA101",
        "credits": 4,
        "prereqs": [],
        "sem_avail": "All"
    },
    "Data Structures": {
        "code": "CS201",
        "credits": 4,
        "prereqs": ["Python"],
        "sem_avail": "All"
    },
    "Database Systems": {
        "code": "CS202",
        "credits": 3,
        "prereqs": ["Python"],
        "sem_avail": "All"
    },
    "Algorithms": {
        "code": "CS301",
        "credits": 4,
        "prereqs": ["Data Structures"],
        "sem_avail": "All"
    },
    "Artificial Intelligence": {
        "code": "CS401",
        "credits": 3,
        "prereqs": ["Algorithms"],
        "sem_avail": "All"
    },
    "Machine Learning": {
        "code": "CS402",
        "credits": 4,
        "prereqs": ["Algorithms", "Mathematics"],
        "sem_avail": "All"
    },
    "Project": {
        "code": "CS501",
        "credits": 6,
        "prereqs": ["Artificial Intelligence", "Machine Learning", "Database Systems"],
        "sem_avail": "All"
    }
}

# Student Academic State
completed_courses = set()
backlog_courses = set()
current_semester = 1
DEFAULT_MAX_CREDITS = 8


def find_course(input_str):
    """Matches course by name (case-insensitive), code, or list index."""
    input_str = input_str.strip()
    course_list = list(COURSES.keys())
    if input_str.isdigit():
        idx = int(input_str) - 1
        if 0 <= idx < len(course_list):
            return course_list[idx]
    for name, data in COURSES.items():
        if name.lower() == input_str.lower() or data["code"].lower() == input_str.lower():
            return name
    return None


# 1. View Courses
def view_courses():
    print("\n" + "=" * 75)
    print(f"{'Code':<8} {'Course Name':<25} {'Credits':<10} {'Prerequisites':<30}")
    print("=" * 75)
    for name, info in COURSES.items():
        prereqs = ", ".join(info["prereqs"]) if info["prereqs"] else "None"
        print(f"{info['code']:<8} {name:<25} {info['credits']:<10} {prereqs:<30}")
    print("=" * 75)


# 2. Check Circular Dependencies (Requirement 5)
def check_circular_dependencies():
    # 0 = unvisited, 1 = visiting, 2 = visited
    state = {c: 0 for c in COURSES}
    cycle = []

    def dfs(course, path):
        state[course] = 1
        path.append(course)
        for prereq in COURSES[course]["prereqs"]:
            if prereq in COURSES:
                if state[prereq] == 1:
                    cycle.extend(path + [prereq])
                    return True
                elif state[prereq] == 0:
                    if dfs(prereq, path):
                        return True
        path.pop()
        state[course] = 2
        return False

    has_cycle = False
    for course in COURSES:
        if state[course] == 0:
            if dfs(course, []):
                has_cycle = True
                break

    if has_cycle:
        print("\n[!] Circular Dependency Detected:")
        print(" -> ".join(cycle))
    else:
        print("\n[✓] No circular prerequisite dependencies detected.")


# 3. Mark Completed Courses (Requirement 2 with Prerequisite Validation)
def mark_completed_courses():
    print("\n--- MARK COMPLETED COURSES ---")
    course_list = list(COURSES.keys())
    for i, c in enumerate(course_list, 1):
        status = " [COMPLETED]" if c in completed_courses else ""
        print(f" {i}. {c}{status}")

    user_input = input("\nEnter course name(s) or number(s) (comma-separated): ").strip()
    if not user_input:
        return

    for item in user_input.split(","):
        c = find_course(item)
        if not c:
            print(f"-> Course '{item.strip()}' not found.")
            continue
        if c in completed_courses:
            print(f"-> '{c}' is already marked as completed.")
            continue

        # Prerequisite validation: check if all prerequisites are satisfied
        missing_prereqs = [p for p in COURSES[c]["prereqs"] if p not in completed_courses]
        if missing_prereqs:
            print(f"-> [ERROR] Cannot mark '{c}' as completed!")
            print(f"   Missing Prerequisite(s): {', '.join(missing_prereqs)}")
        else:
            completed_courses.add(c)
            backlog_courses.discard(c)
            print(f"-> [SUCCESS] Marked '{c}' as completed.")


# 4. Check Subject Eligibility (Requirement 3 & Expected Output)
def check_eligibility():
    print("\n--- SUBJECT ELIGIBILITY STATUS ---")
    eligible = []
    ineligible = {}

    for course, info in COURSES.items():
        if course in completed_courses:
            continue

        missing = [p for p in info["prereqs"] if p not in completed_courses]
        if not missing:
            eligible.append(course)
        else:
            ineligible[course] = missing

    print("\n[ Eligible Courses ]")
    if eligible:
        for c in eligible:
            tag = " [★ ACTIVE BACKLOG PRIORITY]" if c in backlog_courses else ""
            print(f"  • {c} ({COURSES[c]['credits']} credits){tag}")
    else:
        print("  None")

    print("\n[ Ineligible Courses & Reasons ]")
    if ineligible:
        for c, missing in ineligible.items():
            print(f"  • {c} ({COURSES[c]['credits']} credits)")
            print(f"    Reason behind ineligibility: Missing prerequisite(s) -> {', '.join(missing)}")
    else:
        print("  None (All remaining courses are eligible)")


# 5. Show Unlock Impact of Subjects (Requirement 9)
def show_unlock_impact():
    print("\n--- UNLOCK IMPACT OF SUBJECTS ---")
    print("(Subjects whose completion unlocks the largest number of blocked subjects)\n")

    uncompleted = [c for c in COURSES if c not in completed_courses]
    impact_list = []

    for c in uncompleted:
        # Check remaining courses that directly need this course
        unlocks = [target for target in uncompleted if c in COURSES[target]["prereqs"]]
        impact_list.append((c, unlocks))

    impact_list.sort(key=lambda x: len(x[1]), reverse=True)

    for course, unlocks in impact_list:
        count = len(unlocks)
        detail = f" -> Unblocks: {', '.join(unlocks)}" if count > 0 else " -> No direct dependents"
        print(f" • {course:<25} : Unlocks {count} course(s){detail}")


# 6. Generate Semester Plan (Requirements 4, 6, 7)
def generate_plan(start_sem=None, max_credits=DEFAULT_MAX_CREDITS):
    if start_sem is None:
        start_sem = current_semester

    temp_completed = set(completed_courses)
    temp_backlogs = set(backlog_courses)
    remaining_courses = [c for c in COURSES if c not in temp_completed]

    if not remaining_courses:
        print("\nAll courses have already been completed!")
        return

    sem_num = start_sem
    print("\n" + "=" * 32)
    print(f" ACADEMIC PLAN (Max Credits: {max_credits})")
    print("=" * 32)

    while remaining_courses:
        # Find all subjects that currently have prerequisites satisfied
        eligible = [
            c for c in remaining_courses
            if all(p in temp_completed for p in COURSES[c]["prereqs"])
        ]

        if not eligible:
            print("\n[!] Error: Dependency deadlock detected among remaining courses.")
            break

        # Deterministic prioritization (Requirements 6 & 7):
        # 1. Backlogs / failed subjects get highest priority
        # 2. Courses that unlock the most blocked subjects
        # 3. Higher credits first
        def priority_key(c):
            is_backlog = 1 if c in temp_backlogs else 0
            unlock_count = len([other for other in remaining_courses if c in COURSES[other]["prereqs"]])
            credits = COURSES[c]["credits"]
            return (is_backlog, unlock_count, credits)

        eligible.sort(key=priority_key, reverse=True)

        sem_courses = []
        sem_credits = 0

        for c in eligible:
            cr = COURSES[c]["credits"]
            if sem_credits + cr <= max_credits:
                sem_courses.append(c)
                sem_credits += cr

        # Fallback if a single subject's credits alone exceed max_credits
        if not sem_courses and eligible:
            c = eligible[0]
            sem_courses.append(c)
            sem_credits += COURSES[c]["credits"]

        print(f"\nSemester {sem_num}:")
        for c in sem_courses:
            tag = " [BACKLOG RETAKE]" if c in temp_backlogs else ""
            print(f"   - {c} ({COURSES[c]['credits']} credits){tag}")
        print(f"   Semester-wise credit distribution: {sem_credits} credits")

        # Advance simulated state
        for c in sem_courses:
            temp_completed.add(c)
            temp_backlogs.discard(c)
            remaining_courses.remove(c)

        sem_num += 1

    total_semesters = sem_num - start_sem
    print("\n" + "-" * 60)
    print(f"Estimated number of semesters required for completion: {total_semesters}")
    print("-" * 60)


# 7. Record Subject Failure & Replan (Requirements 6 & 8)
def record_failure_and_replan():
    global current_semester
    print("\n--- RECORD SUBJECT FAILURE & REPLAN ---")
    #print(f"Current Student Semester: Semester {current_semester}")

    sem_input = input(f"Enter completed semester number: ").strip()
    finished_sem = int(sem_input) if sem_input.isdigit() else current_semester

    fail_input = input("Enter failed/backlog course(s) (comma-separated): ").strip()
    failed_list = [find_course(x) for x in fail_input.split(",") if find_course(x)]

    pass_input = input("Enter passed course(s) in this semester (comma-separated): ").strip()
    passed_list = [find_course(x) for x in pass_input.split(",") if find_course(x)]

    # Update state
    for c in passed_list:
        completed_courses.add(c)
        backlog_courses.discard(c)

    for c in failed_list:
        backlog_courses.add(c)
        completed_courses.discard(c)

    # Advance the student to the next academic semester
    current_semester = finished_sem + 1

    print("\n" + "=" * 60)
    print(f" [UPDATED STATUS AFTER SEMESTER {finished_sem}]")
    print(f"  • Completed Courses : {list(completed_courses) if completed_courses else 'None'}")
    print(f"  • Active Backlog(s) : {list(backlog_courses) if backlog_courses else 'None'}")
    print(f"  • Student advances to : Semester {current_semester}")
    print("=" * 60)

    # Automatically recalculate modified academic plan
    generate_plan(start_sem=current_semester)


# Main Interactive Menu
def main():
    while True:
        print("\n--- ACADEMIC PLANNER ---")
        print("1. View Courses")
        print("2. Check Circular Dependencies")
        print("3. Mark Completed Courses")
        print("4. Check Subject Eligibility")
        print("5. Show Unlock Impact of Subjects")
        print("6. Generate Semester Plan")
        print("7. Record Subject Failure & Replan")
        print("0. Exit")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":
            view_courses()
        elif choice == "2":
            check_circular_dependencies()
        elif choice == "3":
            mark_completed_courses()
        elif choice == "4":
            check_eligibility()
        elif choice == "5":
            show_unlock_impact()
        elif choice == "6":
            cred_in = input(f"Enter maximum credits per semester [Default {DEFAULT_MAX_CREDITS}]: ").strip()
            max_c = int(cred_in) if cred_in.isdigit() else DEFAULT_MAX_CREDITS
            generate_plan(max_credits=max_c)
        elif choice == "7":
            record_failure_and_replan()
        elif choice == "0":
            print("\nExiting Academic Planner.")
            break
        else:
            print("\nInvalid choice. Please select from 0 to 7.")


if __name__ == "__main__":
    main()