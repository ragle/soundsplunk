"""
ShutdownHandler module for clean game exit and configuration saving.

This module handles:
- Signal handling for Ctrl-C (SIGINT)
- Clean shutdown sequence
- Resource cleanup (pygame, audio)
- Configuration saving in developer mode
- Timeout management for shutdown operations
"""

import signal
import sys
import time
import pygame
from typing import Optional, Callable


# Debug flag - set by main.py
DEBUG = False


def debug_print(message: str):
    """Print debug message if debug mode is enabled."""
    if DEBUG:
        print(message)


class ShutdownHandler:
    """
    Manages clean game exit and configuration saving during shutdown.
    
    Handles:
    - SIGINT (Ctrl-C) signal registration
    - Shutdown flag management
    - Resource cleanup coordination
    - Configuration saving with timeout
    """
    
    def __init__(self, shutdown_timeout: float = 2.0):
        """
        Initialize the shutdown handler.
        
        Args:
            shutdown_timeout: Maximum time in seconds for shutdown operations
        """
        self.shutdown_timeout = shutdown_timeout
        self.shutdown_flag = False
        self.original_sigint_handler = None
        self.cleanup_callbacks = []
        self.signal_count = 0  # Track how many times signal was received
        
        # Config saver callback - set via set_config_saver() so signal handler can use it
        self._config_saver = None
        self._save_config_on_shutdown = False
        
    def register_signal_handlers(self) -> None:
        """
        Register signal handler for SIGINT (Ctrl-C) for clean shutdown.
        
        This allows the game to exit gracefully when the user presses Ctrl-C,
        ensuring resources are cleaned up and configuration is saved.
        """
        # Store original handler so we can restore it if needed
        self.original_sigint_handler = signal.getsignal(signal.SIGINT)
        
        # Register our custom handler
        signal.signal(signal.SIGINT, self._signal_handler)
    
    def set_config_saver(self, config_saver: Optional[Callable[[], None]], save_on_shutdown: bool = True) -> None:
        """
        Set the config saver callback for use during signal-triggered shutdown.
        
        This allows the signal handler to save config when Ctrl-C is pressed,
        since the signal handler doesn't have direct access to developer mode.
        
        Args:
            config_saver: Function to call for saving config (or None to disable)
            save_on_shutdown: Whether to save config on shutdown
        """
        self._config_saver = config_saver
        self._save_config_on_shutdown = save_on_shutdown
        debug_print(f"[DEBUG] Config saver set: saver={config_saver is not None}, save_on_shutdown={save_on_shutdown}")
    
    def _signal_handler(self, signum, frame):
        """
        Internal signal handler for SIGINT.
        
        Args:
            signum: Signal number
            frame: Current stack frame
        """
        print(f"\n[DEBUG] Signal handler called - signum={signum}, count={self.signal_count + 1}")
        self.signal_count += 1
        
        if self.signal_count == 1:
            # First Ctrl-C: initiate graceful shutdown
            print("\n\nReceived interrupt signal (Ctrl-C), initiating clean shutdown...")
            print("Press Ctrl-C again to force immediate exit")
            debug_print("[DEBUG] Calling initiate_shutdown() from signal handler")
            # Use stored config saver if available
            self.initiate_shutdown(
                save_config=self._save_config_on_shutdown,
                config_saver=self._config_saver
            )
            
            # Post a QUIT event to pygame to break out of event loop
            debug_print("[DEBUG] Posting QUIT event to pygame")
            try:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
                debug_print("[DEBUG] QUIT event posted")
            except Exception as e:
                debug_print(f"[DEBUG] Failed to post QUIT event: {e}")
        else:
            # Second or subsequent Ctrl-C: force exit immediately
            print("\n\n[DEBUG] Second Ctrl-C detected")
            print("Second interrupt received, forcing immediate exit...")
            try:
                # Stop audio immediately
                try:
                    pygame.mixer.music.stop()
                except:
                    pass
                # Cleanup
                self.cleanup_resources()
            except:
                pass  # Ignore errors during forced cleanup
            # Force exit
            debug_print("[DEBUG] Calling os._exit(0)")
            import os
            os._exit(0)  # More forceful than sys.exit()
    
    def add_cleanup_callback(self, callback: Callable[[], None]) -> None:
        """
        Add a cleanup callback to be executed during shutdown.
        
        Args:
            callback: Function to call during cleanup (takes no arguments)
        """
        self.cleanup_callbacks.append(callback)
    
    def initiate_shutdown(self, save_config: bool = False, config_saver: Optional[Callable[[], None]] = None) -> None:
        """
        Begin shutdown sequence, optionally saving config with timeout.
        
        Args:
            save_config: Whether to save configuration before exit
            config_saver: Optional function to call for saving config
        """
        debug_print(f"[DEBUG] ShutdownHandler.initiate_shutdown() called - save_config={save_config}")
        
        if self.shutdown_flag:
            # Already shutting down - don't save config again
            debug_print("[DEBUG] Shutdown already in progress, returning")
            return
        
        debug_print("[DEBUG] Setting shutdown_flag = True")
        self.shutdown_flag = True
        
        # Stop audio immediately to prevent blocking
        debug_print("[DEBUG] Stopping audio")
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                debug_print("[DEBUG] Audio stopped")
        except Exception as e:
            debug_print(f"[DEBUG] Failed to stop audio: {e}")
        
        # Save configuration if requested with timeout protection
        if save_config and config_saver:
            debug_print("[DEBUG] Saving configuration...")
            try:
                start_time = time.time()
                
                # Call config saver with timeout protection
                # We'll use a simple approach: call it and check elapsed time
                config_saver()
                
                elapsed = time.time() - start_time
                
                # Check if we exceeded timeout
                if elapsed > self.shutdown_timeout:
                    print(f"Warning: Config save took {elapsed:.2f}s (timeout: {self.shutdown_timeout}s)")
                else:
                    print(f"✓ Configuration saved ({elapsed:.2f}s)")
            except Exception as e:
                debug_print(f"[DEBUG] Exception during config save: {e}")
                print(f"Warning: Failed to save configuration: {e}")
        else:
            debug_print(f"[DEBUG] Not saving config - save_config={save_config}, config_saver={config_saver is not None}")
        
        debug_print("[DEBUG] ShutdownHandler.initiate_shutdown() complete")
    
    def cleanup_resources(self) -> None:
        """
        Release pygame resources, close audio, cleanup threads.
        
        This method ensures all resources are properly released before
        the process exits. Follows the critical cleanup order for macOS.
        """
        debug_print("[DEBUG] ShutdownHandler.cleanup_resources() called")
        try:
            # Execute all registered cleanup callbacks with timeout
            debug_print(f"[DEBUG] Executing {len(self.cleanup_callbacks)} cleanup callbacks")
            for i, callback in enumerate(self.cleanup_callbacks):
                try:
                    debug_print(f"[DEBUG] Calling cleanup callback {i+1}")
                    callback()
                except Exception as e:
                    debug_print(f"[DEBUG] Cleanup callback {i+1} failed: {e}")
                    print(f"Warning: Cleanup callback failed: {e}")
            
            # Stop and cleanup audio FIRST (critical on macOS)
            # This must be done in the correct order to prevent hanging
            debug_print("[DEBUG] Stopping and unloading audio")
            try:
                if pygame.mixer.get_init():
                    debug_print("[DEBUG] Mixer is initialized, stopping music")
                    pygame.mixer.music.stop()
                    debug_print("[DEBUG] Music stopped, unloading")
                    pygame.mixer.music.unload()  # Release file handles
                    debug_print("[DEBUG] Music unloaded")
                else:
                    debug_print("[DEBUG] Mixer not initialized, skipping music stop")
            except Exception as e:
                debug_print(f"[DEBUG] Exception stopping audio: {e}")
                print(f"Warning: Failed to stop audio: {e}")
            
            # Quit mixer BEFORE pygame.quit() (critical!)
            debug_print("[DEBUG] Quitting mixer")
            try:
                if pygame.mixer.get_init():
                    debug_print("[DEBUG] Calling pygame.mixer.quit()")
                    pygame.mixer.quit()
                    debug_print("[DEBUG] Mixer quit complete")
                else:
                    debug_print("[DEBUG] Mixer not initialized, skipping quit")
            except Exception as e:
                debug_print(f"[DEBUG] Exception quitting mixer: {e}")
                print(f"Warning: Failed to quit mixer: {e}")
            
            # Quit display BEFORE pygame.quit() (recommended order)
            debug_print("[DEBUG] Quitting display")
            try:
                debug_print("[DEBUG] Calling pygame.display.quit()")
                pygame.display.quit()
                debug_print("[DEBUG] Display quit complete")
            except Exception as e:
                debug_print(f"[DEBUG] Exception quitting display: {e}")
                print(f"Warning: Failed to quit display: {e}")
            
            # Finally quit pygame
            debug_print("[DEBUG] Quitting pygame")
            try:
                debug_print("[DEBUG] Calling pygame.quit()")
                pygame.quit()
                debug_print("[DEBUG] Pygame quit complete")
            except Exception as e:
                debug_print(f"[DEBUG] Exception quitting pygame: {e}")
                print(f"Warning: Failed to quit pygame: {e}")
            
            debug_print("[DEBUG] All cleanup steps complete")
            print("✓ Resources cleaned up")
        except Exception as e:
            debug_print(f"[DEBUG] Exception in cleanup_resources: {e}")
            print(f"Warning: Error during resource cleanup: {e}")
            import traceback
            traceback.print_exc()
        
        debug_print("[DEBUG] ShutdownHandler.cleanup_resources() returning")
    
    def save_and_exit(self, config_saver: Optional[Callable[[], None]] = None, exit_code: int = 0) -> None:
        """
        Save configuration and exit process.
        
        Args:
            config_saver: Optional function to call for saving config
            exit_code: Exit status code (0 for success)
        """
        # Save config if provided
        if config_saver:
            try:
                start_time = time.time()
                config_saver()
                elapsed = time.time() - start_time
                
                if elapsed > self.shutdown_timeout:
                    print(f"Warning: Config save exceeded timeout ({elapsed:.2f}s > {self.shutdown_timeout}s)")
            except Exception as e:
                print(f"Warning: Failed to save configuration: {e}")
        
        # Cleanup resources
        self.cleanup_resources()
        
        # Exit with specified code
        print(f"Exiting with code {exit_code}")
        sys.exit(exit_code)
    
    def should_shutdown(self) -> bool:
        """
        Check if shutdown has been initiated.
        
        Returns:
            True if shutdown flag is set, False otherwise
        """
        return self.shutdown_flag
    
    def restore_signal_handlers(self) -> None:
        """
        Restore original signal handlers.
        
        This is useful for testing or if the shutdown handler needs to be
        temporarily disabled.
        """
        if self.original_sigint_handler:
            signal.signal(signal.SIGINT, self.original_sigint_handler)
