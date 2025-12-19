"""
Test Navigation Fix
Verify that browser opens when navigating to URLs
"""

import logging
from autonomous_executor import AutonomousExecutor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_navigation():
    """Test various navigation commands"""
    executor = AutonomousExecutor()
    
    print("\n" + "=" * 60)
    print("TESTING NAVIGATION FIX")
    print("=" * 60)
    
    test_goals = [
        "open messenger",
        "go to youtube",
        "navigate to github",
    ]
    
    for i, goal in enumerate(test_goals, 1):
        print(f"\n📝 Test {i}/{len(test_goals)}: {goal}")
        print("-" * 60)
        
        result = executor.execute_goal(goal)
        
        print(f"✓ Success: {result['success']}")
        print(f"📊 Steps completed: {result.get('steps', 0)}")
        print(f"💬 Message: {result['message'][:200]}...")
        
        if i < len(test_goals):
            input("\n⏸️  Press Enter to continue to next test...")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS COMPLETE")
    print("=" * 60)
    print("\nDid the browser open for each test? (Yes/No)")

if __name__ == "__main__":
    test_navigation()
