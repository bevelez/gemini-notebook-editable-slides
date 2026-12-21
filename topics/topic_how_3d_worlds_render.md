# How 3D Worlds Render: Turning Triangles Into Realms

## Key Facts & Numbers
- **Frame Budget:** `16.6 ms` total time a graphics card has to draw one crisp frame at 60 frames per second.
- **Triangle Count:** `1M+` tiny linked triangles make up a modern interactive 3D landscape.
- **Shader Cores:** `1000s` of tiny GPU math units color millions of pixels at the exact same instant.
- **Render Pipeline:** Every frame transforms 3D coordinates into flat screen triangles, paints textures and lighting, then adds mist, shadows, and reflections.

## Three Stages Inside Every Single Frame
| Stage | What the GPU Does | Visual Payoff You See |
|---|---|---|
| Geometry & Culling | Moves triangles into camera view and skips anything behind you | Fast 60 FPS speed even in giant open worlds |
| Shading & Lighting | Blends surface roughness, shadows, and warm vs. cool light bounce | Stone looks matte while puddles gleam like glass |
| Post-Processing | Adds atmospheric fog, soft bloom, and balanced exposure | Cinematic depth and warm sunlit atmosphere |

## Three Takeaways
1. **Everything Is Triangles:** Smooth hills, rivers, and characters are clever meshes of flat triangles shaded smoothly.
2. **Light Tells the Story:** Surface roughness and warm-versus-cool shadow bounce create most of the visual magic.
3. **Speed Comes From Skipping Work:** Smart engines only render what the camera can actually see each millisecond.
