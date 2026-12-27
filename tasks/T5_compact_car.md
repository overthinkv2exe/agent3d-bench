**Compact passenger car (exterior only).** A generic five-door hatchback of original design, no brand marks. The front of the car faces -Y, so its length runs along Y.

- Overall 4.0 long (Y), 1.75 wide (X, without mirrors) and 1.5 high (Z), centred on X=0 and Y=0, tyres touching z=0.
- `body`: a car-like shape with bonnet, raked windscreen, roof and tailgate, not a plain box. It has wheel arches cut out or recessed around all four wheels, and ground clearance of 0.12 to 0.30.
- `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr`: radius 0.31, axle along X, wheelbase 2.5 (axles at y=-1.25 and y=1.25). Each has a dark tyre and a lighter rim with visible spokes or holes. Left is -X, right is +X.
- `windshield`, `window_rear`, and side windows `window_fl`, `window_fr`, `window_rl`, `window_rr` in a dark glass material.
- `door_fl`, `door_fr`, `door_rl`, `door_rr`: distinct door panels, separated by visible gaps or raised from the body, each with a handle (`handle_fl` and so on).
- `headlight_l`, `headlight_r`, `taillight_l`, `taillight_r`, `bumper_front`, `bumper_rear`, `mirror_l`, `mirror_r`.
- At least five distinct materials. All parts are attached; nothing floats.
