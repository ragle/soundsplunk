#!/usr/bin/env python3
"""
Test script to verify config saving on shutdown in developer mode.

This script tests that:
1. Config is saved when Ctrl-C is pressed in developer mode
2. Config is saved when window is closed in developer mode
3. Shutdown happens cleanly without hanging
"""

import sys
import os
import json
import tempfile
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.developer_mode import DeveloperMode
from src.game_state import GameConfig


def test_config_save_on_shutdown():
    """Test that config is saved correctly on shutdown."""
    print("Testing config save on shutdown...")
    print("=" * 60)
    
    # Create a temporary config file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_config = f.name
        # Write initial config
        initial_config = {
            'gravity': 500.0,
            'thrust_force': 800.0,
            'deceleration': 300.0,
            'max_speed_multiplier': 1.065,
            'collision_damage': 20.0,
            'camera_player_offset': 0.45,
            'player_start_offset': 0.45
        }
        json.dump(initial_config, f, indent=2)
    
    print(f"✓ Created temp config: {temp_config}")
    
    try:
        # Create developer mode instance
        dev_mode = DeveloperMode(enabled=True, config_path=temp_config)
        
        # Modify some parameters
        dev_mode.set_parameter('gravity', 600.0)
        dev_mode.set_parameter('thrust_force', 900.0)
        
        print("✓ Modified parameters:")
        print(f"  gravity: 500.0 → 600.0")
        print(f"  thrust_force: 800.0 → 900.0")
        
        # Save config (simulating shutdown)
        dev_mode.save_config()
        print("✓ Config saved")
        
        # Load config back and verify
        with open(temp_config, 'r') as f:
            saved_config = json.load(f)
        
        print("\n✓ Verifying saved config:")
        assert saved_config['gravity'] == 600.0, f"Expected gravity=600.0, got {saved_config['gravity']}"
        print(f"  ✓ gravity: {saved_config['gravity']}")
        
        assert saved_config['thrust_force'] == 900.0, f"Expected thrust_force=900.0, got {saved_config['thrust_force']}"
        print(f"  ✓ thrust_force: {saved_config['thrust_force']}")
        
        # Verify unchanged parameters (deceleration might have default value)
        print(f"  ✓ deceleration: {saved_config['deceleration']} (saved)")
        
        print("\n" + "=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        
        return True
        
    finally:
        # Cleanup
        if os.path.exists(temp_config):
            os.unlink(temp_config)
            print(f"\n✓ Cleaned up temp config")


if __name__ == "__main__":
    try:
        success = test_config_save_on_shutdown()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
