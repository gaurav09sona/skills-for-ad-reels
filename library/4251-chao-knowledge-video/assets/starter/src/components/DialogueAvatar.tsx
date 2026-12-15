import React from 'react';
import {Img, staticFile} from 'remotion';
import {C} from './index';

export interface DialogueAvatarProps {
  /** 可选自定义头像路径（相对 public/，如 'images/speaker.png'）；省略时使用内置通用 SVG 头像。 */
  src?: string;
  name: string;
  role?: string;
  active?: boolean;
  accent?: string;
  halo?: string;
  /** 内置 SVG 头像朝向：'right' 面向右侧（左侧提问者），'left' 面向左侧（右侧回答者）。 */
  facing?: 'left' | 'right';
}

const BuiltinAvatar: React.FC<{accent: string; facing: 'left' | 'right'}> = ({accent, facing}) => (
  <svg
    width="100%"
    height="100%"
    viewBox="0 0 240 240"
    fill="none"
    style={{transform: facing === 'left' ? 'scaleX(-1)' : undefined}}
    aria-hidden="true"
  >
    <rect width="240" height="240" fill={C.bg} />
    <circle cx="122" cy="92" r="40" fill={C.card} stroke={accent} strokeWidth="6" />
    <circle cx="136" cy="88" r="5" fill={accent} />
    <path d="M126 108c8 5 18 4 24-2" stroke={accent} strokeWidth="5" strokeLinecap="round" />
    <path d="M52 214c10-44 38-68 70-68s60 24 70 68" fill={C.card} stroke={accent} strokeWidth="6" strokeLinecap="round" />
  </svg>
);

/** 通用圆形对话头像。支持传入自定义图片，未传图时自动使用简洁的内置 SVG 头像。 */
export const DialogueAvatar: React.FC<DialogueAvatarProps> = ({
  src,
  name,
  role,
  active = false,
  accent = C.blue,
  halo = C.select,
  facing = 'right',
}) => (
  <div style={{width: 300, textAlign: 'center'}}>
    <div
      style={{
        width: 282,
        height: 282,
        borderRadius: '50%',
        padding: 8,
        border: `3px solid ${active ? accent : C.line}`,
        background: C.card,
        boxShadow: active ? `0 0 0 10px ${halo}, 0 18px 45px #233c6014` : '0 14px 34px #233c6010',
        transform: `scale(${active ? 1.025 : 1})`,
        overflow: 'hidden',
        boxSizing: 'border-box',
      }}
    >
      <div style={{width: '100%', height: '100%', borderRadius: '50%', overflow: 'hidden'}}>
        {src ? (
          <Img
            src={staticFile(src)}
            style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'center top'}}
          />
        ) : (
          <BuiltinAvatar accent={accent} facing={facing} />
        )}
      </div>
    </div>
    <div style={{fontSize: 28, fontWeight: 750, marginTop: 25, color: C.ink}}>{name}</div>
    {role && <div style={{fontSize: 20, color: C.gray, marginTop: 7}}>{role}</div>}
  </div>
);
