# External image/video generation adapters

NEXORA separates prompt direction from media-provider execution.

- Runway adapter: text-to-image, text-to-video and image-to-video task creation, polling and output download.
- OpenAI adapter: image generation via the Images API.
- Claude/connected MCP tools: preferred when the user has an authorized provider connector available in the Claude session.

External generation is optional. A provider request is not the same as locally renderable 3D geometry: generated images/video are visual plates/references unless converted into a supported 3D asset or used as an environment/background layer. AI-generated video generally is not a skeletal animation clip and cannot be retargeted like VRMA without a separate motion reconstruction step.

All provider credentials are external secrets. Keep them out of source files, `.skill`/ZIP archives, prompts, and project manifests. Record model, prompt, task ID, provider, local downloaded path, licence/usage data, and cost information returned by the provider.
