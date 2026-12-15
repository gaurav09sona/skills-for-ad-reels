import { Config } from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
// Quality first: the file gets re-compressed by every platform it lands on,
// so leave headroom (x264 default is 18).
Config.setCrf(15);
/*
 * The 30s default is not enough. Rendering runs several tabs in parallel and each
 * one has to finish loading the fonts — a subsetted CJK face plus KaTeX's glyph
 * set — before it will paint frame 0; six of them competing for bandwidth really
 * does hit the limit. `remotion still` never trips it, so this one only shows up
 * at final render time, as a delayRender() timeout that reads like a font bug.
 */
Config.setDelayRenderTimeoutInMilliseconds(120_000);
