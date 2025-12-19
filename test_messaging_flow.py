"""
Test Messaging Flow
Verify autonomous executor handles messaging correctly
"""

import logging
from autonomous_executor import AutonomousExecutor

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def test_messaging_scenarios():
    """Test various messaging scenarios"""
    executor = AutonomousExecutor()
    
    scenarios = [
        {
            'goal': 'go to messenger',
            'expected_steps': ['Navigate to Messenger'],
            'description': 'Just open Messenger'
        },
        {
            'goal': 'send message to president on messenger',
            'expected_steps': ['Navigate to Messenger', 'Search for president', 'Type message', 'Send message'],
            'description': 'Open Messenger and send message to president'
        },
        {
            'goal': 'go to whatsapp and send message to Nabil about what I am doing',
            'expected_steps': ['Navigate to Whatsapp', 'Search for Nabil', 'Type message', 'Send message'],
            'description': 'Open WhatsApp and message Nabil'
        },
        {
            'goal': 'open messenger and message john saying hello there',
            'expected_steps': ['Navigate to Messenger', 'Search for john', 'Type message: hello there', 'Send message'],
            'description': 'Messenger with specific message'
        }
    ]
    
    print("\n" + "=" * 70)
    print("TESTING MESSAGING FLOW")
    print("=" * 70)
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📝 Scenario {i}: {scenario['description']}")
        print(f"   Goal: '{scenario['goal']}'")
        print("-" * 70)
        
        # Parse the goal into steps
        steps = executor._parse_goal_into_steps(scenario['goal'])
        
        print(f"\n   Generated {len(steps)} steps:")
        for j, step in enumerate(steps, 1):
            print(f"   {j}. {step['description']}")
        
        print()
    
    print("=" * 70)
    print("✅ TEST COMPLETE - Review steps above")
    print("=" * 70)
    print("\nExpected flow for messaging:")
    print("1. Open browser with platform URL")
    print("2. Wait for page to load")
    print("3. Find and click search/new message")
    print("4. Type contact name")
    print("5. Wait for results")
    print("6. Select contact (down arrow + enter)")
    print("7. Wait for chat to open")
    print("8. Type message")
    print("9. Wait a moment")
    print("10. Send (press enter)")

if __name__ == "__main__":
    test_messaging_scenarios()
