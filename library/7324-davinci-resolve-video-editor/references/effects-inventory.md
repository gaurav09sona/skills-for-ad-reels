# Resolve Effects Inventory

## Table of Contents

- [Overview](#overview)
- [Visual Families](#visual-families)
- [Edit Effects](#edit-effects)
- [Edit Transitions](#edit-transitions)
- [Fairlight Audio](#fairlight-audio)
- [Control Rules](#control-rules)

## Overview

Inventory source on the current machine:

- `C:\Program Files\Blackmagic Design\DaVinci Resolve\Fusion\Templates\Templates.drfx`
- `C:\Program Files\Blackmagic Design\DaVinci Resolve\BMDAudioPlugins.dll`
- `C:\Program Files\Blackmagic Design\DaVinci Resolve\FairlightPage.dll`

This map is for installed names only. Use it to choose the exact effect or transition name before automating a clip.

## Visual Families

- `Edit/Titles` - 133
- `Edit/Transitions` - 67
- `Edit/Generators` - 44
- `Fusion/Lens Flares` - 40
- `Edit/Effects` - 29
- `Fusion/Shaders` - 27
- `Fusion/Particles` - 22
- `Fusion/Styled Text` - 16
- `Fusion/Backgrounds` - 13
- `Fusion/How To` - 12
- `Fusion/Motion Graphics` - 5
- `Fusion/Generators` - 4
- `Fusion/Tools` - 3
- `Fusion/Looks` - 1

## Edit Effects

- Arrow Name
- Binoculars
- CCTV
- Colored Border
- Comic Book
- Digital Glitch
- Drone Overlay
- DSLR
- DVE
- Energy Mask
- Flying Flag
- Graphic Cross Overlay
- Graphic Shape Overlay
- Highlight Stretch
- Hologram Glitch
- Night Vision
- Noise Distortion
- Outer Stroke
- Paper Edge
- Pen Stroke Arrow
- Pen Stroke Circle
- Pen Stroke Line
- Repeat
- Shape Circle
- Slice
- Stretch Region
- Video Call
- Video Camera
- Watermark

## Edit Transitions

- Block Glitch
- Box Twist
- Box Wipe
- Brightness Flash
- Camera Shake
- Checker Wipe
- Circle Spin
- Circles
- Crash Zoom
- Cross Dissolve
- Cube
- Detail Dissolve
- Disarrange
- Drop Warp
- Edgy
- Elastic Rubber
- Fall and Bounce
- Film Strip
- Flip 3D
- Fold
- Foreground Wipe
- Glitch
- Glow
- Horizon Reveal
- Inverse Flash
- Logo Wipe
- Luma Wipe
- Mosaic
- Mosaic Center Wipe
- Mosaic Dissolve
- Mosaic Edge Wipe
- Multi Circle Wipe
- Noise Dissolve
- Page Curl
- Paint On
- Pan Down
- Pan Left
- Pan Right
- Pan Up
- Perspective
- Pop Wobble
- Pop Wobble Reverse
- Posterize
- Radial
- RGB Splitter
- Ripple Warp
- Rotate
- Rotate 90
- Round and Down
- Shape Transition
- Shash
- Shatter
- Slice Push
- Slide and Hold
- Slide Down
- Slide Left
- Slide Right
- Slide Up
- Spin
- Stretch Blur
- Three Color Flash
- Tile Wipe
- Tunnel of Light
- Vee Wipe
- Warp
- Zoom In
- Zoom In and Out

## Fairlight Audio

Detected modules:

- AI Dialogue (`AI_Dialog`)
- AI Dialogue Advanced (`AI_DialogAdvanced`)
- AI Dialogue Rider (`AI_DialogRider`)
- AI Voice-Over Recording (`AI_VoiceOverRecording`)
- Chorus (`BMDChorus`)
- Convolution Reverb (`BMDConvolutionReverb`)
- De-Esser (`BMDDeesser`)
- Dialogue Processor (`BMDDialogProcessor`)
- Distortion (`BMDDistortion`)
- Equalizer (`BMDEq`)
- Flanger (`BMDFlanger`)
- Frequency Analyzer (`BMDFrequency`)
- Limiter (`BMDLimiter`)
- Multiband Compressor (`BMDMultiBandCompressor`)
- Noise Reduction (`BMDNoiseReduction`)
- Pitch Shift (`BMDAudioPitchShift`)
- Reverb (`BMDReverb`)
- Stereo Delay (`BMDStereoDelay`)
- Stereo Echo (`BMDStereoEcho`)
- Stereo Fixer (`BMDStereoFixer`)
- Stereo Width (`BMDStereoWidth`)
- Voice Isolation (`BMDVoiceIsolationControl`)

Useful UI/action strings found in the installed audio stack:

- AI Voice Isolation
- Apply Dialogue Profile
- Apply Reverb Profile
- Apply to Clip EQ
- Apply to Track EQ
- Capture Dialogue Profile
- Capture Reverb Profile
- Jump To Transient
- OpenEQDialogForSelectedClips
- Paste EQ to Clips
- Reset EQ for Clips
- Transient Detection
- Voice Convert
- Voice Isolation
- Voice Isolation Native Multi-Channel

## Control Rules

- Use API first when Resolve exposes a real method:
  - `InsertOFXGeneratorIntoTimeline(generatorName)` for supported OFX generators.
  - `GetFairlightPresets()` and `ApplyFairlightPresetToCurrentTimeline(name)` for Fairlight presets.
  - `SetInput()` on Fusion tools once a Fusion comp exists on the clip.
- Use UI automation when the effect is installed but its parameters are not exposed by a stable API, especially for native transitions and Edit-page effect tweaking.
- Refresh the installed map after Resolve/plugin updates instead of guessing names from memory.
