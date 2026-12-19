# Jonz Maschine Bridge

**0.1 Beta · Windows x64 · Python 3.11+ · MIT**

Ask an MCP assistant to write a MIDI groove, audition a bass line or switch scenes in standalone Maschine 3. This independent community project uses local Windows MIDI and a small stdio server. It works with the desktop software and does not require a Maschine+ device.

## Try the included beat

Import [Pocket-98.mid](Patterns/Pocket-98.mid) into an empty pattern. Set the tempo to 98 BPM. Map kick, snare and closed hat to MIDI notes 36, 37 and 38. The groove runs for two bars. MIDI contains notes, so choose a kit in Maschine to hear it.

## Connect to Codex

1. Download the repository using **Code > Download ZIP**. Extract it to a permanent writable folder.
2. Install [64-bit Python](https://www.python.org/downloads/windows/) 3.11 or newer with the launcher or PATH enabled. No additional Python packages are needed.
3. Double-click **Connect.cmd**. It registers the full bridge path in your user .codex/config.toml and backs up an existing configuration before changing it. An existing jonz_maschine entry is left alone.
4. Restart Codex. Open standalone Maschine 3 from Start. The bridge expects the default installation under Program Files/Native Instruments/Maschine 3.
5. Ask **"Use jonz_maschine to check status, then export a two-bar drum pattern at 98 BPM on channel 1. Use notes 36, 37 and 38. Do not play it live."** Import the resulting file from Patterns.

For another stdio MCP client, set the command to your Python executable and pass the absolute path to bridge.py as its only argument. To disconnect, remove the jonz_maschine server section and its command and args from your client settings, then restart. If you moved the folder, remove the old entry before reconnecting.

## Optional live setup

Create a single virtual port named **Jonz Maschine** with [loopMIDI](https://www.tobias-erichsen.de/software/loopmidi.html). Keep it running. Enable that port in Maschine MIDI inputs and leave its output disabled to avoid feedback. Route a Sound or Group to channel 1 on this input.

Start at low volume with recording off. Ask **"Send one short note at pitch 36, velocity 40 on channel 1."** If you hear nothing, check the port name, routing and instrument. Live timing runs independently of the Maschine transport.

| Tool | What it does |
| --- | --- |
| status | Reports install detection, visible window titles and MIDI outputs to the calling client. |
| launch | Requests a standalone launch. Open manually if Windows blocks it. |
| toggle_play | Posts Space to the foreground Maschine window. Close dialogs and leave text fields first. Playback state is unknown. |
| export_midi | Writes a fresh MIDI file in Patterns without requiring a port. |
| play_notes | Sends up to 20 seconds of MIDI notes. |
| scene | Sends Program Change for slots 1 to 128. Configure Edit > MIDI Change for scenes on the same source and channel first. |
| mapped_cc | Sends a controller value. Map the control with MIDI Learn before using it. |

Each note uses [start tick, pitch, velocity, duration ticks]. There are 480 ticks per quarter note. A four-beat bar uses 1920 ticks.

## Beta limits and tests

The bridge cannot inspect project contents, confirm that Maschine acted on a message or record audio. Use a trusted MCP client and review tool requests. Status results may include project names from window titles.

Run **python test.py** from the extracted folder. Tests check configuration creation and backup, MCP messages, MIDI export and simulated outbound events. They write a test MIDI file without playing notes. Run **python bridge.py status** for local diagnostics.

Independent project. Native Instruments does not sponsor or endorse this bridge. Maschine and virtual MIDI software are separate downloads.
