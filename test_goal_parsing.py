"""Test goal parsing"""
from autonomous_executor import AutonomousExecutor

executor = AutonomousExecutor()

test_goals = [
    "go to gmail in chrome and go to gmail. then send a mail to yhissain123@gmail.com about python",
    "open chrome and send email to test@example.com about testing",
    "go to gmail then send mail to user@test.com about hello"
]

for goal in test_goals:
    print(f"\n{'='*60}")
    print(f"Goal: {goal}")
    print(f"{'='*60}")
    steps = executor._parse_goal_into_steps(goal)
    print(f"Parsed {len(steps)} steps:")
    for i, step in enumerate(steps, 1):
        print(f"  {i}. [{step['type']}] {step['description']}")
