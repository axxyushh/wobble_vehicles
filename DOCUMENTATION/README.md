# WOBBLE blockout v0.2 (all 16 vehicles)
PLACEHOLDER GEOMETRY. These are proportion and hierarchy blockouts, not production art.

Per car: .blend, LOD0-LOD3 .fbx, 4 preview renders. Units are metres. Front is Blender -Y, intended as Unity +Z.
NOT tested in Unity. On import, check facing, FL/FR sides and pivot rotations first.

Hierarchy: <car>/ Body, Interior/SteeringWheel, Suspension_xx/[Steer_Fx]/Wheel_xx, Headlights, BrakeLights,
Exhaust, Mirrors, Spoiler, Mount_*
Pivots: FBX objects may show a -90 X rotation in Unity. Cache each initial localRotation and apply steer (about the car's up axis) and spin (about its right axis) on top of it.
Doors are separate with a front-edge pivot. Rear lights and front lights are separate meshes.
LODs are separate files: put each in a LODGroup yourself. Lower LODs are automatic decimation.
Materials are flat colour PBR values; recreate or remap them as URP/Lit.

## Missing from the spec
- Sculpted production bodywork, panel gaps, door handles, hinges, indicators, wheel arch trim
- Door trims, air vents, mirrors inside the cabin, mats, interior lights
- Engine bay, radiator, drivetrain, detailed underbody, exhaust pipes
- Texture maps (UVs are automatic smart-project only, not authored)
- Modular accessory library, damage variants, collision meshes
- Separate tailgate/bonnet-lid parts on hatchbacks and SUVs
- Mariner convertible roof
- W06 rear doors and bed need cleanup; W11 is a simplified buggy

Regenerate: run build.py with bpy 5.0 (Python 3.11) for the first three, then `python more.py W03 W04 ...` from the same folder.

## Design dimensions (metres)
| Car | Body length | Wheelbase | Track | Wheel radius |
|---|---|---|---|---|
| W01_PULSE | 4.20 | 2.60 | 1.56 | 0.33 |
| W02_VORTEX | 4.55 | 2.70 | 1.66 | 0.35 |
| D3P_PINK_VENOM | 4.50 | 2.68 | 1.78 | 0.36 |
| W03_HAVOC | 4.90 | 2.90 | 1.82 | 0.36 |
| W04_STRIKER | 4.20 | 2.60 | 1.82 | 0.38 |
| W05_TITAN | 4.70 | 2.85 | 1.88 | 0.43 |
| W06_OUTLAW | 5.40 | 3.40 | 1.96 | 0.45 |
| W07_PHANTOM | 4.60 | 2.70 | 1.96 | 0.35 |
| W08_APEX | 4.70 | 2.80 | 2.00 | 0.36 |
| W09_HERITAGE | 4.50 | 2.60 | 1.64 | 0.35 |
| W10_CYBERION | 4.60 | 2.95 | 1.82 | 0.37 |
| W11_SAND_REAPER | 4.10 | 2.90 | 1.16 | 0.50 |
| W12_WILDFANG | 4.60 | 2.75 | 1.82 | 0.39 |
| W13_MARINER | 4.85 | 2.90 | 1.80 | 0.37 |
| W14_IRONCLAD | 4.85 | 2.85 | 2.02 | 0.39 |
| W15_REDLINE | 4.65 | 2.75 | 2.04 | 0.36 |
