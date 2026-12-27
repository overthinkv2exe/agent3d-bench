`model.sculta` is a Sculta-Pipe script run with `sculta eval --strict --critique --scene`. Every top-level name that does not start with `_` is exported as a part under that name, so prefix helpers with `_`. The report lists each part and any lint findings.

`./docs <topic>` prints `sculta spec --topic <topic>`: patterns, deform, curves, uv, remesh, scene, stdlib, limits. The core language, from `sculta spec`:

```
{SPEC}
```
