# Soundsplunk Development Guidelines

## Historical Note
This project originated at an AWS Re:Invent workshop where the initial game concept and MVP were developed in a 1.5-hour session. The game has since evolved beyond the workshop scope into a more complete implementation.

## Development Philosophy

### Start Small, Build Smart
- Begin with the simplest possible version that demonstrates core gameplay
- Get a basic version working before adding polish or advanced features
- Add nice-to-have features towards the end of implementation

### Iterative Development
- After each significant change, test the game to verify behavior
- Gather feedback before moving to the next task
- Document decisions and rationale in specs and steering files

### User Preferences
- Respect preferences documented in `user-context.md`
- Ask clarifying questions rather than making assumptions
- Update `user-context.md` when preferences change

## Current Project State

### MVP Complete
- Core gameplay loop (cave navigation, collisions, scoring)
- Developer mode with real-time parameter tuning
- Clean shutdown handling (with macOS workarounds)
- Audio processing (waveform, spectrum, basic beat detection)

### Needs Polish
- **Rhythm mechanic**: Beat detection doesn't feel tight/responsive
- **Forward momentum constraint**: Exists but doesn't feel quite right
- **Property-based tests**: Deferred until gameplay mechanics are finalized

### Stable Systems
- Cave geometry generation
- Collision detection and physics
- Renderer and UI
- Config save/load
- File picker with fallback

## Guidelines for Future Development

1. **Consult specs first**: Check `design.md` and `tasks.md` before making changes
2. **Update docs**: Keep specs and steering files in sync with implementation
3. **Test thoroughly**: Run existing tests and manual testing after changes
4. **Preserve working systems**: Be careful with stable code (shutdown, collision, etc.)