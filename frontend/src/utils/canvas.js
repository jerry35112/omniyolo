export const SKELETON = [
  [5, 6], [5, 7], [7, 9], [6, 8], [8, 10],
  [11, 12], [5, 11], [6, 12], [11, 13], [13, 15], [12, 14], [14, 16]
];

export const drawDetect = (ctx, box, imgWidth, imgHeight, label, score, color = '#00d4ff') => {
  const [x1, y1, x2, y2] = box;
  const px = x1 * imgWidth;
  const py = y1 * imgHeight;
  const pW = (x2 - x1) * imgWidth;
  const pH = (y2 - y1) * imgHeight;

  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  ctx.shadowColor = color;
  ctx.shadowBlur = 8;
  ctx.strokeRect(px, py, pW, pH);
  ctx.shadowBlur = 0;

  const text = `${label} ${(score * 100).toFixed(1)}%`;
  ctx.fillStyle = color;
  ctx.font = 'bold 16px Arial';
  const metrics = ctx.measureText(text);
  const tw = metrics.width;
  const th = 24;
  ctx.fillRect(px, py - th, tw + 10, th);
  ctx.fillStyle = '#000000';
  ctx.fillText(text, px + 5, py - 5);
};

export const drawSegMask = (ctx, seg, imgWidth, imgHeight) => {
  if (!seg || seg.length === 0) return;
  ctx.beginPath();
  const points = seg.map(p => [p[0] * imgWidth, p[1] * imgHeight]);
  ctx.moveTo(points[0][0], points[0][1]);
  for (let i = 1; i < points.length; i++) {
    ctx.lineTo(points[i][0], points[i][1]);
  }
  ctx.closePath();
  ctx.fillStyle = 'rgba(0, 212, 255, 0.3)';
  ctx.fill();
  ctx.strokeStyle = '#00d4ff';
  ctx.lineWidth = 2;
  ctx.stroke();
};

export const drawPose = (ctx, kps, imgWidth, imgHeight) => {
  if (!kps || kps.length === 0) return;
  const points = kps.map((kp) => {
    const [x, y, conf] = kp;
    return { x: x * imgWidth, y: y * imgHeight, conf };
  });

  points.forEach(p => {
    if (p.conf > 0.5) {
      ctx.beginPath();
      ctx.arc(p.x, p.y, 6, 0, 2 * Math.PI);
      ctx.fillStyle = '#ffaa00';
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }
  });

  SKELETON.forEach(([i, j]) => {
    const p1 = points[i];
    const p2 = points[j];
    if (p1 && p2 && p1.conf > 0.5 && p2.conf > 0.5) {
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.strokeStyle = '#ffaa00';
      ctx.lineWidth = 3;
      ctx.shadowColor = '#ffaa00';
      ctx.shadowBlur = 6;
      ctx.stroke();
      ctx.shadowBlur = 0;
    }
  });
};

export const drawOBB = (ctx, obb, imgWidth, imgHeight) => {
  if (!obb || obb.length === 0) return;
  const [cx, cy, w, h, angle] = obb;
  const centerX = cx * imgWidth;
  const centerY = cy * imgHeight;
  const halfW = (w * imgWidth) / 2;
  const halfH = (h * imgHeight) / 2;

  ctx.save();
  ctx.translate(centerX, centerY);
  ctx.rotate(angle);
  ctx.strokeStyle = '#ff6b6b';
  ctx.lineWidth = 3;
  ctx.shadowColor = '#ff6b6b';
  ctx.shadowBlur = 8;
  ctx.strokeRect(-halfW, -halfH, w * imgWidth, h * imgHeight);
  ctx.shadowBlur = 0;
  ctx.restore();
};