/** Flat, opaque face art composited into the GLB face surface. Do not place floating eyes. */
import * as THREE from 'three';

export function bindV5Identity(root, { skinTone, atlas, metadata }) {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d', { alpha: false });
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.flipY = false; // GLTFLoader leaves glTF UV origin at the top.
  const owned = [];
  let head;
  let actorId;
  root.traverse((node) => {
    if (node.userData?.identity_id) actorId = node.userData.identity_id;
  });
  if (actorId && metadata.identity !== actorId) {
    texture.dispose();
    throw new Error('Atlas identity does not match GLB actor: ' + actorId);
  }
  root.traverse((node) => {
    if (/^Head[ _.-]*pivot/i.test(node.name)) head = node;
    if (!node.isMesh) return;
    const replace = (material) => {
      if (!material?.name.startsWith('V5 Face Surface')) return material;
      const local = material.clone();
      local.color.set('#ffffff');
      local.map = texture;
      local.needsUpdate = true;
      owned.push(local);
      return local;
    };
    node.material = Array.isArray(node.material) ? node.material.map(replace) : replace(node.material);
  });
  if (!owned.length) {
    texture.dispose();
    throw new Error('The GLB has no V5 Face Surface material');
  }
  function paint(image, box) {
    const [x0, y0, x1, y1] = box;
    const w = x1 - x0, h = y1 - y0;
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    context.fillStyle = skinTone;
    context.fillRect(0, 0, w, h);
    context.drawImage(image, x0, y0, w, h, 0, 0, w, h);
    texture.needsUpdate = true;
  }
  function setHeadPose([pitch, roll, yaw]) {
    if (head) head.rotation.set(THREE.MathUtils.degToRad(pitch), THREE.MathUtils.degToRad(yaw), THREE.MathUtils.degToRad(-roll));
  }
  return {
    setExpression(name) {
      const pose = metadata.tiles[name];
      if (!pose) throw new Error('Expression was not baked: ' + name);
      paint(atlas, pose.pixel_box);
      setHeadPose(pose.head_degrees);
    },
    setFrame(image, headDegrees) {
      paint(image, [0, 0, image.width, image.height]);
      setHeadPose(headDegrees);
    },
    dispose() {
      owned.forEach((material) => material.dispose());
      texture.dispose();
    },
  };
}
