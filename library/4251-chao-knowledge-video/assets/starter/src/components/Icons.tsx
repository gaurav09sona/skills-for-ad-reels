import React from 'react';

/** 通用线性概念图标（48px 网格，2.5 描边），不含任何第三方品牌标志。 */
export type IconProps = {size?: number; color?: string};

const base = (size: number, color: string) => ({
  width: size,
  height: size,
  viewBox: '0 0 48 48',
  fill: 'none',
  stroke: color,
  strokeWidth: 2.5,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
});

/** 检查点 / 状态快照。 */
export const CheckpointIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M6 40h36M14 40V8m0 2h20l-5 7 5 7H14" />
    <circle cx="14" cy="40" r="3" fill={color} />
  </svg>
);

/** 会话历史 / 多轮对话。 */
export const ChatIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M6 8h24v16H16l-7 6v-6H6zM42 20v16h-3v6l-7-6H20v-8" />
  </svg>
);

/** 依赖包 / 模块载荷。 */
export const PackageIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M24 6 42 15v18L24 42 6 33V15zM24 24 42 15M24 24 6 15M24 24v18M15 10.5l18 9" />
  </svg>
);

/** 块级结构 / 差异快照。 */
export const BlocksIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <rect x="6" y="6" width="16" height="16" rx="3" />
    <rect x="26" y="6" width="16" height="16" rx="3" />
    <rect x="6" y="26" width="16" height="16" rx="3" />
    <rect x="26" y="26" width="16" height="16" rx="3" fill={color} fillOpacity=".25" />
    <path d="m30 34 3 3 5-6" />
  </svg>
);

/** 外发请求 / 不可撤回副作用。 */
export const MailOutIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M4 12h30v22H4zM4 12l15 11 15-11M38 20l6 3-6 3" />
  </svg>
);

/** 回滚 / 撤销。 */
export const RewindIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M40 24a16 16 0 1 1-4.7-11.3M36 6v8h-8" />
  </svg>
);

/** 工具进程 / 运行中的执行单元。 */
export const GearIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <circle cx="24" cy="24" r="7" />
    <path d="M24 4v6M24 38v6M4 24h6M38 24h6M9.9 9.9l4.2 4.2M33.9 33.9l4.2 4.2M9.9 38.1l4.2-4.2M33.9 14.1l4.2-4.2" />
  </svg>
);

/** 沙箱盾牌 / 安全边界。 */
export const ShieldIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M24 5 40 11v12c0 10.5-6.8 17.6-16 20-9.2-2.4-16-9.5-16-20V11L24 5z" />
    <path d="m17 24 5 5 10-10" />
  </svg>
);

/** 密钥 / 权限凭据。 */
export const KeyIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <circle cx="16" cy="24" r="8" />
    <path d="M24 24h18M34 24v7M40 24v5" />
  </svg>
);

/** 网络 / 端口隔离。 */
export const NetIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <circle cx="24" cy="24" r="18" />
    <path d="M6 24h36M24 6c5 5 7 11 7 18s-2 13-7 18M24 6c-5 5-7 11-7 18s2 13 7 18" />
  </svg>
);

/** 命令行终端。 */
export const TerminalIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <rect x="4" y="8" width="40" height="32" rx="5" />
    <path d="m12 18 7 6-7 6m12 0h11" />
  </svg>
);

/** 概率分布柱状图。 */
export const ProbIcon: React.FC<IconProps> = ({size = 56, color = 'currentColor'}) => (
  <svg {...base(size, color)}>
    <path d="M8 40V18M20 40V8M32 40V26M44 40V32M4 40h40" />
  </svg>
);
