#!/usr/bin/env python3
"""
Unified Test Runner for Mouse Odometer
Runs all tests in organized categories
"""

import os
import sys
import subprocess
import time
from typing import List, Dict, Any


class TestRunner:
    """Unified test runner for Mouse Odometer."""
    
    def __init__(self):
        self.test_dir = os.path.dirname(os.path.abspath(__file__))
        self.results = {}
        
        # Test categories
        self.categories = {
            "hardware": [
                "test_lcd.py",
                "test_buttons.py", 
                "test_gpio_basic.py"
            ],
            "device_access": [
                "test_device_access.py",
                "test_specific_device.py",
                "simple_mouse_test.py"
            ],
            "performance": [
                "fast_mouse_odometer.py",
                "ultra_fast_mouse_odometer.py",
                "max_fps_mouse_odometer.py",
                "optimized_mouse_odometer.py",
                "true_fps_mouse_odometer.py"
            ],
            "integration": [
                "test_integrated_lcd.py",
                "working_mouse_odometer.py",
                "restored_mouse_odometer.py"
            ],
            "diagnostics": [
                "diagnose_hardware.py",
                "debug_mouse_movement.py"
            ]
        }
    
    def run_all_tests(self):
        """Run all test categories."""
        print("Mouse Odometer Test Suite")
        print("=" * 50)
        
        total_tests = 0
        passed_tests = 0
        
        for category, tests in self.categories.items():
            print(f"\n{category.upper()} TESTS")
            print("-" * 30)
            
            category_passed = 0
            for test in tests:
                test_path = os.path.join(self.test_dir, test)
                if os.path.exists(test_path):
                    total_tests += 1
                    if self._run_test(test, category):
                        passed_tests += 1
                        category_passed += 1
                else:
                    print(f"⚠️  {test} not found")
            
            print(f"Category Results: {category_passed}/{len(tests)} passed")
        
        print(f"\nOVERALL RESULTS")
        print("=" * 30)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%" if total_tests > 0 else "No tests run")
    
    def run_category(self, category: str):
        """Run tests in a specific category."""
        if category not in self.categories:
            print(f"❌ Unknown category: {category}")
            print(f"Available categories: {', '.join(self.categories.keys())}")
            return
        
        print(f"Running {category.upper()} Tests")
        print("=" * 30)
        
        tests = self.categories[category]
        passed = 0
        
        for test in tests:
            test_path = os.path.join(self.test_dir, test)
            if os.path.exists(test_path):
                if self._run_test(test, category):
                    passed += 1
            else:
                print(f"⚠️  {test} not found")
        
        print(f"\nResults: {passed}/{len(tests)} passed")
    
    def run_single_test(self, test_name: str):
        """Run a single test."""
        test_path = os.path.join(self.test_dir, test_name)
        if not os.path.exists(test_path):
            print(f"❌ Test not found: {test_name}")
            return False
        
        print(f"Running {test_name}")
        print("=" * 30)
        
        return self._run_test(test_name, "single")
    
    def _run_test(self, test_name: str, category: str) -> bool:
        """Run a single test and return success status."""
        test_path = os.path.join(self.test_dir, test_name)
        
        print(f"Running {test_name}...")
        
        try:
            # Run the test
            result = subprocess.run([
                sys.executable, test_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print(f"✅ {test_name} passed")
                return True
            else:
                print(f"❌ {test_name} failed")
                if result.stderr:
                    print(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"⏰ {test_name} timed out")
            return False
        except Exception as e:
            print(f"❌ {test_name} error: {e}")
            return False
    
    def list_tests(self):
        """List all available tests."""
        print("Available Tests by Category:")
        print("=" * 40)
        
        for category, tests in self.categories.items():
            print(f"\n{category.upper()}:")
            for test in tests:
                test_path = os.path.join(self.test_dir, test)
                status = "✓" if os.path.exists(test_path) else "✗"
                print(f"  {status} {test}")
    
    def interactive_mode(self):
        """Interactive test selection."""
        print("Mouse Odometer Test Runner - Interactive Mode")
        print("=" * 50)
        
        while True:
            print("\nOptions:")
            print("1. Run all tests")
            print("2. Run category tests")
            print("3. Run single test")
            print("4. List tests")
            print("5. Exit")
            
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == "1":
                self.run_all_tests()
            elif choice == "2":
                print("\nAvailable categories:")
                for i, category in enumerate(self.categories.keys(), 1):
                    print(f"{i}. {category}")
                
                try:
                    cat_choice = int(input("Select category (number): ")) - 1
                    categories = list(self.categories.keys())
                    if 0 <= cat_choice < len(categories):
                        self.run_category(categories[cat_choice])
                    else:
                        print("Invalid selection")
                except ValueError:
                    print("Invalid input")
            elif choice == "3":
                test_name = input("Enter test name: ").strip()
                self.run_single_test(test_name)
            elif choice == "4":
                self.list_tests()
            elif choice == "5":
                print("Goodbye!")
                break
            else:
                print("Invalid option")


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Mouse Odometer Test Runner')
    parser.add_argument('--all', action='store_true', help='Run all tests')
    parser.add_argument('--category', help='Run tests in specific category')
    parser.add_argument('--test', help='Run specific test')
    parser.add_argument('--list', action='store_true', help='List all tests')
    parser.add_argument('--interactive', action='store_true', help='Interactive mode')
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    if args.all:
        runner.run_all_tests()
    elif args.category:
        runner.run_category(args.category)
    elif args.test:
        runner.run_single_test(args.test)
    elif args.list:
        runner.list_tests()
    elif args.interactive:
        runner.interactive_mode()
    else:
        print("Mouse Odometer Test Runner")
        print("Use --help for options")
        print("\nQuick start:")
        print("  python3 test_runner.py --interactive")
        print("  python3 test_runner.py --all")
        print("  python3 test_runner.py --category hardware")


if __name__ == "__main__":
    main()
