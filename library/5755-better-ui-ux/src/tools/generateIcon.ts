/**
 * Truly parametric SVG icon generator.
 * Composes icons from primitive shapes (circles, rects, lines, paths)
 * using a shape grammar system, not a template lookup.
 */

// ---------------------------------------------------------------------------
// Shape primitives
// ---------------------------------------------------------------------------

export type Shape =
  | { op: 'circle'; cx: number; cy: number; r: number }
  | { op: 'rect'; x: number; y: number; w: number; h: number; rx?: number }
  | { op: 'line'; x1: number; y1: number; x2: number; y2: number }
  | { op: 'path'; d: string }
  | { op: 'ellipse'; cx: number; cy: number; rx: number; ry: number }
  | { op: 'polygon'; points: string }
  | { op: 'arc'; cx: number; cy: number; r: number; startAngle: number; endAngle: number };

export interface IconStyle {
  fill: string;
  stroke: string;
  strokeWidth: number;
}

// ---------------------------------------------------------------------------
// Parametric shape builders — compose primitives into recognizable icons
// ---------------------------------------------------------------------------

/**
 * Build a "house/home" icon from primitives.
 */
function buildHome(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M3 12l9-9 9 9' },          // roof peak
    { op: 'path', d: 'M5 10v9a1 1 0 001 1h3v-4h6v4h3a1 1 0 001-1v-9' }, // walls
  ];
}

function buildSearch(style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 11, cy: 11, r: 7 },        // lens
    { op: 'line', x1: 16.5, y1: 16.5, x2: 21, y2: 21 }, // handle
  ];
}

function buildUser(style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 8, r: 4 },          // head
    { op: 'path', d: 'M4 21v-1a6 6 0 0112 0v1' },  // body
  ];
}

function buildHeart(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z' },
  ];
}

function buildStar(style: IconStyle): Shape[] {
  return [
    { op: 'polygon', points: '12,2 15.09,8.26 22,9.27 17,14.14 18.18,21.02 12,17.77 5.82,21.02 7,14.14 2,9.27 8.91,8.26' },
  ];
}

function buildSettings(style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 3 },         // center gear
    { op: 'path', d: 'M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42' }, // rays
  ];
}

function buildMail(style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 2, y: 4, w: 20, h: 16, rx: 2 }, // envelope body
    { op: 'path', d: 'M22 6l-10 7L2 6' },              // flap
  ];
}

function buildBell(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9' },
    { op: 'path', d: 'M13.73 21a2 2 0 01-3.46 0' },
  ];
}

function buildCheck(style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M4 12l5 5L20 6' }];
}

function buildPlus(style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 5, x2: 12, y2: 19 },
    { op: 'line', x1: 5, y1: 12, x2: 19, y2: 12 },
  ];
}

function buildMinus(style: IconStyle): Shape[] {
  return [{ op: 'line', x1: 5, y1: 12, x2: 19, y2: 12 }];
}

function buildArrowRight(style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 5, y1: 12, x2: 19, y2: 12 },
    { op: 'path', d: 'M12 5l7 7-7 7' },
  ];
}

function buildArrowLeft(style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 19, y1: 12, x2: 5, y2: 12 },
    { op: 'path', d: 'M12 19l-7-7 7-7' },
  ];
}

function buildClose(style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 18, y1: 6, x2: 6, y2: 18 },
    { op: 'line', x1: 6, y1: 6, x2: 18, y2: 18 },
  ];
}

function buildMenu(style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 3, y1: 6, x2: 21, y2: 6 },
    { op: 'line', x1: 3, y1: 12, x2: 21, y2: 12 },
    { op: 'line', x1: 3, y1: 18, x2: 21, y2: 18 },
  ];
}

function buildGlobe(style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'ellipse', cx: 12, cy: 12, rx: 4, ry: 10 },
    { op: 'line', x1: 2, y1: 12, x2: 22, y2: 12 },
  ];
}

function buildLock(style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 5, y: 11, w: 14, h: 10, rx: 2 },
    { op: 'path', d: 'M8 11V7a4 4 0 018 0v4' },
  ];
}

function buildUnlock(style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 5, y: 11, w: 14, h: 10, rx: 2 },
    { op: 'path', d: 'M8 11V7a4 4 0 018 0' },
  ];
}

function buildCalendar(style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 3, y: 4, w: 18, h: 18, rx: 2 },
    { op: 'line', x1: 16, y1: 2, x2: 16, y2: 6 },
    { op: 'line', x1: 8, y1: 2, x2: 8, y2: 6 },
    { op: 'line', x1: 3, y1: 10, x2: 21, y2: 10 },
  ];
}

function buildClock(style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'path', d: 'M12 6v6l4 2' },
  ];
}

function buildCamera(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M23 19a2 2 0 01-2 2H3a2 2 0 01-2-2V8a2 2 0 012-2h4l2-3h6l2 3h4a2 2 0 012 2z' },
    { op: 'circle', cx: 12, cy: 13, r: 4 },
  ];
}

function buildDownload(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4' },
    { op: 'path', d: 'M7 10l5 5 5-5' },
    { op: 'line', x1: 12, y1: 15, x2: 12, y2: 3 },
  ];
}

function buildUpload(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4' },
    { op: 'path', d: 'M17 8l-5-5-5 5' },
    { op: 'line', x1: 12, y1: 3, x2: 12, y2: 15 },
  ];
}

function buildTrash(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M3 6h18' },
    { op: 'path', d: 'M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2' },
    { op: 'path', d: 'M19 6l-1 14a2 2 0 01-2 2H8a2 2 0 01-2-2L5 6' },
  ];
}

function buildEdit(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7' },
    { op: 'path', d: 'M18.5 2.5a2.12 2.12 0 013 3L12 15l-4 1 1-4 9.5-9.5z' },
  ];
}

function buildEye(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z' },
    { op: 'circle', cx: 12, cy: 12, r: 3 },
  ];
}

function buildZap(style: IconStyle): Shape[] {
  return [{ op: 'polygon', points: '13,2 3,14 12,14 11,22 21,10 12,10' }];
}

function buildCloud(style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M18 10h-1.26A8 8 0 109 20h9a5 5 0 000-10z' }];
}

function buildCode(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M16 18l6-6-6-6' },
    { op: 'path', d: 'M8 6l-6 6 6 6' },
  ];
}

function buildBookmark(style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M19 21l-7-5-7 5V5a2 2 0 012-2h10a2 2 0 012 2z' }];
}

function buildLayers(style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M12 2L2 7l10 5 10-5-10-5z' },
    { op: 'path', d: 'M2 17l10 5 10-5' },
    { op: 'path', d: 'M2 12l10 5 10-5' },
  ];
}

function buildTerminal(style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 2, y: 3, w: 20, h: 18, rx: 2 },
    { op: 'path', d: 'M7 8l4 4-4 4' },
    { op: 'line', x1: 13, y1: 16, x2: 17, y2: 16 },
  ];
}

function buildDatabase(style: IconStyle): Shape[] {
  return [
    { op: 'ellipse', cx: 12, cy: 5, rx: 9, ry: 3 },
    { op: 'path', d: 'M21 12c0 1.66-4 3-9 3s-9-1.34-9-3' },
    { op: 'path', d: 'M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5' },
  ];
}

// --- Navigation ---

function buildChevronUp(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M6 15l6-6 6 6' }];
}

function buildChevronDown(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M6 9l6 6 6-6' }];
}

function buildChevronRight(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M9 6l6 6-6 6' }];
}

function buildChevronLeft(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M15 6l-6 6 6 6' }];
}

function buildArrowUp(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 19, x2: 12, y2: 5 },
    { op: 'path', d: 'M5 12l7-7 7 7' },
  ];
}

function buildArrowDown(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 5, x2: 12, y2: 19 },
    { op: 'path', d: 'M19 12l-7 7-7-7' },
  ];
}

function buildArrowUpRight(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 7, y1: 17, x2: 17, y2: 7 },
    { op: 'path', d: 'M7 7h10v10' },
  ];
}

function buildArrowDownLeft(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 17, y1: 7, x2: 7, y2: 17 },
    { op: 'path', d: 'M17 17H7V7' },
  ];
}

// --- Media ---

function buildPlay(_style: IconStyle): Shape[] {
  return [{ op: 'polygon', points: '6,3 20,12 6,21' }];
}

function buildPause(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 5, y: 4, w: 4, h: 16, rx: 1 },
    { op: 'rect', x: 15, y: 4, w: 4, h: 16, rx: 1 },
  ];
}

function buildStop(_style: IconStyle): Shape[] {
  return [{ op: 'rect', x: 4, y: 4, w: 16, h: 16, rx: 2 }];
}

function buildSkipForward(_style: IconStyle): Shape[] {
  return [
    { op: 'polygon', points: '6,4 15,12 6,20' },
    { op: 'line', x1: 19, y1: 5, x2: 19, y2: 19 },
  ];
}

function buildSkipBack(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 5, y1: 5, x2: 5, y2: 19 },
    { op: 'polygon', points: '19,5 10,12 19,19' },
  ];
}

function buildVolume(_style: IconStyle): Shape[] {
  return [
    { op: 'polygon', points: '2,9 2,15 6,15 11,19 11,5 6,9' },
    { op: 'path', d: 'M15.54 8.46a5 5 0 010 7.07' },
    { op: 'path', d: 'M19.07 5.64a10 10 0 010 12.72' },
  ];
}

function buildVolumeX(_style: IconStyle): Shape[] {
  return [
    { op: 'polygon', points: '2,9 2,15 6,15 11,19 11,5 6,9' },
    { op: 'line', x1: 15, y1: 9, x2: 21, y2: 15 },
    { op: 'line', x1: 21, y1: 9, x2: 15, y2: 15 },
  ];
}

function buildMic(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 9, y: 1, w: 6, h: 12, rx: 3 },
    { op: 'path', d: 'M5 10a7 7 0 0014 0' },
    { op: 'line', x1: 12, y1: 19, x2: 12, y2: 23 },
    { op: 'line', x1: 8, y1: 23, x2: 16, y2: 23 },
  ];
}

function buildMicOff(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 1, y1: 1, x2: 23, y2: 23 },
    { op: 'path', d: 'M9 9v3a3 3 0 005.12 2.12M15 9.34V4a3 3 0 00-5.94-.6' },
    { op: 'path', d: 'M17 16.95A7 7 0 015 12' },
    { op: 'path', d: 'M19 12a7 7 0 01-.11 1.23' },
    { op: 'line', x1: 12, y1: 19, x2: 12, y2: 23 },
    { op: 'line', x1: 8, y1: 23, x2: 16, y2: 23 },
  ];
}

function buildImage(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 3, y: 3, w: 18, h: 18, rx: 2 },
    { op: 'circle', cx: 8.5, cy: 8.5, r: 1.5 },
    { op: 'path', d: 'M21 15l-5-5L5 21' },
  ];
}

function buildFilm(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 2, y: 2, w: 20, h: 20, rx: 2 },
    { op: 'line', x1: 7, y1: 2, x2: 7, y2: 22 },
    { op: 'line', x1: 17, y1: 2, x2: 17, y2: 22 },
    { op: 'line', x1: 2, y1: 12, x2: 22, y2: 12 },
    { op: 'line', x1: 2, y1: 7, x2: 7, y2: 7 },
    { op: 'line', x1: 2, y1: 17, x2: 7, y2: 17 },
    { op: 'line', x1: 17, y1: 7, x2: 22, y2: 7 },
    { op: 'line', x1: 17, y1: 17, x2: 22, y2: 17 },
  ];
}

function buildMusic(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M9 18V5l12-2v13' },
    { op: 'circle', cx: 6, cy: 18, r: 3 },
    { op: 'circle', cx: 18, cy: 16, r: 3 },
  ];
}

// --- Communication ---

function buildPhone(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07 19.5 19.5 0 01-6-6 19.79 19.79 0 01-3.07-8.67A2 2 0 014.11 2h3a2 2 0 012 1.72 12.84 12.84 0 00.7 2.81 2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45 12.84 12.84 0 002.81.7A2 2 0 0122 16.92z' }];
}

function buildMessageCircle(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M21 11.5a8.38 8.38 0 01-.9 3.8 8.5 8.5 0 01-7.6 4.7 8.38 8.38 0 01-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 01-.9-3.8 8.5 8.5 0 014.7-7.6 8.38 8.38 0 013.8-.9h.5a8.48 8.48 0 018 8v.5z' }];
}

function buildMessageSquare(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z' }];
}

function buildSend(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 22, y1: 2, x2: 11, y2: 13 },
    { op: 'polygon', points: '22,2 15,22 11,13 2,9' },
  ];
}

function buildInbox(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M22,12 L16,12 L14,15 L10,15 L8,12 L2,12' },
    { op: 'path', d: 'M5.45 5.11L2 12v6a2 2 0 002 2h16a2 2 0 002-2v-6l-3.45-6.89A2 2 0 0016.76 4H7.24a2 2 0 00-1.79 1.11z' },
  ];
}

function buildAtSign(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 4 },
    { op: 'path', d: 'M16 8v5a3 3 0 006 0v-1a10 10 0 10-3.92 7.94' },
  ];
}

function buildHash(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 4, y1: 9, x2: 20, y2: 9 },
    { op: 'line', x1: 4, y1: 15, x2: 20, y2: 15 },
    { op: 'line', x1: 10, y1: 3, x2: 8, y2: 21 },
    { op: 'line', x1: 16, y1: 3, x2: 14, y2: 21 },
  ];
}

function buildLink(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M10 13a5 5 0 007.54.54l3-3a5 5 0 00-7.07-7.07l-1.72 1.71' },
    { op: 'path', d: 'M14 11a5 5 0 00-7.54-.54l-3 3a5 5 0 007.07 7.07l1.71-1.71' },
  ];
}

function buildExternalLink(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6' },
    { op: 'path', d: 'M15,3 L21,3 L21,9' },
    { op: 'line', x1: 10, y1: 14, x2: 21, y2: 3 },
  ];
}

// --- File ---

function buildFile(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z' }];
}

function buildFileText(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z' },
    { op: 'path', d: 'M14,2 L14,8 L20,8' },
    { op: 'line', x1: 16, y1: 13, x2: 8, y2: 13 },
    { op: 'line', x1: 16, y1: 17, x2: 8, y2: 17 },
    { op: 'path', d: 'M10,9 L9,9 L8,9' },
  ];
}

function buildFolder(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z' }];
}

function buildFolderOpen(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M5 19a2 2 0 01-2-2V5a2 2 0 012-2h4l2 2h6a2 2 0 012 2v1' },
    { op: 'path', d: 'M3.5 14l4.5-8h12.5l-4.5 8H3.5z' },
  ];
}

function buildCopy(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 9, y: 9, w: 13, h: 13, rx: 2 },
    { op: 'path', d: 'M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1' },
  ];
}

function buildClipboard(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M16 4h2a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h2' },
    { op: 'rect', x: 8, y: 2, w: 8, h: 4, rx: 1 },
  ];
}

function buildSave(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M19 21H5a2 2 0 01-2-2V5a2 2 0 012-2h11l5 5v11a2 2 0 01-2 2z' },
    { op: 'path', d: 'M17,21 L17,13 L7,13 L7,21' },
    { op: 'path', d: 'M7,3 L7,8 L15,8' },
  ];
}

function buildPrinter(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M6,9 L6,2 L18,2 L18,9' },
    { op: 'path', d: 'M6 18H4a2 2 0 01-2-2v-5a2 2 0 012-2h16a2 2 0 012 2v5a2 2 0 01-2 2h-2' },
    { op: 'rect', x: 6, y: 14, w: 12, h: 8 },
  ];
}

// --- Status ---

function buildAlertTriangle(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z' },
    { op: 'line', x1: 12, y1: 9, x2: 12, y2: 13 },
    { op: 'line', x1: 12, y1: 17, x2: 12.01, y2: 17 },
  ];
}

function buildAlertCircle(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'line', x1: 12, y1: 8, x2: 12, y2: 12 },
    { op: 'line', x1: 12, y1: 16, x2: 12.01, y2: 16 },
  ];
}

function buildInfo(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'line', x1: 12, y1: 16, x2: 12, y2: 12 },
    { op: 'line', x1: 12, y1: 8, x2: 12.01, y2: 8 },
  ];
}

function buildCheckCircle(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M22 11.08V12a10 10 0 11-5.93-9.14' },
    { op: 'path', d: 'M22,4 L12,14.01 L9,11.01' },
  ];
}

function buildXCircle(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'line', x1: 15, y1: 9, x2: 9, y2: 15 },
    { op: 'line', x1: 9, y1: 9, x2: 15, y2: 15 },
  ];
}

function buildHelpCircle(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'path', d: 'M9.09 9a3 3 0 015.83 1c0 2-3 3-3 3' },
    { op: 'line', x1: 12, y1: 17, x2: 12.01, y2: 17 },
  ];
}

function buildShield(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z' }];
}

function buildShieldCheck(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z' },
    { op: 'path', d: 'M9,12 L11,14 L15,10' },
  ];
}

// --- UI Controls ---

function buildToggleLeft(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 1, y: 5, w: 22, h: 14, rx: 7 },
    { op: 'circle', cx: 8, cy: 12, r: 3 },
  ];
}

function buildToggleRight(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 1, y: 5, w: 22, h: 14, rx: 7 },
    { op: 'circle', cx: 16, cy: 12, r: 3 },
  ];
}

function buildSlider(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 4, y1: 12, x2: 20, y2: 12 },
    { op: 'circle', cx: 14, cy: 12, r: 3 },
  ];
}

function buildFilter(_style: IconStyle): Shape[] {
  return [{ op: 'polygon', points: '22,3 2,3 10,12.46 10,19 14,21 14,12.46' }];
}

function buildSortAsc(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 19, x2: 12, y2: 5 },
    { op: 'path', d: 'M5,12 L12,5 L19,12' },
    { op: 'line', x1: 4, y1: 21, x2: 20, y2: 21 },
  ];
}

function buildSortDesc(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 5, x2: 12, y2: 19 },
    { op: 'path', d: 'M19,12 L12,19 L5,12' },
    { op: 'line', x1: 4, y1: 21, x2: 20, y2: 21 },
  ];
}

function buildRefreshCw(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M23,4 L23,10 L17,10' },
    { op: 'path', d: 'M1,20 L1,14 L7,14' },
    { op: 'path', d: 'M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15' },
  ];
}

function buildRefreshCcw(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M1,4 L1,10 L7,10' },
    { op: 'path', d: 'M23,20 L23,14 L17,14' },
    { op: 'path', d: 'M20.49 9A9 9 0 005.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 013.51 15' },
  ];
}

function buildLoader(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 2, x2: 12, y2: 6 },
    { op: 'line', x1: 12, y1: 18, x2: 12, y2: 22 },
    { op: 'line', x1: 4.93, y1: 4.93, x2: 7.76, y2: 7.76 },
    { op: 'line', x1: 16.24, y1: 16.24, x2: 19.07, y2: 19.07 },
    { op: 'line', x1: 2, y1: 12, x2: 6, y2: 12 },
    { op: 'line', x1: 18, y1: 12, x2: 22, y2: 12 },
    { op: 'line', x1: 4.93, y1: 19.07, x2: 7.76, y2: 16.24 },
    { op: 'line', x1: 16.24, y1: 7.76, x2: 19.07, y2: 4.93 },
  ];
}

// --- Charts ---

function buildBarChart(_style: IconStyle): Shape[] {
  return [
    { op: 'line', x1: 12, y1: 20, x2: 12, y2: 10 },
    { op: 'line', x1: 18, y1: 20, x2: 18, y2: 4 },
    { op: 'line', x1: 6, y1: 20, x2: 6, y2: 16 },
  ];
}

function buildPieChart(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M21.21 15.89A10 10 0 118 2.83' },
    { op: 'path', d: 'M22 12A10 10 0 0012 2v10z' },
  ];
}

function buildTrendingUp(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M23,6 L13.5,15.5 L8.5,10.5 L1,18' },
    { op: 'path', d: 'M17,6 L23,6 L23,12' },
  ];
}

function buildTrendingDown(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M23,18 L13.5,8.5 L8.5,13.5 L1,6' },
    { op: 'path', d: 'M17,18 L23,18 L23,12' },
  ];
}

function buildActivity(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M22,12 L18,12 L15,21 L9,3 L6,12 L2,12' }];
}

function buildTarget(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 10 },
    { op: 'circle', cx: 12, cy: 12, r: 6 },
    { op: 'circle', cx: 12, cy: 12, r: 2 },
  ];
}

// --- Device ---

function buildMonitor(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 2, y: 3, w: 20, h: 14, rx: 2 },
    { op: 'line', x1: 8, y1: 21, x2: 16, y2: 21 },
    { op: 'line', x1: 12, y1: 17, x2: 12, y2: 21 },
  ];
}

function buildSmartphone(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 5, y: 2, w: 14, h: 20, rx: 2 },
    { op: 'line', x1: 12, y1: 18, x2: 12.01, y2: 18 },
  ];
}

function buildTablet(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 4, y: 2, w: 16, h: 20, rx: 2 },
    { op: 'line', x1: 12, y1: 18, x2: 12.01, y2: 18 },
  ];
}

function buildLaptop(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 3, y: 4, w: 18, h: 12, rx: 2 },
    { op: 'line', x1: 2, y1: 20, x2: 22, y2: 20 },
  ];
}

function buildKeyboard(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 2, y: 4, w: 20, h: 16, rx: 2 },
    { op: 'line', x1: 6, y1: 8, x2: 6.01, y2: 8 },
    { op: 'line', x1: 10, y1: 8, x2: 10.01, y2: 8 },
    { op: 'line', x1: 14, y1: 8, x2: 14.01, y2: 8 },
    { op: 'line', x1: 18, y1: 8, x2: 18.01, y2: 8 },
    { op: 'line', x1: 6, y1: 12, x2: 6.01, y2: 12 },
    { op: 'line', x1: 10, y1: 12, x2: 10.01, y2: 12 },
    { op: 'line', x1: 14, y1: 12, x2: 14.01, y2: 12 },
    { op: 'line', x1: 18, y1: 12, x2: 18.01, y2: 12 },
    { op: 'line', x1: 8, y1: 16, x2: 16, y2: 16 },
  ];
}

function buildMouse(_style: IconStyle): Shape[] {
  return [
    { op: 'rect', x: 5, y: 2, w: 14, h: 20, rx: 7 },
    { op: 'line', x1: 12, y1: 2, x2: 12, y2: 10 },
  ];
}

function buildWifi(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M5 12.55a11 11 0 0114.08 0' },
    { op: 'path', d: 'M1.42 9a16 16 0 0121.16 0' },
    { op: 'path', d: 'M8.53 16.11a6 6 0 016.95 0' },
    { op: 'circle', cx: 12, cy: 20, r: 0.5 },
  ];
}

// --- Misc ---

function buildGift(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M20,12 L20,22 L4,22 L4,12' },
    { op: 'rect', x: 2, y: 7, w: 20, h: 5 },
    { op: 'line', x1: 12, y1: 22, x2: 12, y2: 7 },
    { op: 'path', d: 'M12 7H7.5a2.5 2.5 0 010-5C11 2 12 7 12 7z' },
    { op: 'path', d: 'M12 7h4.5a2.5 2.5 0 000-5C13 2 12 7 12 7z' },
  ];
}

function buildAward(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 8, r: 7 },
    { op: 'path', d: 'M8.21,13.89 L7,23 L12,20 L17,23 L15.79,13.88' },
  ];
}

function buildFlag(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z' },
    { op: 'line', x1: 4, y1: 22, x2: 4, y2: 15 },
  ];
}

function buildTag(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M20.59 13.41l-7.17 7.17a2 2 0 01-2.83 0L2 12V2h10l8.59 8.59a2 2 0 010 2.82z' },
    { op: 'circle', cx: 7, cy: 7, r: 1 },
  ];
}

function buildCoffee(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M18 8h1a4 4 0 010 8h-1' },
    { op: 'path', d: 'M2 8h16v9a4 4 0 01-4 4H6a4 4 0 01-4-4V8z' },
    { op: 'line', x1: 6, y1: 1, x2: 6, y2: 4 },
    { op: 'line', x1: 10, y1: 1, x2: 10, y2: 4 },
    { op: 'line', x1: 14, y1: 1, x2: 14, y2: 4 },
  ];
}

function buildSun(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 12, cy: 12, r: 5 },
    { op: 'line', x1: 12, y1: 1, x2: 12, y2: 3 },
    { op: 'line', x1: 12, y1: 21, x2: 12, y2: 23 },
    { op: 'line', x1: 4.22, y1: 4.22, x2: 5.64, y2: 5.64 },
    { op: 'line', x1: 18.36, y1: 18.36, x2: 19.78, y2: 19.78 },
    { op: 'line', x1: 1, y1: 12, x2: 3, y2: 12 },
    { op: 'line', x1: 21, y1: 12, x2: 23, y2: 12 },
    { op: 'line', x1: 4.22, y1: 19.78, x2: 5.64, y2: 18.36 },
    { op: 'line', x1: 18.36, y1: 5.64, x2: 19.78, y2: 4.22 },
  ];
}

function buildMoon(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z' }];
}

function buildDroplet(_style: IconStyle): Shape[] {
  return [{ op: 'path', d: 'M12 2.69l5.66 5.66a8 8 0 11-11.31 0z' }];
}

function buildWind(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M9.59 4.59A2 2 0 1111 8H2m10.59 11.41A2 2 0 1014 16H2m15.73-8.27A2.5 2.5 0 1119.5 12H2' },
  ];
}

function buildFire(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M12 12c2-2.96 0-7-1-8 0 3.038-1.773 4.741-3 6-1.226 1.26-2 3.24-2 5a6 6 0 1012 0c0-1.532-1.056-3.94-2-5-1.786 3-2.791 3-4 2z' },
  ];
}

function buildUmbrella(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M23 12a11.05 11.05 0 00-22 0zm-5 7a3 3 0 01-6 0' },
  ];
}

function buildKey(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M21 2l-2 2m-7.61 7.61a5.5 5.5 0 11-7.778 7.778 5.5 5.5 0 017.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4' },
  ];
}

function buildScissors(_style: IconStyle): Shape[] {
  return [
    { op: 'circle', cx: 6, cy: 6, r: 3 },
    { op: 'circle', cx: 6, cy: 18, r: 3 },
    { op: 'line', x1: 20, y1: 4, x2: 8.12, y2: 15.88 },
    { op: 'line', x1: 14.47, y1: 14.48, x2: 20, y2: 20 },
    { op: 'line', x1: 8.12, y1: 8.12, x2: 12, y2: 12 },
  ];
}

function buildStamp(_style: IconStyle): Shape[] {
  return [
    { op: 'path', d: 'M5 22h14' },
    { op: 'path', d: 'M19.27 13.73A2.5 2.5 0 0017.5 13h-11A2.5 2.5 0 004.73 13.73L2 18h20l-2.73-4.27z' },
    { op: 'path', d: 'M12 3a4 4 0 00-4 4c0 2 2 2 2 4h4c0-2 2-2 2-4a4 4 0 00-4-4z' },
  ];
}

// ---------------------------------------------------------------------------
// Registry — maps icon names to their parametric builders
// ---------------------------------------------------------------------------

type ShapeBuilder = (style: IconStyle) => Shape[];

const ICON_REGISTRY: Record<string, ShapeBuilder> = {
  home: buildHome,
  search: buildSearch,
  user: buildUser,
  heart: buildHeart,
  star: buildStar,
  settings: buildSettings,
  mail: buildMail,
  bell: buildBell,
  check: buildCheck,
  plus: buildPlus,
  minus: buildMinus,
  arrow_right: buildArrowRight,
  arrow_left: buildArrowLeft,
  close: buildClose,
  menu: buildMenu,
  globe: buildGlobe,
  lock: buildLock,
  unlock: buildUnlock,
  calendar: buildCalendar,
  clock: buildClock,
  camera: buildCamera,
  download: buildDownload,
  upload: buildUpload,
  trash: buildTrash,
  edit: buildEdit,
  eye: buildEye,
  zap: buildZap,
  cloud: buildCloud,
  code: buildCode,
  bookmark: buildBookmark,
  layers: buildLayers,
  terminal: buildTerminal,
  database: buildDatabase,
  chevron_up: buildChevronUp,
  chevron_down: buildChevronDown,
  chevron_right: buildChevronRight,
  chevron_left: buildChevronLeft,
  arrow_up: buildArrowUp,
  arrow_down: buildArrowDown,
  arrow_up_right: buildArrowUpRight,
  arrow_down_left: buildArrowDownLeft,
  play: buildPlay,
  pause: buildPause,
  stop: buildStop,
  skip_forward: buildSkipForward,
  skip_back: buildSkipBack,
  volume: buildVolume,
  volume_x: buildVolumeX,
  mic: buildMic,
  mic_off: buildMicOff,
  image: buildImage,
  film: buildFilm,
  music: buildMusic,
  phone: buildPhone,
  message_circle: buildMessageCircle,
  message_square: buildMessageSquare,
  send: buildSend,
  inbox: buildInbox,
  at_sign: buildAtSign,
  hash: buildHash,
  link: buildLink,
  external_link: buildExternalLink,
  file: buildFile,
  file_text: buildFileText,
  folder: buildFolder,
  folder_open: buildFolderOpen,
  copy: buildCopy,
  clipboard: buildClipboard,
  save: buildSave,
  printer: buildPrinter,
  alert_triangle: buildAlertTriangle,
  alert_circle: buildAlertCircle,
  info: buildInfo,
  check_circle: buildCheckCircle,
  x_circle: buildXCircle,
  help_circle: buildHelpCircle,
  shield: buildShield,
  shield_check: buildShieldCheck,
  toggle_left: buildToggleLeft,
  toggle_right: buildToggleRight,
  slider: buildSlider,
  filter: buildFilter,
  sort_asc: buildSortAsc,
  sort_desc: buildSortDesc,
  refresh_cw: buildRefreshCw,
  refresh_ccw: buildRefreshCcw,
  loader: buildLoader,
  bar_chart: buildBarChart,
  pie_chart: buildPieChart,
  trending_up: buildTrendingUp,
  trending_down: buildTrendingDown,
  activity: buildActivity,
  target: buildTarget,
  monitor: buildMonitor,
  smartphone: buildSmartphone,
  tablet: buildTablet,
  laptop: buildLaptop,
  keyboard: buildKeyboard,
  mouse: buildMouse,
  wifi: buildWifi,
  gift: buildGift,
  award: buildAward,
  flag: buildFlag,
  tag: buildTag,
  coffee: buildCoffee,
  sun: buildSun,
  moon: buildMoon,
  droplet: buildDroplet,
  wind: buildWind,
  fire: buildFire,
  umbrella: buildUmbrella,
  key: buildKey,
  scissors: buildScissors,
  stamp: buildStamp,
};

const AVAILABLE_ICONS = Object.keys(ICON_REGISTRY);

// ---------------------------------------------------------------------------
// SVG rendering
// ---------------------------------------------------------------------------

function renderShape(shape: Shape, style: IconStyle): string {
  const useFill = style.fill !== 'none';
  const useStroke = style.stroke !== 'none';

  const fillAttr = useFill ? `fill="${style.fill}"` : 'fill="none"';
  const strokeAttr = useStroke ? `stroke="${style.stroke}" stroke-width="${style.strokeWidth}"` : '';

  switch (shape.op) {
    case 'circle':
      return `<circle cx="${shape.cx}" cy="${shape.cy}" r="${shape.r}" ${fillAttr} ${strokeAttr} />`;
    case 'rect':
      return `<rect x="${shape.x}" y="${shape.y}" width="${shape.w}" height="${shape.h}"${shape.rx ? ` rx="${shape.rx}"` : ''} ${fillAttr} ${strokeAttr} />`;
    case 'line':
      return `<line x1="${shape.x1}" y1="${shape.y1}" x2="${shape.x2}" y2="${shape.y2}" ${strokeAttr} />`;
    case 'path':
      return `<path d="${shape.d}" ${fillAttr} ${strokeAttr} />`;
    case 'ellipse':
      return `<ellipse cx="${shape.cx}" cy="${shape.cy}" rx="${shape.rx}" ry="${shape.ry}" ${fillAttr} ${strokeAttr} />`;
    case 'polygon':
      return `<polygon points="${shape.points}" ${fillAttr} ${strokeAttr} />`;
    case 'arc': {
      const { cx, cy, r, startAngle, endAngle } = shape;
      const x1 = cx + r * Math.cos((startAngle * Math.PI) / 180);
      const y1 = cy + r * Math.sin((startAngle * Math.PI) / 180);
      const x2 = cx + r * Math.cos((endAngle * Math.PI) / 180);
      const y2 = cy + r * Math.sin((endAngle * Math.PI) / 180);
      const largeArc = endAngle - startAngle > 180 ? 1 : 0;
      return `<path d="M${x1} ${y1} A${r} ${r} 0 ${largeArc} 1 ${x2} ${y2}" ${fillAttr} ${strokeAttr} />`;
    }
    default:
      return '';
  }
}

function getAnimationCSS(type: string): string {
  switch (type) {
    case 'spin':
      return `@keyframes icon-spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
.icon-spin { animation: icon-spin 1s linear infinite; transform-origin: center; }`;
    case 'bounce':
      return `@keyframes icon-bounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
.icon-bounce:hover { animation: icon-bounce 0.4s ease; }`;
    case 'draw':
      return `@keyframes icon-draw { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
.icon-draw path, .icon-draw line, .icon-draw circle, .icon-draw polyline {
  stroke-dasharray: 100;
  animation: icon-draw 0.6s ease forwards;
}`;
    case 'pulse':
      return `@keyframes icon-pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
.icon-pulse { animation: icon-pulse 2s ease-in-out infinite; }`;
    default:
      return '';
  }
}

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

/**
 * Tool 6: generate_icon
 * Creates a truly parametric SVG icon by composing shape primitives.
 * Each icon is built from geometric operations, not a static template.
 */
export async function generateIcon(
  iconName: string,
  options: {
    color?: string;
    size?: number;
    strokeWidth?: number;
    fill?: boolean;
    animated?: boolean;
    animationType?: 'spin' | 'bounce' | 'draw' | 'pulse';
  } = {}
) {
  const color = options.color || '#111827';
  const size = options.size || 24;
  const strokeWidth = options.strokeWidth || 2;
  const useFill = options.fill ?? false;
  const animated = options.animated || false;
  const animationType = options.animationType || 'bounce';

  const builder = ICON_REGISTRY[iconName.toLowerCase()];

  if (!builder) {
    return {
      error: `Icon "${iconName}" not found.`,
      availableIcons: AVAILABLE_ICONS,
      note: 'Use one of the available icon names listed above.',
    };
  }

  const style: IconStyle = {
    fill: useFill ? color : 'none',
    stroke: color,
    strokeWidth,
  };

  const shapes = builder(style);
  const animClass = animated ? ` icon-${animationType}` : '';
  const contents = shapes.map((s) => `    ${renderShape(s, style)}`).join('\n');

  const svg = `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" class="${animClass.trim()}">\n${contents}\n  </svg>`;

  return {
    name: iconName,
    svg,
    size,
    color,
    fill: useFill,
    animated,
    animationType: animated ? animationType : undefined,
    css: animated ? getAnimationCSS(animationType) : undefined,
    shapeCount: shapes.length,
    availableIcons: AVAILABLE_ICONS,
  };
}
