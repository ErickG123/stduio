import React from 'react';
import { interpolate, spring, useVideoConfig } from 'remotion';

/**
 * Logo do Mangá Atlas redesenhada em vetor, fiel ao original (coordenadas num quadro de 1200x1200).
 * `t` é o quadro desde a entrada: anel, barras, gráfico, livro e letras se montam. Sem `t`, fica pronta.
 */
export const MangaAtlasLogo: React.FC<{ size: number; t?: number }> = ({ size, t = 999 }) => {
  const { fps } = useVideoConfig();
  const pop = (delay: number) => (t >= 999 ? 1 : spring({ frame: t - delay, fps, config: { damping: 12, stiffness: 170, mass: 0.6 } }));
  const ramp = (from: number, to: number) => interpolate(t, [from, to], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const scaleAt = (x: number, y: number, sx: number, sy = sx) => `translate(${x} ${y}) scale(${sx} ${sy}) translate(${-x} ${-y})`;

  const bars = [
    { x: 382, y: 477 }, { x: 483, y: 435 }, { x: 586, y: 378 }, { x: 690, y: 308 },
  ];
  const page = 'M310,522 C400,515 520,560 597,655 C674,560 794,515 884,522 L942,584 C830,560 700,590 597,694 C494,590 364,560 255,584 Z';
  const strip = 'M247,604 C340,585 450,600 525,646 C440,618 330,612 222,635 Z';
  const cover = 'M212,656 C360,620 500,640 580,697 Q597,715 614,697 C694,640 834,620 982,656 L1009,697 C870,655 720,655 634,705 Q620,737 597,737 Q574,737 560,705 C474,655 324,655 179,697 Z';
  const mirror = 'translate(1194 0) scale(-1 1)';

  const manga = [
    'M34,95 L103,95 L202,252 L303,95 L371,95 L375,386 L305,386 L303,208 L214,350 L187,350 L96,208 L92,386 L22,386 Z',
    'M524,95 L592,95 L715,386 L643,386 L620,330 L494,330 L472,386 L400,386 Z M558,172 L598,270 L518,270 Z',
    'M744,95 L815,95 L953,275 L953,95 L1020,95 L1020,386 L953,386 L810,203 L810,386 L744,386 Z',
    'M1336,135 L1295,183 C1270,162 1242,153 1212,155 C1160,157 1123,192 1123,241 C1123,292 1162,330 1215,330 C1240,330 1262,324 1280,313 L1280,282 L1213,282 L1213,225 L1346,225 L1346,345 C1310,376 1262,392 1212,392 C1118,392 1052,330 1052,241 C1052,153 1120,90 1213,90 C1264,90 1305,105 1336,135 Z',
    'M1479,95 L1547,95 L1672,386 L1599,386 L1576,330 L1450,330 L1428,386 L1358,386 Z M1515,172 L1554,270 L1477,270 Z M1518,18 L1592,18 L1535,73 L1481,73 Z',
  ];
  const atlas = [
    'M477,430 L520,430 L583,590 L537,590 L527,561 L468,561 L456,590 L410,590 Z M498,484 L515,528 L481,528 Z',
    'M597,430 L736,430 L736,464 L688,464 L688,590 L646,590 L646,464 L597,464 Z',
    'M780,430 L822,430 L822,555 L898,555 L898,590 L780,590 Z',
    'M996,430 L1040,430 L1102,590 L1057,590 L1046,561 L988,561 L976,590 L930,590 Z M1018,484 L1035,528 L1001,528 Z',
    'M1258,447 L1236,474 C1222,465 1207,461 1193,461 C1180,461 1174,465 1174,473 C1174,483 1188,486 1208,491 C1242,499 1267,511 1267,540 C1267,574 1238,593 1196,593 C1167,593 1140,583 1121,566 L1142,538 C1160,552 1178,559 1198,559 C1214,559 1222,554 1222,545 C1222,535 1209,531 1188,526 C1154,518 1130,506 1130,476 C1130,446 1156,427 1194,427 C1218,427 1242,434 1258,447 Z',
  ];

  return (
    <svg width={size} height={size} viewBox="0 0 1200 1200" style={{ overflow: 'visible', flexShrink: 0 }}>
      <defs>
        <linearGradient id="ma-red" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FF3446" />
          <stop offset="1" stopColor="#D50A24" />
        </linearGradient>
        <linearGradient id="ma-bar" gradientUnits="userSpaceOnUse" x1="0" y1="300" x2="0" y2="660">
          <stop offset="0" stopColor="#FF2338" />
          <stop offset="1" stopColor="#8E0618" />
        </linearGradient>
        <linearGradient id="ma-white" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E3E5EC" />
        </linearGradient>
        <mask id="ma-arc">
          <rect width="1200" height="1200" fill="black" />
          <circle cx="598" cy="452" r="302" fill="white" />
          <circle cx="598" cy="471" r="292" fill="black" />
          <rect y="520" width="1200" height="680" fill="black" />
        </mask>
      </defs>
      <circle cx="600" cy="600" r="598" fill="#0C0A0F" transform={scaleAt(600, 600, pop(0))} />
      <circle cx="600" cy="600" r="586" fill="none" stroke="url(#ma-red)" strokeWidth="24" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - ramp(0, 16)} transform="rotate(-90 600 600)" />
      <g transform={scaleAt(598, 520, pop(4))}>
        <rect x="290" y="140" width="620" height="390" fill="url(#ma-red)" mask="url(#ma-arc)" />
      </g>
      {bars.map((bar, i) => (
        <rect key={bar.x} x={bar.x} y={bar.y} width="81" height={660 - bar.y} fill="url(#ma-bar)" transform={scaleAt(bar.x, 660, 1, pop(6 + i * 3))} />
      ))}
      <g transform={scaleAt(597, 737, pop(5), 1)}>
        <path d={page} fill="none" stroke="#0C0A0F" strokeWidth="30" />
        <path d={page} fill="url(#ma-white)" />
        <path d={strip} fill="url(#ma-white)" />
        <path d={strip} fill="url(#ma-white)" transform={mirror} />
        <path d={cover} fill="url(#ma-red)" />
      </g>
      <polyline points="390,443 490,390 605,328 715,255" fill="none" stroke="#fff" strokeWidth="13" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - ramp(14, 26)} opacity={t > 14 ? 1 : 0} />
      {[[490, 390], [605, 328], [715, 255]].map(([x, y], i) => (
        <circle key={x} cx={x} cy={y} r="21" fill="#fff" transform={scaleAt(x, y, pop(18 + i * 4))} />
      ))}
      <g transform="translate(180 695) scale(0.5)">
        {manga.map((d, i) => (
          <path key={d} d={d} fill="url(#ma-white)" fillRule="evenodd" opacity={ramp(16 + i * 2, 18 + i * 2)} transform={scaleAt(200 + i * 335, 240, 2 - pop(16 + i * 2))} />
        ))}
        {atlas.map((d, i) => (
          <path key={d} d={d} fill="url(#ma-red)" fillRule="evenodd" opacity={ramp(26 + i, 30 + i)} transform={`translate(0 ${(1 - pop(26 + i)) * 90})`} />
        ))}
        <path d="M142,507 C200,500 280,499 332,499 L332,524 L175,522 Z" fill="url(#ma-red)" transform={scaleAt(332, 512, pop(32), 1)} />
        <path d="M1345,499 C1420,499 1480,501 1534,505 L1502,522 L1345,524 Z" fill="url(#ma-red)" transform={scaleAt(1345, 512, pop(32), 1)} />
      </g>
    </svg>
  );
};
