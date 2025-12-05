#!/usr/bin/env python3
"""
Test script to verify debug flag works correctly.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

print("Testing debug flag system...")
print("=" * 60)

# Test 1: Import modules - DEBUG should be False by default
print("\n1. Testing default DEBUG=False")
import src.game_loop as gl
import src.shutdown_handler as sh

assert gl.DEBUG == False, "game_loop.DEBUG should default to False"
assert sh.DEBUG == False, "shutdown_handler.DEBUG should default to False"
print("✓ Both modules default to DEBUG=False")

# Test 2: Enable debug mode
print("\n2. Testing DEBUG=True")
gl.DEBUG = True
sh.DEBUG = True

assert gl.DEBUG == True
assert sh.DEBUG == True
print("✓ Both modules set to DEBUG=True")

# Test 3: Test debug_print function
print("\n3. Testing debug_print() function")
print("   With DEBUG=True (should see output):")
gl.debug_print("   [TEST] This message should appear")
sh.debug_print("   [TEST] This message should also appear")

print("\n   With DEBUG=False (should NOT see output):")
gl.DEBUG = False
sh.DEBUG = False
gl.debug_print("   [TEST] This should NOT appear")
sh.debug_print("   [TEST] This should also NOT appear")
print("   (If you see [TEST] messages above, debug_print is broken)")

print("\n" + "=" * 60)
print("✓ All debug flag tests passed!")
print("=" * 60)
print("\nUsage:")
print("  python main.py          # Normal mode (no debug output)")
print("  python main.py --debug  # Debug mode (verbose output)")
print("  python main.py --dev --debug  # Dev + Debug mode")
