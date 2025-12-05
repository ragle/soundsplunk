"""
Unit tests for DeveloperMode class.
"""

import unittest
import os
import json
import tempfile
from src.developer_mode import DeveloperMode, SliderConfig


class TestDeveloperMode(unittest.TestCase):
    """Test cases for DeveloperMode functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Use a temporary file for config testing
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_config.close()
        self.config_path = self.temp_config.name
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove temporary config file
        if os.path.exists(self.config_path):
            os.remove(self.config_path)
    
    def test_initialization(self):
        """Test DeveloperMode initializes with correct defaults."""
        dev_mode = DeveloperMode(enabled=True, config_path=self.config_path)
        
        self.assertTrue(dev_mode.enabled)
        self.assertEqual(dev_mode.config_path, self.config_path)
        self.assertEqual(len(dev_mode.sliders), 12)  # Should have 12 sliders (including beat_marker_opacity)
        
        # Check slider names
        slider_names = [s.name for s in dev_mode.sliders]
        expected_names = [
            'gravity', 'thrust_force', 'deceleration', 'max_speed_multiplier',
            'collision_damage', 'camera_player_offset', 'player_start_offset',
            'beat_window', 'beat_drift_window', 'proximity_boost_zone', 'proximity_boost_multiplier',
            'beat_marker_opacity'
        ]
        self.assertEqual(slider_names, expected_names)
        
        # Check scroll state initialization
        self.assertEqual(dev_mode.slider_scroll_offset, 0)
        self.assertGreater(dev_mode.max_visible_sliders, 0)
    
    def test_get_parameter(self):
        """Test getting parameter values."""
        dev_mode = DeveloperMode(enabled=True)
        
        # Test default values
        self.assertEqual(dev_mode.get_parameter('gravity'), 310.0)
        self.assertEqual(dev_mode.get_parameter('thrust_force'), 1875.0)
        self.assertEqual(dev_mode.get_parameter('deceleration'), 0.85)
        self.assertEqual(dev_mode.get_parameter('max_speed_multiplier'), 1.065)
        self.assertEqual(dev_mode.get_parameter('collision_damage'), 10.0)
        self.assertEqual(dev_mode.get_parameter('camera_player_offset'), 400.0)
        self.assertEqual(dev_mode.get_parameter('player_start_offset'), 200.0)
        
        # Test new gameplay parameters
        self.assertEqual(dev_mode.get_parameter('beat_window'), 0.1)
        self.assertEqual(dev_mode.get_parameter('beat_drift_window'), 0.2)
        self.assertEqual(dev_mode.get_parameter('proximity_boost_zone'), 50.0)
        self.assertEqual(dev_mode.get_parameter('proximity_boost_multiplier'), 1.5)
        
        # Test non-existent parameter
        self.assertEqual(dev_mode.get_parameter('nonexistent'), 0.0)
    
    def test_set_parameter(self):
        """Test setting parameter values."""
        dev_mode = DeveloperMode(enabled=True)
        
        # Set valid values
        dev_mode.set_parameter('gravity', 1000.0)
        self.assertEqual(dev_mode.get_parameter('gravity'), 1000.0)
        
        dev_mode.set_parameter('thrust_force', 1500.0)
        self.assertEqual(dev_mode.get_parameter('thrust_force'), 1500.0)
        
        # Test clamping to min/max
        dev_mode.set_parameter('gravity', -100.0)  # Below min
        self.assertEqual(dev_mode.get_parameter('gravity'), 0.0)
        
        dev_mode.set_parameter('gravity', 5000.0)  # Above max
        self.assertEqual(dev_mode.get_parameter('gravity'), 2000.0)
    
    def test_get_parameters(self):
        """Test getting all parameters as dictionary."""
        dev_mode = DeveloperMode(enabled=True)
        
        params = dev_mode.get_parameters()
        
        self.assertIsInstance(params, dict)
        self.assertEqual(len(params), 12)  # Now includes beat_marker_opacity
        self.assertIn('gravity', params)
        self.assertIn('thrust_force', params)
        self.assertIn('deceleration', params)
        self.assertIn('max_speed_multiplier', params)
        self.assertIn('collision_damage', params)
        self.assertIn('camera_player_offset', params)
        self.assertIn('player_start_offset', params)
        self.assertIn('beat_window', params)
        self.assertIn('beat_drift_window', params)
        self.assertIn('proximity_boost_zone', params)
        self.assertIn('proximity_boost_multiplier', params)
        self.assertIn('beat_marker_opacity', params)
    
    def test_save_config(self):
        """Test saving configuration to JSON file."""
        dev_mode = DeveloperMode(enabled=True, config_path=self.config_path)
        
        # Modify some parameters
        dev_mode.set_parameter('gravity', 1000.0)
        dev_mode.set_parameter('thrust_force', 1500.0)
        
        # Save config
        dev_mode.save_config()
        
        # Verify file exists and contains correct data
        self.assertTrue(os.path.exists(self.config_path))
        
        with open(self.config_path, 'r') as f:
            config_data = json.load(f)
        
        self.assertEqual(config_data['gravity'], 1000.0)
        self.assertEqual(config_data['thrust_force'], 1500.0)
        self.assertEqual(config_data['deceleration'], 0.85)
    
    def test_load_config(self):
        """Test loading configuration from JSON file."""
        # Create a config file with custom values
        config_data = {
            'gravity': 1200.0,
            'thrust_force': 1800.0,
            'deceleration': 0.9,
            'max_speed_multiplier': 1.05,
            'collision_damage': 15.0
        }
        
        with open(self.config_path, 'w') as f:
            json.dump(config_data, f)
        
        # Load config
        dev_mode = DeveloperMode(enabled=True, config_path=self.config_path)
        loaded_config = dev_mode.load_config()
        
        # Verify values were loaded
        self.assertEqual(dev_mode.get_parameter('gravity'), 1200.0)
        self.assertEqual(dev_mode.get_parameter('thrust_force'), 1800.0)
        self.assertEqual(dev_mode.get_parameter('deceleration'), 0.9)
        self.assertEqual(dev_mode.get_parameter('max_speed_multiplier'), 1.05)
        self.assertEqual(dev_mode.get_parameter('collision_damage'), 15.0)
    
    def test_load_config_missing_file(self):
        """Test loading config when file doesn't exist returns defaults."""
        dev_mode = DeveloperMode(enabled=True, config_path='nonexistent_file.json')
        loaded_config = dev_mode.load_config()
        
        # Should return default values
        self.assertEqual(loaded_config['gravity'], 310.0)
        self.assertEqual(loaded_config['thrust_force'], 1875.0)
    
    def test_save_load_roundtrip(self):
        """Test that saving and loading preserves all parameters."""
        dev_mode = DeveloperMode(enabled=True, config_path=self.config_path)
        
        # Set custom values
        dev_mode.set_parameter('gravity', 950.0)
        dev_mode.set_parameter('thrust_force', 1350.0)
        dev_mode.set_parameter('deceleration', 0.75)
        dev_mode.set_parameter('max_speed_multiplier', 1.08)
        dev_mode.set_parameter('collision_damage', 12.5)
        
        # Save
        dev_mode.save_config()
        
        # Create new instance and load
        dev_mode2 = DeveloperMode(enabled=True, config_path=self.config_path)
        dev_mode2.load_config()
        
        # Verify all values match
        self.assertEqual(dev_mode2.get_parameter('gravity'), 950.0)
        self.assertEqual(dev_mode2.get_parameter('thrust_force'), 1350.0)
        self.assertEqual(dev_mode2.get_parameter('deceleration'), 0.75)
        self.assertEqual(dev_mode2.get_parameter('max_speed_multiplier'), 1.08)
        self.assertEqual(dev_mode2.get_parameter('collision_damage'), 12.5)
    
    def test_slider_config_initialization(self):
        """Test that sliders are initialized with correct ranges."""
        dev_mode = DeveloperMode(enabled=True)
        
        # Check gravity slider
        gravity_slider = next(s for s in dev_mode.sliders if s.name == 'gravity')
        self.assertEqual(gravity_slider.min_value, 0.0)
        self.assertEqual(gravity_slider.max_value, 2000.0)
        
        # Check deceleration slider
        decel_slider = next(s for s in dev_mode.sliders if s.name == 'deceleration')
        self.assertEqual(decel_slider.min_value, 0.0)
        self.assertEqual(decel_slider.max_value, 1.0)
        
        # Check max_speed_multiplier slider
        speed_slider = next(s for s in dev_mode.sliders if s.name == 'max_speed_multiplier')
        self.assertEqual(speed_slider.min_value, 1.0)
        self.assertEqual(speed_slider.max_value, 1.5)
        
        # Check new gameplay sliders
        beat_window_slider = next(s for s in dev_mode.sliders if s.name == 'beat_window')
        self.assertEqual(beat_window_slider.min_value, 0.05)
        self.assertEqual(beat_window_slider.max_value, 0.3)
        self.assertEqual(beat_window_slider.value, 0.1)
        
        beat_drift_slider = next(s for s in dev_mode.sliders if s.name == 'beat_drift_window')
        self.assertEqual(beat_drift_slider.min_value, 0.1)
        self.assertEqual(beat_drift_slider.max_value, 0.5)
        self.assertEqual(beat_drift_slider.value, 0.2)
        
        proximity_zone_slider = next(s for s in dev_mode.sliders if s.name == 'proximity_boost_zone')
        self.assertEqual(proximity_zone_slider.min_value, 20.0)
        self.assertEqual(proximity_zone_slider.max_value, 150.0)
        self.assertEqual(proximity_zone_slider.value, 50.0)
        
        proximity_mult_slider = next(s for s in dev_mode.sliders if s.name == 'proximity_boost_multiplier')
        self.assertEqual(proximity_mult_slider.min_value, 1.0)
        self.assertEqual(proximity_mult_slider.max_value, 3.0)
        self.assertEqual(proximity_mult_slider.value, 1.5)
        
        # Check beat_marker_opacity slider
        opacity_slider = next(s for s in dev_mode.sliders if s.name == 'beat_marker_opacity')
        self.assertEqual(opacity_slider.min_value, 0.1)
        self.assertEqual(opacity_slider.max_value, 1.0)
        self.assertEqual(opacity_slider.value, 0.4)
    
    def test_beat_marker_opacity_parameter(self):
        """Test beat_marker_opacity slider functionality."""
        dev_mode = DeveloperMode(enabled=True)
        
        # Test default value
        self.assertEqual(dev_mode.get_parameter('beat_marker_opacity'), 0.4)
        
        # Test setting value
        dev_mode.set_parameter('beat_marker_opacity', 0.7)
        self.assertEqual(dev_mode.get_parameter('beat_marker_opacity'), 0.7)
        
        # Test clamping to min
        dev_mode.set_parameter('beat_marker_opacity', 0.05)
        self.assertEqual(dev_mode.get_parameter('beat_marker_opacity'), 0.1)
        
        # Test clamping to max
        dev_mode.set_parameter('beat_marker_opacity', 1.5)
        self.assertEqual(dev_mode.get_parameter('beat_marker_opacity'), 1.0)
    
    def test_scroll_state_initialization(self):
        """Test scroll state is properly initialized."""
        dev_mode = DeveloperMode(enabled=True)
        
        self.assertEqual(dev_mode.slider_scroll_offset, 0)
        self.assertGreater(dev_mode.max_visible_sliders, 0)
        self.assertGreater(dev_mode.panel_height, 0)
    
    def test_handle_scroll_within_bounds(self):
        """Test scroll handling stays within valid bounds."""
        dev_mode = DeveloperMode(enabled=True)
        
        # Set max_visible_sliders to a small value to enable scrolling
        dev_mode.max_visible_sliders = 5
        
        # Mouse position over slider panel
        mouse_pos = (dev_mode.slider_x_offset + 50, dev_mode.slider_y_start + 50)
        
        # Scroll down (negative delta)
        dev_mode.handle_scroll(mouse_pos, -1)
        self.assertEqual(dev_mode.slider_scroll_offset, 1)
        
        # Scroll up (positive delta)
        dev_mode.handle_scroll(mouse_pos, 1)
        self.assertEqual(dev_mode.slider_scroll_offset, 0)
        
        # Try to scroll above 0 (should stay at 0)
        dev_mode.handle_scroll(mouse_pos, 1)
        self.assertEqual(dev_mode.slider_scroll_offset, 0)
    
    def test_handle_scroll_outside_panel(self):
        """Test scroll is ignored when mouse is outside panel."""
        dev_mode = DeveloperMode(enabled=True)
        dev_mode.max_visible_sliders = 5
        
        # Mouse position outside slider panel
        mouse_pos = (100, 100)
        
        # Scroll should be ignored
        dev_mode.handle_scroll(mouse_pos, -1)
        self.assertEqual(dev_mode.slider_scroll_offset, 0)
    
    def test_handle_scroll_disabled(self):
        """Test scroll is ignored when developer mode is disabled."""
        dev_mode = DeveloperMode(enabled=False)
        dev_mode.max_visible_sliders = 5
        
        mouse_pos = (dev_mode.slider_x_offset + 50, dev_mode.slider_y_start + 50)
        
        dev_mode.handle_scroll(mouse_pos, -1)
        self.assertEqual(dev_mode.slider_scroll_offset, 0)
    
    def test_bpm_display_initialization(self):
        """Test BPM display is properly initialized."""
        dev_mode = DeveloperMode(enabled=True)
        
        self.assertEqual(len(dev_mode.read_only_displays), 1)
        self.assertEqual(dev_mode.read_only_displays[0].name, 'bpm')
        self.assertEqual(dev_mode.read_only_displays[0].value, 120.0)
    
    def test_set_bpm(self):
        """Test setting BPM display value."""
        dev_mode = DeveloperMode(enabled=True)
        
        dev_mode.set_bpm(140.5)
        self.assertEqual(dev_mode.get_bpm(), 140.5)
        
        dev_mode.set_bpm(90.0)
        self.assertEqual(dev_mode.get_bpm(), 90.0)
    
    def test_get_max_scroll_offset(self):
        """Test max scroll offset calculation."""
        dev_mode = DeveloperMode(enabled=True)
        
        # With 12 sliders and max_visible_sliders = 5
        dev_mode.max_visible_sliders = 5
        expected_max = 12 - 5  # 7
        self.assertEqual(dev_mode._get_max_scroll_offset(), expected_max)
        
        # With more visible sliders than total
        dev_mode.max_visible_sliders = 15
        self.assertEqual(dev_mode._get_max_scroll_offset(), 0)
    
    def test_is_over_slider_panel(self):
        """Test mouse position detection over slider panel."""
        dev_mode = DeveloperMode(enabled=True)
        
        # Position inside panel
        inside_pos = (dev_mode.slider_x_offset + 50, dev_mode.slider_y_start + 50)
        self.assertTrue(dev_mode._is_over_slider_panel(inside_pos))
        
        # Position outside panel (left)
        outside_pos = (100, dev_mode.slider_y_start + 50)
        self.assertFalse(dev_mode._is_over_slider_panel(outside_pos))


if __name__ == '__main__':
    unittest.main()
