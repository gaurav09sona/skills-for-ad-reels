> Source: https://www.remotion.dev/docs/renderer

[Skip to main content](https://www.remotion.dev/docs/renderer#__docusaurus_skipToContent_fallback)

Copy page

On this page

The `@remotion/renderer` package provides APIs for rendering video server-side. The package is also internally used by the Remotion CLI and [Remotion Lambda](https://www.remotion.dev/docs/lambda)
.

warning

The configuration file has no effect when using these APIs.

Installation[​](https://www.remotion.dev/docs/renderer#installation "Direct link to Installation")

---------------------------------------------------------------------------------------------------

*   Remotion CLI
*   npm
*   bun
*   pnpm
*   yarn

npx remotion add @remotion/renderer

Copy

npm i --save-exact @remotion/renderer@4.0.476

Copy

This assumes you are currently using v4.0.476 of Remotion.  
Also update `remotion` and all `` `@remotion/*` `` packages to the same version.  
Remove all `^` character in front of the version numbers of it as it can lead to a version conflict.

pnpm i @remotion/renderer@4.0.476

Copy

This assumes you are currently using v4.0.476 of Remotion.  
Also update `remotion` and all `` `@remotion/*` `` packages to the same version.  
Remove all `^` character in front of the version numbers of it as it can lead to a version conflict.

bun i @remotion/renderer@4.0.476

Copy

This assumes you are currently using v4.0.476 of Remotion.  
Also update `remotion` and all `` `@remotion/*` `` packages to the same version.  
Remove all `^` character in front of the version numbers of it as it can lead to a version conflict.

yarn --exact add @remotion/renderer@4.0.476

Copy

This assumes you are currently using v4.0.476 of Remotion.  
Also update `remotion` and all `` `@remotion/*` `` packages to the same version.  
Remove all `^` character in front of the version numbers of it as it can lead to a version conflict.

Server-side rendering examples[​](https://www.remotion.dev/docs/renderer#server-side-rendering-examples "Direct link to Server-side rendering examples")

---------------------------------------------------------------------------------------------------------------------------------------------------------

See the [Server-side rendering](https://www.remotion.dev/docs/ssr)
 for some examples of how to use server-side rendering.

Available functions[​](https://www.remotion.dev/docs/renderer#available-functions "Direct link to Available functions")

------------------------------------------------------------------------------------------------------------------------

The following APIs are available in the `@remotion/renderer` package:

[**getCompositions()**\
\
List available compositions](https://www.remotion.dev/docs/renderer/get-compositions)
[**selectComposition()**\
\
Get a composition](https://www.remotion.dev/docs/renderer/select-composition)
[**renderMedia()**\
\
Render a video or audio](https://www.remotion.dev/docs/renderer/render-media)
[**renderFrames()**\
\
Render a series of images](https://www.remotion.dev/docs/renderer/render-frames)
[**renderStill()**\
\
Render a single image](https://www.remotion.dev/docs/renderer/render-still)
[**stitchFramesToVideo()**\
\
Turn images into a video](https://www.remotion.dev/docs/renderer/stitch-frames-to-video)
[**openBrowser()**\
\
Open a Chrome browser to reuse across renders](https://www.remotion.dev/docs/renderer/open-browser)
[**ensureBrowser()**\
\
Open a Chrome browser to reuse across renders](https://www.remotion.dev/docs/renderer/ensure-browser)
[**makeCancelSignal()**\
\
Create token to later cancel a render](https://www.remotion.dev/docs/renderer/make-cancel-signal)
[**getVideoMetadata()**\
\
Get metadata from a video file in Node.js](https://www.remotion.dev/docs/renderer/get-video-metadata)
[**getSilentParts()**\
\
Obtain silent portions of a video or audio](https://www.remotion.dev/docs/renderer/get-silent-parts)
[**combineChunks()**\
\
Combine chunks of partial renders](https://www.remotion.dev/docs/renderer/combine-chunks)
[**ensureFfmpeg()**\
\
Check for ffmpeg binary and install if not existing](https://www.remotion.dev/docs/renderer/ensure-ffmpeg)
[**ensureFfprobe()**\
\
Check for ffprobe binary and install if not existing](https://www.remotion.dev/docs/renderer/ensure-ffprobe)
[**getCanExtractFramesFast()**\
\
Probes for fast extraction for <OffthreadVideo>](https://www.remotion.dev/docs/renderer/get-can-extract-frames-fast)

What's the difference between `renderMedia()` and `renderFrames()`?[​](https://www.remotion.dev/docs/renderer#whats-the-difference-between-rendermedia-and-renderframes "Direct link to whats-the-difference-between-rendermedia-and-renderframes")

----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

In Remotion 3.0, we added the [`renderMedia()`](https://www.remotion.dev/docs/renderer/render-media)
 API which combines `renderFrames()` and `stitchFramesToVideo()` into one simplified step and performs the render faster. Prefer `renderMedia()` if you can.

*   [Installation](https://www.remotion.dev/docs/renderer#installation)
    
*   [Server-side rendering examples](https://www.remotion.dev/docs/renderer#server-side-rendering-examples)
    
*   [Available functions](https://www.remotion.dev/docs/renderer#available-functions)
    
*   [What's the difference between `renderMedia()` and `renderFrames()`?](https://www.remotion.dev/docs/renderer#whats-the-difference-between-rendermedia-and-renderframes)
