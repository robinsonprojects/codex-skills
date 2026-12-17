# Game Feel

| Term | When to use it and what to watch for |
|---|---|
| Animation Canceling | Define when a new action can interrupt recovery. Clear stale events from the interrupted clip. |
| Anticipation | Signal a large motion with a preparatory pose. Avoid delaying a time-critical player command. |
| Camera Lag / Smoothing | Filter small target changes to calm jitter without letting the player outrun the frame. |
| Camera Look-Ahead | Bias the view toward intended travel so the next landing appears early. Test sudden reversals. |
| Coyote Time | Allow a short grace interval after leaving a ledge so a slightly late jump still launches. |
| Easing Curves | Shape acceleration and deceleration to suggest mass. Keep steering responsive during direction changes. |
| Follow-Through | Let appendages and loose fabric finish after the main body stops to show momentum. |
| Haptics / Rumble | Match pulse shape to event strength on supported controllers. Keep a non-haptic cue available. |
| Hit Stop | Pause selected motion briefly on a decisive impact. Preserve queued input and avoid freezing unrelated systems. |
| Input Buffering | Remember a slightly early input until the action becomes legal. Expire it and consume it once. |
| Juice | Reinforce a meaningful action with coordinated motion, sound or color. Remove cues that obscure the outcome. |
| Responsive Controls | Trace input through simulation to the first visible reaction. Remove accidental waiting before changing the animation. |
| Screen Shake | Apply a short decaying image offset to accent an event. Keep essential UI stable and offer a way to disable it. |
| Squash & Stretch | Compress on contact and extend on release to emphasize elasticity while keeping apparent volume stable. |
