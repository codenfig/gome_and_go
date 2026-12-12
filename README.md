# Come and Go — Blender Grease Pencil music video

An editable, script-generated **2D cartoon music video** planned to match the supplied 4:46.992 *Come and Go* audio. The narrative follows a fictional traveler returning to his old neighborhood, encountering glass towers, screens and unfamiliar social dynamics, and ultimately reconnecting with humanity. The visuals are original fictional cartoon characters, **not portraits of the musical artists**.

## Requirements

- Blender **4.3+** with the Grease Pencil v3 Python API (Blender 4.5 LTS recommended)
- Audio you own or have permission to use, placed at `assets/come_and_go.mp3`
- FFmpeg video support in your Blender installation

## Build editable `.blend` file

```bash
mkdir -p assets outputs
# Copy the uploaded song into assets/come_and_go.mp3
blender -b --python build_animation.py -- --audio assets/come_and_go.mp3
```

Open `outputs/come_and_go.blend` to edit individual Grease Pencil objects. Each of 10 shots is a separate Grease Pencil illustration with a timed visibility track; captions are separate Blender text objects. The camera is orthographic, the composition is 16:9, and the nominal timeline is 24 FPS at 1280×720.

## Render the music video

```bash
blender -b -t 4 --python build_animation.py -- --audio assets/come_and_go.mp3 --render
```

This writes `outputs/come_and_go.mp4`, with the sound added as a Blender sequencer audio strip. Rendering the full 4:47 video can require substantial resources. Start with a single frame in the Blender UI to confirm compatibility with your installed release.

## Storyboard

| Seconds | Shot | Theme |
|---|---|---|
| 0–25 | The Return | A mysterious voice reappears |
| 25–52 | Memories | Corner stores, friends, trees |
| 52–82 | New Streets | Glass towers replace an old neighborhood |
| 82–112 | Human Heart | Handshakes and personal connection |
| 112–145 | Come and Go | The chorus celebrates enduring love |
| 145–180 | Screens | Everyone is absorbed in a phone |
| 180–212 | Compassion | Searching for humanity and empathy |
| 212–241 | New Connections | Technology brings people together |
| 241–266 | The Chorus | Community and hope |
| 266–287 | Home | The song lives on |

Shot boundaries are **editorial approximations** from the song's narrative rather than automatic beat-detection or precise word-level lyric synchronization. Adjust `SCENES` in the script to fine-tune timings. Captions are short thematic phrases, not verbatim lyric subtitles.

## Note on audio

The MP3 is deliberately **not checked into the repository**. This avoids making assumptions about publishing rights and keeps GitHub source-only. Run the script with your own copy of the uploaded recording.

## Status

This repository contains Blender animation source. It is not a claim that the rendered MP4 has been generated, QA'd or uploaded. Rendering requires a working Blender installation.