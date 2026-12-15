---
name: wanvideo-nodes-reference
description: "ComfyUI WanVideo node reference - correct nodes for Wan2.1 video generation"
category: video-gen
---

# WanVideo ComfyUI Nodes Reference

## Critical: Use WanVideo-Specific Nodes

WanVideo requires **dedicated nodes**, NOT generic Stable Diffusion nodes.

## Correct Node Chain

```
WanVideoModelLoader → WanVideoTextEncode → WanVideoEmptyEmbeds → WanVideoSampler → WanVideoDecode → VHS_VideoCombine
```

## Node Details

### 1. WanVideoModelLoader (NOT DiffusionModelLoaderKJ)
```json
{
  "class_type": "WanVideoModelLoader",
  "inputs": {
    "model": "Wan2_1-T2V-1_3B_fp8_e4m3fn.safetensors",
    "base_precision": "bf16",
    "quantization": "disabled",
    "load_device": "offload_device"
  }
}
```
Output: `WANVIDEOMODEL`

### 2. LoadWanVideoT5TextEncoder (NOT CLIPLoader)
```json
{
  "class_type": "LoadWanVideoT5TextEncoder",
  "inputs": {
    "model_name": "umt5-xxl-enc-fp8_e4m3fn.safetensors",
    "precision": "bf16"
  }
}
```
Output: `WANTEXTENCODER`

### 3. WanVideoTextEncode (NOT CLIPTextEncode)
```json
{
  "class_type": "WanVideoTextEncode",
  "inputs": {
    "positive_prompt": "...",
    "negative_prompt": "...",
    "t5": ["2", 0]
  }
}
```
Output: `WANVIDEOTEXTEMBEDS`

### 4. WanVideoEmptyEmbeds (for T2V)
```json
{
  "class_type": "WanVideoEmptyEmbeds",
  "inputs": {
    "width": 480,
    "height": 832,
    "num_frames": 49
  }
}
```
Output: `WANVIDIMAGE_EMBEDS`

### 5. WanVideoSampler (NOT KSampler)
```json
{
  "class_type": "WanVideoSampler",
  "inputs": {
    "model": ["1", 0],
    "image_embeds": ["4", 0],
    "text_embeds": ["3", 0],
    "steps": 20,
    "cfg": 6.0,
    "shift": 5.0,
    "seed": 12345,
    "force_offload": true,
    "riflex_freq_index": 0,
    "scheduler": "unipc"
  }
}
```

### 6. WanVideoVAELoader (NOT VAELoader)
```json
{
  "class_type": "WanVideoVAELoader",
  "inputs": {
    "model_name": "Wan2_1_VAE_bf16.safetensors",
    "precision": "bf16"
  }
}
```
Output: `WANVAE`

### 7. WanVideoDecode (NOT VAEDecode)
```json
{
  "class_type": "WanVideoDecode",
  "inputs": {
    "vae": ["6", 0],
    "samples": ["5", 0],
    "enable_vae_tiling": false,
    "tile_x": 272,
    "tile_y": 272,
    "tile_stride_x": 144,
    "tile_stride_y": 128
  }
}
```

### 8. VHS_VideoCombine (Output Node)
```json
{
  "class_type": "VHS_VideoCombine",
  "inputs": {
    "frame_rate": 24,
    "filename_prefix": "shot1",
    "format": "video/h264-mp4",
    "pix_fmt": "yuv420p",
    "crf": 19,
    "images": ["25", 0]
  }
}
```

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `Node 'SaveAnimatedWEBM' not found` | Using wrong output node | Use `VHS_VideoCombine` |
| `received_type(MODEL) mismatch input_type(WANVIDEOMODEL)` | Using CheckpointLoaderSimple | Use `WanVideoModelLoader` |
| `received_type(IMAGE) mismatch input_type(WANVIDIMAGE_EMBEDS)` | Wrong sampler connection | Use `WanVideoSampler` with `image_embeds` |
| `The Wan 2.6 model does not support 480p` | Resolution too low for Wan 2.6 | Use 720p+ or Wan 2.5 |
| `Unauthorized: Please login` | Using WanTextToVideoApi | Use local nodes instead |

## Output File Download

VHS_VideoCombine outputs are in:
```json
{
  "outputs": {
    "27": {
      "gifs": [{
        "filename": "shot1_00001.mp4",
        "subfolder": "",
        "type": "output"
      }]
    }
  }
}
```

Download via: `http://YOUR_COMFYUI_HOST:8188/view?filename=shot1_00001.mp4&type=output`

## I2V (Image-to-Video)

For I2V, use `WanVideoImageToVideoEncode` instead of `WanVideoEmptyEmbeds`:
```json
{
  "class_type": "WanVideoImageToVideoEncode",
  "inputs": {
    "width": 480,
    "height": 832,
    "num_frames": 49,
    "start_latent_strength": 0.65,
    "vae": ["16", 0],
    "start_image": ["17", 0]
  }
}
```

## User's Mature Scripts

The user has working scripts at `~/.hermes/skills/video-gen/`:
- `run_video_gen.sh` - Main pipeline
- `scripts/workflow_generator.js` - Workflow generation
- `scripts/submit_workflow.js` - Job submission with retry

**Always use these scripts instead of writing new ones.**