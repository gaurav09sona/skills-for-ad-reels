> Source: https://www.remotion.dev/docs/ssr-node

[Skip to main content](https://www.remotion.dev/docs/ssr-node#__docusaurus_skipToContent_fallback)

Copy page

On this page

The NPM package [`@remotion/renderer`](https://www.remotion.dev/docs/renderer)
 provides you with "**S**erver-**S**ide **R**endering" APIs for rendering media programmatically.  
These functions can be used in Node.js and Bun.

Rendering a video takes three steps:

[](https://www.remotion.dev/docs/ssr-node#1)

[1](https://www.remotion.dev/docs/ssr-node#1)

[](https://www.remotion.dev/docs/ssr-node#1)
Creating a [Remotion Bundle](https://www.remotion.dev/docs/terminology/bundle)

[](https://www.remotion.dev/docs/ssr-node#2)

[2](https://www.remotion.dev/docs/ssr-node#2)

[](https://www.remotion.dev/docs/ssr-node#2)
Select the composition to render and calculate its metadata

[](https://www.remotion.dev/docs/ssr-node#3)

[3](https://www.remotion.dev/docs/ssr-node#3)

[](https://www.remotion.dev/docs/ssr-node#3)
Render the video, audio, still or image sequence.

Example script[​](https://www.remotion.dev/docs/ssr-node#example-script "Direct link to Example script")

---------------------------------------------------------------------------------------------------------

Follow this commented example to see how to render a video:

render.mjs

``import {bundle} from '@remotion/bundler'; import {renderMedia, selectComposition} from '@remotion/renderer'; import path from 'path'; // The composition you want to render const compositionId = 'HelloWorld'; // You only have to create a bundle once, and you may reuse it // for multiple renders that you can parametrize using input props. const bundleLocation = await bundle({   entryPoint: path.resolve('./src/index.ts'),   // If you have a webpack override in remotion.config.ts, pass it here as well.   webpackOverride: (config) => config, }); // Parametrize the video by passing props to your component. const inputProps = {   foo: 'bar', }; // Get the composition you want to render. Pass `inputProps` if you // want to customize the duration or other metadata. const composition = await selectComposition({   serveUrl: bundleLocation,   id: compositionId,   inputProps, }); // Render the video. Pass the same `inputProps` again // if your video is parametrized with data. await renderMedia({   composition,   serveUrl: bundleLocation,   codec: 'h264',   outputLocation: `out/${compositionId}.mp4`,   inputProps, }); console.log('Render done!');``Copy

This flow is customizable. Click on one of the SSR APIs to read about its options:

*   [`getCompositions()`](https://www.remotion.dev/docs/renderer/get-compositions)
     - Get a list of available compositions from a Remotion project.
*   [`selectComposition()`](https://www.remotion.dev/docs/renderer/select-composition)
     - Get a list of available compositions from a Remotion project.
*   [`renderMedia()`](https://www.remotion.dev/docs/renderer/render-media)
     - Render a video or audio.
*   [`renderFrames()`](https://www.remotion.dev/docs/renderer/render-frames)
     - Render an image sequence.
*   [`renderStill()`](https://www.remotion.dev/docs/renderer/render-still)
     - Render a still image.
*   [`stitchFramesToVideo()`](https://www.remotion.dev/docs/renderer/stitch-frames-to-video)
     - Encode a video based on an image sequence
*   [`openBrowser()`](https://www.remotion.dev/docs/renderer/open-browser)
     - Share a browser instance across function calls for improved performance.

Linux Dependencies[​](https://www.remotion.dev/docs/ssr-node#linux-dependencies "Direct link to Linux Dependencies")

---------------------------------------------------------------------------------------------------------------------

If you are on Linux, Chrome Headless Shell requires some shared libraries to be installed. See [Linux Dependencies](https://www.remotion.dev/docs/miscellaneous/linux-dependencies)
.

SSR APIs in Next.js[​](https://www.remotion.dev/docs/ssr-node#ssr-apis-in-nextjs "Direct link to SSR APIs in Next.js")

-----------------------------------------------------------------------------------------------------------------------

If you are using Next.js, you will not be able to use `@remotion/bundler` because of the limitations explained in [Can I render videos in Next.js?](https://www.remotion.dev/docs/miscellaneous/nextjs)
 Refer to the page for possible alternatives.  
We recommend [Lambda](https://www.remotion.dev/docs/lambda)
 for use in Next.js.

See also[​](https://www.remotion.dev/docs/ssr-node#see-also "Direct link to See also")

---------------------------------------------------------------------------------------

*   [Server-side rendering](https://www.remotion.dev/docs/ssr)
    

*   [Example script](https://www.remotion.dev/docs/ssr-node#example-script)
    
*   [Linux Dependencies](https://www.remotion.dev/docs/ssr-node#linux-dependencies)
    
*   [SSR APIs in Next.js](https://www.remotion.dev/docs/ssr-node#ssr-apis-in-nextjs)
    
*   [See also](https://www.remotion.dev/docs/ssr-node#see-also)
