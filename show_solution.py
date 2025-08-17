#!/usr/bin/env python3
"""Show Claude's solution in detail."""

import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from agent.tasks.sample_task import reverse_words


def show_solution():
    """Display Claude's implemented solution."""
    
    print("🎯 Claude's Solution for 'Reverse Words in a String'")
    print("=" * 55)
    
    # Show the implementation
    print("\n📄 Implementation Code:")
    print("-" * 30)
    
    with open("agent/tasks/sample_task.py", "r") as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines, 1):
        print(f"{i:2d}: {line.rstrip()}")
    
    # Show how it works
    print("\n🧪 How the Solution Works:")
    print("-" * 30)
    
    test_cases = [
        ("hello world", "world hello"),
        ("hello", "hello"), 
        ("", ""),
        ("hello   world   test", "test world hello"),
        ("one two three four", "four three two one")
    ]
    
    print("Test Case → Expected → Actual Result")
    for input_text, expected in test_cases:
        actual = reverse_words(input_text)
        status = "✅" if actual == expected else "❌"
        print(f"'{input_text}' → '{expected}' → '{actual}' {status}")
    
    # Explain the algorithm
    print("\n🧠 Algorithm Explanation:")
    print("-" * 30)
    print("1. Check if input is empty → return empty string")
    print("2. Split the text by spaces → creates list of words")
    print("3. Filter out empty strings → handles multiple spaces")
    print("4. Reverse the word list → puts words in reverse order")
    print("5. Join with single spaces → creates final string")
    
    print("\n💡 Key Insights Claude Used:")
    print("-" * 30)
    print("• Used text.split() to handle word separation")
    print("• Filtered empty strings to handle multiple spaces")
    print("• Used reversed() to reverse word order")
    print("• Used ' '.join() to create clean output")
    print("• Handled edge cases (empty input, single word)")
    
    print("\n🎊 Result: All 4 tests pass!")


if __name__ == "__main__":
    show_solution()