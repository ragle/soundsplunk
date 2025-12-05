#!/usr/bin/env python3
"""
Test script to verify Ctrl-C handling works correctly.

This script simulates the game loop and tests if Ctrl-C
can interrupt it properly with the SIGALRM workaround.
"""

import signal
import time
import sys

def test_sigalrm_interrupt():
    """Test that SIGALRM allows Ctrl-C to work."""
    print("Testing SIGALRM interrupt mechanism...")
    print("Press Ctrl-C to test (will exit after 5 seconds if not pressed)")
    
    # Set up alarm handler (same as game loop)
    alarm_active = False
    try:
        def alarm_handler(signum, frame):
            pass  # Just interrupt, don't do anything
        
        signal.signal(signal.SIGALRM, alarm_handler)
        signal.setitimer(signal.ITIMER_REAL, 0.1, 0.1)  # Fire every 100ms
        alarm_active = True
        print("✓ SIGALRM timer active (100ms interval)")
    except Exception as e:
        print(f"✗ Failed to set up SIGALRM: {e}")
        print("  (This is expected on Windows)")
        return False
    
    # Simulate game loop
    start_time = time.time()
    try:
        while time.time() - start_time < 5.0:
            # Simulate work
            time.sleep(0.016)  # ~60 FPS
            
    except KeyboardInterrupt:
        print("\n✓ Ctrl-C detected successfully!")
        elapsed = time.time() - start_time
        print(f"  Response time: {elapsed:.3f}s")
        return True
    finally:
        # Cancel timer
        if alarm_active:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, signal.SIG_DFL)
            print("✓ SIGALRM timer cancelled")
    
    print("\n✓ Test completed (no Ctrl-C pressed)")
    return True


if __name__ == "__main__":
    success = test_sigalrm_interrupt()
    sys.exit(0 if success else 1)
