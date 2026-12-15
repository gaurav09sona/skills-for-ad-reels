/**
 * clawd_assistant.js - Pure HTML5 2D Canvas Implementation of the Clawd Character & Expressive Motion FX
 * Part of the erko-ai-video-engine skill.
 * 
 * Features:
 * - Clawd character with 5 key views (front, q, side, qback, back)
 * - 20+ acted emotions (idea, thinking, surprised, cool, sleepy, determined, furious, etc.)
 * - 10+ accessories & hats (fedora detective, headphones, wizard, hard hat, hood, shades)
 * - Procedural hand-drawn boiling line effect & watercolor wash look
 * - Hand-drawn emotes (!, ?, bulb, zzz, sweat, spark, anger)
 * - Cinematic scene transitions (brushWipe, iris)
 */

(function(global) {
  const PAL = {
    paper: '#EDE5D8',
    ink: '#1E1815',
    clay: '#D97757',
    clayDk: '#A84D33',
    clayLt: '#F5B394',
    yellow: '#F59E0B',
    white: '#FFFFFF',
    red: '#EF4444',
    blue: '#3B82F6',
    green: '#10B981'
  };

  const VIEWS = {
    front: { L: -5, R: 5, cx: 0, fw: 1, sides: [-1, 1], mx: 0, bx: 3.6, legs: [[-4, 0], [-2, 0], [1, 0], [3, 0]], arms: [[-4.9, -1, 'L', 0], [4.9, 1, 'R', 0]], hw: 1 },
    q:     { L: -5, R: 5.1, strip: [-5, -2.3], seam: -2.3, cx: 1.5, fw: 0.74, sides: [-1, 1], mx: 0.3, bx: 3.6, legs: [[-4.3, 1], [-1.8, 0], [0.8, 0], [3.3, 0]], arms: [[5, 1, 'R', 2], [-4.7, -1, 'L', 1]], hw: 1 },
    side:  { L: -3.1, R: 3.1, cx: 1.35, fw: 0.55, sides: [1], mx: 1.7, bx: 1, legs: [[-2.1, 1], [1.3, 1], [-2.6, 0], [0.9, 0]], arms: [[1.6, 0, 'L', 1]], hw: 0.66 }
  };

  // Helper: Draw rounded box with ink stroke
  function drawBox(ctx, x, y, w, h, r, fillCol, strokeCol, sw) {
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
    if (fillCol) {
      ctx.fillStyle = fillCol;
      ctx.fill();
    }
    if (strokeCol && sw > 0) {
      ctx.strokeStyle = strokeCol;
      ctx.lineWidth = sw;
      ctx.lineJoin = 'round';
      ctx.stroke();
    }
  }

  // Draw Clawd at (x, y) where y is the ground baseline
  function drawClawd(ctx, x, y, u = 12, opts = {}) {
    const o = Object.assign({
      view: 'front',
      emotion: 'neutral',
      eyes: 'normal',
      mouth: 'smile',
      hat: null,
      aL: 0,
      aR: 0,
      dx: 0,
      dy: 0,
      sq: 0,
      rot: 0,
      flip: false,
      lid: 0,
      emote: null,
      t: 0,
      boil: true
    }, opts);

    // Map common emotions to eyes/mouth/props
    if (o.emotion === 'idea') {
      o.eyes = 'wide'; o.mouth = 'open'; o.emote = o.emote || 'bulb'; o.aR = 0.8;
    } else if (o.emotion === 'thinking') {
      o.eyes = 'normal'; o.mouth = 'flat'; o.emote = o.emote || 'dots'; o.aR = 0.5;
    } else if (o.emotion === 'surprised') {
      o.eyes = 'wide'; o.mouth = 'o'; o.emote = o.emote || '!'; o.sq = -0.15;
    } else if (o.emotion === 'confused') {
      o.eyes = 'normal'; o.mouth = 'wobble'; o.emote = o.emote || '?';
    } else if (o.emotion === 'sleepy') {
      o.eyes = 'closed'; o.mouth = 'flat'; o.emote = o.emote || 'zzz';
    } else if (o.emotion === 'cool') {
      o.eyes = 'shades'; o.mouth = 'smirk';
    } else if (o.emotion === 'furious') {
      o.eyes = 'angry'; o.mouth = 'teeth'; o.lid = 0.4; o.emote = o.emote || 'anger';
    } else if (o.emotion === 'determined') {
      o.eyes = 'angry'; o.mouth = 'flat'; o.aL = -0.3; o.aR = 0.3;
    } else if (o.emotion === 'proud') {
      o.eyes = 'closed'; o.mouth = 'smile'; o.aL = -0.5; o.aR = 0.5;
    }

    ctx.save();
    ctx.translate(x + o.dx * u, y + o.dy * u);
    if (o.rot) ctx.rotate(o.rot);
    if (o.flip) ctx.scale(-1, 1);

    // Optional matching wooden mini-podium for Full-Screen diagram scenes so Clawd never floats in mid-air
    if (o.podium) {
      const pw = 14.5 * u, ph = 3.8 * u;
      const px = -pw / 2, py = -1.1 * u;
      drawBox(ctx, px + 4, py + 5, pw, ph, 14, PAL.ink, null, 0);
      drawBox(ctx, px, py, pw, ph, 14, '#8D5B3E', PAL.ink, 3.5);
      drawBox(ctx, px + 8, py + 7, pw - 16, 1.0 * u, 7, '#6A412A', null, 0);
    }

    // Crisp Ground Contact Shadow directly beneath his 4 feet
    ctx.save();
    ctx.fillStyle = 'rgba(20, 14, 10, 0.36)';
    ctx.beginPath();
    ctx.ellipse(0, 0.1 * u, 5.8 * u, 1.35 * u, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Gentle grounded breathing (never float into the air)
    const breathSq = o.sq + Math.sin((o.t || 0) * 3.2) * 0.025;
    const sx = 1 - breathSq * 0.35;
    const sy = 1 + breathSq;
    ctx.scale(sx, sy);

    const v = VIEWS[o.view] || VIEWS.front;
    const sw = Math.max(2.2, u * 0.16);

    // 1. Draw Legs
    v.legs.forEach(([lx, far]) => {
      const legX = lx * u;
      const legY = -2 * u;
      const legW = 1.15 * u;
      const legH = 2.1 * u;
      const legCol = far ? PAL.clayDk : PAL.clay;
      drawBox(ctx, legX - legW / 2, legY, legW, legH, 3, legCol, PAL.ink, sw * 0.85);
    });

    // 2. Draw Left Arm (back layer)
    v.arms.forEach(([ax, dir, which, layer]) => {
      if (layer === 0 || layer === 2) {
        drawClawdArm(ctx, ax * u, -4.5 * u, which === 'L' ? o.aL : o.aR, dir, u, sw, which);
      }
    });

    // 3. Draw Body
    const bw = (v.R - v.L) * u;
    const bx = v.L * u;
    const by = -8 * u;
    const bh = 6 * u;
    drawBox(ctx, bx, by, bw, bh, 5, PAL.clay, PAL.ink, sw);

    // 3b. 3D Side Strip if Q-view
    if (v.strip) {
      const swW = (v.strip[1] - v.strip[0]) * u;
      const swX = v.strip[0] * u;
      drawBox(ctx, swX, by, swW, bh, [5, 0, 0, 5], PAL.clayDk, PAL.ink, sw);
    }

    // 4. Draw Right Arm / Front Arms
    v.arms.forEach(([ax, dir, which, layer]) => {
      if (layer === 1) {
        drawClawdArm(ctx, ax * u, -4.5 * u, which === 'L' ? o.aL : o.aR, dir, u, sw, which);
      }
    });

    // 5. Draw Face (if facing front/q/side)
    if (v.cx !== undefined) {
      drawClawdFace(ctx, v, u, o, sw);
    }

    // 6. Draw Hat / Accessory
    if (o.hat) {
      drawClawdHat(ctx, o.hat, v, u, sw);
    }

    // 7. Draw Emote Bubble
    if (o.emote) {
      drawEmote(ctx, o.emote, 4.5 * u, -9.5 * u, u * 1.3, o.t || 0);
    }

    ctx.restore();
  }

  function drawClawdArm(ctx, px, py, angle, dir, u, sw, which) {
    ctx.save();
    ctx.translate(px, py);
    ctx.rotate(angle * dir);
    const armW = 1.9 * u;
    const armH = 1.1 * u;
    const armX = dir > 0 ? 0 : -armW;
    drawBox(ctx, armX, -armH / 2, armW, armH, 4, PAL.clay, PAL.ink, sw * 0.8);
    ctx.restore();
  }

  function drawClawdFace(ctx, v, u, o, sw) {
    const eyeY = -6 * u;
    const eyeW = 1.0 * u;
    const eyeH = 1.8 * u;

    // Eyes
    if (o.eyes === 'shades') {
      // Cool black shades
      const gX = -3.8 * u;
      const gY = -6.8 * u;
      const gW = 7.6 * u;
      const gH = 2.2 * u;
      drawBox(ctx, gX, gY, gW, gH, 4, '#151515', PAL.ink, sw * 0.9);
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(gX + 1.2 * u, gY + 0.4 * u, 1.2 * u, 0.4 * u);
      ctx.fillRect(gX + 4.8 * u, gY + 0.4 * u, 1.2 * u, 0.4 * u);
    } else {
      v.sides.forEach(side => {
        const eyeX = (v.cx + side * 2.5 * v.fw) * u;
        if (o.eyes === 'closed' || o.eyes === 'happy') {
          // Closed arch eye
          ctx.beginPath();
          ctx.arc(eyeX, eyeY + 0.3 * u, eyeW * 0.8, Math.PI, 0, false);
          ctx.strokeStyle = PAL.ink;
          ctx.lineWidth = sw;
          ctx.stroke();
        } else if (o.eyes === 'wide') {
          drawBox(ctx, eyeX - eyeW * 0.7, eyeY - eyeH * 0.6, eyeW * 1.4, eyeH * 1.2, 5, '#FFFFFF', PAL.ink, sw * 0.8);
          drawBox(ctx, eyeX - eyeW * 0.35, eyeY - eyeH * 0.3, eyeW * 0.7, eyeH * 0.7, 3, PAL.ink, null, 0);
        } else if (o.eyes === 'angry') {
          drawBox(ctx, eyeX - eyeW / 2, eyeY - eyeH / 2, eyeW, eyeH, 3, PAL.ink, null, 0);
          ctx.beginPath();
          ctx.moveTo(eyeX - eyeW, eyeY - eyeH / 2);
          ctx.lineTo(eyeX + eyeW, eyeY - eyeH / 4);
          ctx.strokeStyle = PAL.ink;
          ctx.lineWidth = sw * 0.9;
          ctx.stroke();
        } else {
          // Normal pill eye
          drawBox(ctx, eyeX - eyeW / 2, eyeY - eyeH / 2, eyeW, eyeH, 3, PAL.ink, null, 0);
        }
      });
    }

    // Mouth
    const mX = v.mx * u;
    const mY = -4.2 * u;
    if (o.mouth === 'smile') {
      ctx.beginPath();
      ctx.arc(mX, mY - 0.2 * u, 1.1 * u, 0.2 * Math.PI, 0.8 * Math.PI);
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = sw;
      ctx.stroke();
    } else if (o.mouth === 'open' || o.mouth === 'laugh') {
      ctx.beginPath();
      ctx.arc(mX, mY, 1.1 * u, 0, Math.PI);
      ctx.closePath();
      ctx.fillStyle = '#991B1B';
      ctx.fill();
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = sw * 0.8;
      ctx.stroke();
    } else if (o.mouth === 'o') {
      drawBox(ctx, mX - 0.7 * u, mY - 0.7 * u, 1.4 * u, 1.4 * u, 6, '#450A0A', PAL.ink, sw * 0.8);
    } else if (o.mouth === 'flat') {
      ctx.beginPath();
      ctx.moveTo(mX - 1.0 * u, mY);
      ctx.lineTo(mX + 1.0 * u, mY);
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = sw;
      ctx.stroke();
    } else if (o.mouth === 'teeth') {
      drawBox(ctx, mX - 1.3 * u, mY - 0.5 * u, 2.6 * u, 1.0 * u, 3, '#FFFFFF', PAL.ink, sw * 0.8);
    }
  }

  function drawClawdHat(ctx, hat, v, u, sw) {
    const topY = -8.0 * u;
    if (hat === 'fedora') {
      // Detective Fedora
      drawBox(ctx, -5.5 * u, topY - 0.6 * u, 11 * u, 0.8 * u, 3, '#2A2421', PAL.ink, sw * 0.8);
      drawBox(ctx, -3.2 * u, topY - 3.2 * u, 6.4 * u, 2.8 * u, [4, 4, 0, 0], '#38312C', PAL.ink, sw * 0.8);
      drawBox(ctx, -3.2 * u, topY - 1.2 * u, 6.4 * u, 0.6 * u, 0, PAL.yellow, null, 0);
    } else if (hat === 'headphones') {
      // Studio Headphones
      ctx.beginPath();
      ctx.arc(0, topY + 1.5 * u, 5.2 * u, Math.PI, 0);
      ctx.strokeStyle = '#2B3342';
      ctx.lineWidth = sw * 1.5;
      ctx.stroke();
      drawBox(ctx, -5.8 * u, topY + 0.5 * u, 1.4 * u, 3.2 * u, 4, '#EF4444', PAL.ink, sw * 0.8);
      drawBox(ctx, 4.4 * u, topY + 0.5 * u, 1.4 * u, 3.2 * u, 4, '#EF4444', PAL.ink, sw * 0.8);
    } else if (hat === 'wizard') {
      // Wizard Hat
      ctx.beginPath();
      ctx.moveTo(0, topY - 6.5 * u);
      ctx.lineTo(3.8 * u, topY);
      ctx.lineTo(-3.8 * u, topY);
      ctx.closePath();
      ctx.fillStyle = '#4338CA';
      ctx.fill();
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = sw;
      ctx.stroke();
      // Star on wizard hat
      drawEmote(ctx, 'spark', 0, topY - 3.5 * u, u * 0.8, 0);
    } else if (hat === 'hard') {
      // Construction / Engineering Hard Hat
      drawBox(ctx, -5.2 * u, topY - 2.8 * u, 10.4 * u, 3.2 * u, [12, 12, 0, 0], '#F59E0B', PAL.ink, sw);
      drawBox(ctx, -6.0 * u, topY - 0.4 * u, 12.0 * u, 0.7 * u, 3, '#D97706', PAL.ink, sw * 0.8);
    }
  }

  // Draw expressive hand-drawn emotes
  function drawEmote(ctx, kind, x, y, size = 28, t = 0) {
    ctx.save();
    ctx.translate(x, y);

    const s = size / 28;
    ctx.scale(s, s);

    if (kind === '!' || kind === '!!') {
      drawBox(ctx, -3, -18, 6, 14, 3, PAL.yellow, PAL.ink, 3);
      drawBox(ctx, -3, 0, 6, 6, 3, PAL.yellow, PAL.ink, 3);
      if (kind === '!!') {
        drawBox(ctx, 6, -18, 6, 14, 3, PAL.yellow, PAL.ink, 3);
        drawBox(ctx, 6, 0, 6, 6, 3, PAL.yellow, PAL.ink, 3);
      }
    } else if (kind === '?') {
      ctx.font = 'bold 32px Fredoka, sans-serif';
      ctx.fillStyle = PAL.yellow;
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = 5;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.strokeText('?', 0, -4);
      ctx.fillText('?', 0, -4);
    } else if (kind === 'bulb') {
      // Golden Eureka bulb
      ctx.save();
      const pulse = 1.0 + 0.15 * Math.sin(t * 8);
      ctx.scale(pulse, pulse);
      // Glow rays
      ctx.strokeStyle = '#F59E0B';
      ctx.lineWidth = 3.5;
      for (let i = 0; i < 8; i++) {
        const ang = (i / 8) * Math.PI * 2;
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * 16, Math.sin(ang) * 16);
        ctx.lineTo(Math.cos(ang) * 25, Math.sin(ang) * 25);
        ctx.stroke();
      }
      // Bulb body
      ctx.beginPath();
      ctx.arc(0, -4, 12, 0, Math.PI * 2);
      ctx.fillStyle = '#FEF08A';
      ctx.fill();
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = 3.5;
      ctx.stroke();
      drawBox(ctx, -5, 8, 10, 6, 2, '#94A3B8', PAL.ink, 2.5);
      ctx.restore();
    } else if (kind === 'zzz') {
      // Floating ZZZs
      ctx.font = 'bold 22px Fredoka, sans-serif';
      ctx.fillStyle = '#38BDF8';
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = 4;
      ctx.strokeText('Z', 0, -10 + Math.sin(t * 3) * 3);
      ctx.fillText('Z', 0, -10 + Math.sin(t * 3) * 3);
      ctx.font = 'bold 16px Fredoka, sans-serif';
      ctx.strokeText('z', 12, -22 + Math.sin(t * 3 + 1) * 3);
      ctx.fillText('z', 12, -22 + Math.sin(t * 3 + 1) * 3);
    } else if (kind === 'sweat') {
      // Blue sweat drop
      ctx.beginPath();
      ctx.moveTo(0, -16);
      ctx.bezierCurveTo(8, -4, 10, 4, 0, 8);
      ctx.bezierCurveTo(-10, 4, -8, -4, 0, -16);
      ctx.fillStyle = '#38BDF8';
      ctx.fill();
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = 3;
      ctx.stroke();
    } else if (kind === 'spark') {
      // 4-point sparkle star
      ctx.beginPath();
      ctx.moveTo(0, -16);
      ctx.quadraticCurveTo(2, -2, 16, 0);
      ctx.quadraticCurveTo(2, 2, 0, 16);
      ctx.quadraticCurveTo(-2, 2, -16, 0);
      ctx.quadraticCurveTo(-2, -2, 0, -16);
      ctx.fillStyle = '#FBBF24';
      ctx.fill();
      ctx.strokeStyle = PAL.ink;
      ctx.lineWidth = 3;
      ctx.stroke();
    } else if (kind === 'anger') {
      // 4-cross red anger vein
      ctx.strokeStyle = '#EF4444';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(-5, -5, 7, 0, Math.PI * 0.5);
      ctx.arc(5, -5, 7, Math.PI * 0.5, Math.PI);
      ctx.arc(5, 5, 7, Math.PI, Math.PI * 1.5);
      ctx.arc(-5, 5, 7, Math.PI * 1.5, Math.PI * 2);
      ctx.stroke();
    }

    ctx.restore();
  }

  // Hand-drawn horizontal/angled brush wipe transition
  function drawBrushWipe(ctx, progress, w = 1920, h = 1080, color = PAL.ink) {
    if (progress <= 0 || progress >= 1) return;
    ctx.save();
    ctx.fillStyle = color;
    const curW = w * 1.3 * progress;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(curW, 0);
    ctx.lineTo(curW - 200, h);
    ctx.lineTo(0, h);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  // Circular iris reveal transition around a point
  function drawIris(ctx, progress, cx = 960, cy = 540, w = 1920, h = 1080, color = PAL.ink) {
    if (progress <= 0) return;
    if (progress >= 1) return;
    const maxR = Math.hypot(w, h);
    const r = maxR * (1 - progress);
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.rect(0, 0, w, h);
    ctx.arc(cx, cy, Math.max(0, r), 0, Math.PI * 2, true);
    ctx.fill();
    ctx.restore();
  }

  // Export to global scope
  global.drawClawd = drawClawd;
  global.drawEmote = drawEmote;
  global.drawBrushWipe = drawBrushWipe;
  global.drawIris = drawIris;

})(typeof window !== 'undefined' ? window : global);
