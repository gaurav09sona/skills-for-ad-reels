---
id: ue-local-generation-backends
name: UE Local Generation Backends
description: Integrate locally hosted open-source image, texture, mesh, animation, or audio generation services into a safe Unreal content pipeline.
keywords: open source model,local generation,image to 3d,text to 3d,comfyui,generative asset,model backend
---

# UE Local Generation Backends

Treat generation as an asynchronous provider contract: capabilities, health, model discovery, typed inputs, submitted job ID, progress, cancellation, bounded outputs, and structured errors. Keep backend-specific request/response formats behind adapters; Unreal-facing jobs and artifact metadata remain normalized.

Never expose arbitrary shell execution as a generation backend. Download/install actions need explicit confirmation, checksums or trusted provenance where available, disk-space reporting, and a plugin-owned environment. Do not claim a model supports image conditioning, commercial use, or a file format without verified metadata.

Store prompts, seeds, model/version, workflow identifier, source references, license/provenance, and output hashes with generated artifacts. Present outputs for review before importing. Then use the normal bounded import pipeline and permission-gated placement; generation success alone is not Unreal import success.
