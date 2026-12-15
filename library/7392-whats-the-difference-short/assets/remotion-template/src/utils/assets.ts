import { staticFile } from "remotion";

export const resolveAssetSource = (source: string): string => {
  if (/^(https?:)?\/\//i.test(source) || source.startsWith("data:")) {
    return source;
  }
  return staticFile(source.replace(/^\/+/, ""));
};
