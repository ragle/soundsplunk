#!/usr/bin/env python3
"""
Test script to verify shutdown behavior in a minimal pygame setup.

This simulates the game loop to test if Ctrl-C and window close work correctly.
"""

import pygame
import signal
import sys
import time


def test_pygame_shutdown():
    """Test pygame shutdown with SIGALRM workaround."""
    print("Testing pygame shutdown behavior...")
    print("Press Ctrl-C or close the window to test")
    print("=" * 60)
    
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Shutdown Test")
    clock = pygame.time.Clock()
    
    # Set up SIGALRM workaround
    alarm_active = False
    try:
        def alarm_handler(signum, frame):
            pass  # Just interrupt
        
        signal.signal(signal.SIGALRM, alarm_handler)
        signal.setitimer(signal.ITIMER_REAL, 0.1, 0.1)
        alarm_active = True
        print("✓ SIGALRM timer active")
    except Exception as e:
        print(f"⚠ SIGALRM not available: {e}")
    
    running = True
    frame_count = 0
    
    try:
        while running:
            frame_count += 1
            
            # Get events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    print("\n✓ Window close detected")
                    running = False
                    break
            
            # Draw something
            screen.fill((0, 0, 0))
            pygame.display.flip()
            
            # Tick
            clock.tick(60)
            
            # Print status every 60 frames
            if frame_count % 60 == 0:
                print(f"  Frame {frame_count} (press Ctrl-C or close window)")
                
    except KeyboardInterrupt:
        print("\n✓ Ctrl-C detected!")
    finally:
        print("\nCleaning up...")
        
        # Cancel alarm
        if alarm_active:
            try:
                signal.setitimer(signal.ITIMER_REAL, 0)
                signal.signal(signal.SIGALRM, signal.SIG_DFL)
                print("✓ Alarm cancelled")
            except:
                pass
        
        # Proper cleanup order
        try:
            pygame.quit()
            print("✓ Pygame quit")
        except Exception as e:
            print(f"✗ Pygame quit failed: {e}")
    
    print("✓ Test complete")


if __name__ == "__main__":
    test_pygame_shutdown()
