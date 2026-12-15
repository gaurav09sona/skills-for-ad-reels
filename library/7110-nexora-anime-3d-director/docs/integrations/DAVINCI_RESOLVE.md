# DaVinci Resolve handoff

Run the normal NEXORA render first. The production pipeline creates an FCPXML file under `projects/<project-id>/postproduction/` and a report beside it.

The timeline contains the final picture track, then separate dialogue, background music and sound-effect stems on independent audio lanes. The mixed audio embedded in the MP4 is muted in the handoff timeline to avoid doubling the audio stems.

Import the `.fcpxml` file into DaVinci Resolve. Check frame rate, timeline duration, media relinking and audio lane positions before editing. This exporter does not control the Resolve GUI and does not claim that Resolve itself has rendered the project.
