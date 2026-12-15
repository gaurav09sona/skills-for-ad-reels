import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// Without this the encode lands as bt470bg/full-range, which platforms that
// assume BT.709 for HD render with shifted colour and crushed blacks.
Config.setColorSpace("bt709");
