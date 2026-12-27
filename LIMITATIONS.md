# Limitations

- One run per task and engine. Run-to-run variation is unknown, so small differences mean nothing and large ones are only observations.
- One model, one effort level and one agent harness. Other models may behave differently.
- The model probably saw far more Blender code than Sculta or Bob code in training. Sculta and Bob get their language reference in the prompt, and Blender does not need one.
- The harness gives Blender an export step and a topology report that stock Blender lacks. Blender users without such a harness may see different token counts.
- The agents could not use the renderers, lint tools beyond the build report, MCP servers or skills of Sculta and Bob. Their normal workflow may be better or worse than what was measured.
- The machine was shared with the owner's other work. Wall-clock times are affected. Token counts are affected only where the time limit cut a run short.
- Automated checks measure dimensions, names, topology and contact. They do not measure beauty. A model can pass and look poor, or look good and fail.
- The visual assessment by an AI is not a human preference study.
- Nine shell commands were denied because agents chained `sed` or heredocs with the permitted commands (Blender 4, Bob 3, Sculta 2). The agents then repeated the work another way, which cost extra output tokens for all three engines.
- The first run of the study wrote slightly more to the prompt cache than later runs could read back. This affects the cost estimate by about one cent.
- The validator was changed twice after results existed. Both changes are described in `PROTOCOL.md`.
- API list prices are estimates. The runs used a subscription, whose limits are not published as token prices.
- The tasks, the validator and the assessment come from the same author, with AI assistance.
