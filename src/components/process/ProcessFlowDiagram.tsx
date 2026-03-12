'use client';

import type { OreBatch, Equipment, ProcessStage } from '@/types';
import { useLanguage } from '@/context/LanguageContext';

interface ProcessFlowDiagramProps {
  batches:   OreBatch[];
  equipment: Equipment[];
}

const EQUIPMENT_POSITIONS: Record<ProcessStage, { x: number; y: number }> = {
  INTAKE:         { x: 80,   y: 200 },
  XRF_SENSOR:     { x: 200,  y: 200 },
  DECISION_POINT: { x: 340,  y: 200 },
  BENEFICIATION:  { x: 480,  y: 200 },
  KILN_ROASTER:   { x: 620,  y: 200 },
  WATER_LEACH:    { x: 760,  y: 200 },
  EVAPORATION:    { x: 900,  y: 200 },
  LI_RECOVERY:    { x: 1040, y: 200 },
  TAILINGS:       { x: 340,  y: 340 },
};

const PIPES: { from: ProcessStage; to: ProcessStage }[] = [
  { from: 'INTAKE',         to: 'XRF_SENSOR'    },
  { from: 'XRF_SENSOR',     to: 'DECISION_POINT'},
  { from: 'DECISION_POINT', to: 'BENEFICIATION' },
  { from: 'BENEFICIATION',  to: 'KILN_ROASTER'  },
  { from: 'KILN_ROASTER',   to: 'WATER_LEACH'   },
  { from: 'WATER_LEACH',    to: 'EVAPORATION'   },
  { from: 'EVAPORATION',    to: 'LI_RECOVERY'   },
];

// CSS variable colours — work in both light and dark themes
const C = {
  gold:      'var(--ore-gold-hex)',
  goldDim:   'var(--ore-gold-dim-hex)',
  border:    'var(--ore-border-hex)',
  borderSub: 'var(--ore-border-sub-hex)',
  surface:   'var(--ore-surface-hex)',
  elevated:  'var(--ore-elevated-hex)',
  text:      'var(--ore-text-hex)',
  muted:     'var(--ore-muted-hex)',
  dim:       'var(--ore-dim-hex)',
  idle:      'var(--ore-dim-hex)',
  danger:    '#E05555',
  success:   '#34C87A',
};

const statusColors: Record<string, string> = {
  IDLE:    C.idle,
  ACTIVE:  C.gold,
  WARNING: '#E8A530',
  ERROR:   C.danger,
};

export function ProcessFlowDiagram({ batches, equipment }: ProcessFlowDiagramProps) {
  const { t } = useLanguage();

  const getEquipmentStatus = (id: ProcessStage) =>
    equipment.find((e) => e.id === id)?.status ?? 'IDLE';

  const getEquipmentParams = (id: ProcessStage) =>
    equipment.find((e) => e.id === id)?.parameters ?? {};

  const getBatchAtPosition = (position: ProcessStage) =>
    batches.find(
      (b) => b.position === position && b.status !== 'COMPLETED' && b.status !== 'REJECTED'
    );

  return (
    <div className="w-full h-full bg-ore-surface/40 rounded-xl border border-ore-border/50 overflow-hidden shadow-sm">
      <svg
        viewBox="0 0 1150 420"
        className="w-full h-full"
        preserveAspectRatio="xMidYMid meet"
      >
        <defs>
          <linearGradient id="pipeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%"   stopColor={C.border} />
            <stop offset="50%"  stopColor={C.dim} />
            <stop offset="100%" stopColor={C.border} />
          </linearGradient>

          <linearGradient id="activeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%"   stopColor={C.goldDim} />
            <stop offset="50%"  stopColor={C.gold} />
            <stop offset="100%" stopColor={C.goldDim} />
          </linearGradient>

          <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="3" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>

          <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="2" stdDeviation="3" floodOpacity="0.2" />
          </filter>
        </defs>

        {/* Background grid */}
        <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
          <path d="M 40 0 L 0 0 0 40" fill="none" stroke={C.borderSub} strokeWidth="0.5" />
        </pattern>
        <rect width="100%" height="100%" fill="url(#grid)" />

        {/* Title */}
        <text x="575" y="40" textAnchor="middle" fill={C.text} fontSize="14" fontWeight="600">
          Bacadéhuachi — Sonora, México
        </text>
        <text x="575" y="60" textAnchor="middle" fill={C.muted} fontSize="11">
          {t('siteSubtitle')}
        </text>

        {/* Main process pipes */}
        {PIPES.map(({ from, to }) => {
          const fromPos  = EQUIPMENT_POSITIONS[from];
          const toPos    = EQUIPMENT_POSITIONS[to];
          const isActive =
            getEquipmentStatus(from) === 'ACTIVE' ||
            getEquipmentStatus(to)   === 'ACTIVE';

          return (
            <g key={`${from}-${to}`}>
              <line
                x1={fromPos.x + 45} y1={fromPos.y}
                x2={toPos.x - 45}   y2={toPos.y}
                stroke={C.borderSub}
                strokeWidth="12"
                strokeLinecap="round"
              />
              <line
                x1={fromPos.x + 45} y1={fromPos.y}
                x2={toPos.x - 45}   y2={toPos.y}
                stroke={isActive ? C.gold : C.border}
                strokeWidth="6"
                strokeLinecap="round"
                className={isActive ? 'animate-flow' : ''}
                strokeDasharray={isActive ? '8 4' : 'none'}
              />
            </g>
          );
        })}

        {/* Reject pipe → tailings */}
        <g>
          <path
            d={`M ${EQUIPMENT_POSITIONS.DECISION_POINT.x} ${EQUIPMENT_POSITIONS.DECISION_POINT.y + 45}
                L ${EQUIPMENT_POSITIONS.DECISION_POINT.x} ${EQUIPMENT_POSITIONS.TAILINGS.y - 45}`}
            stroke={C.borderSub}
            strokeWidth="12"
            fill="none"
            strokeLinecap="round"
          />
          <path
            d={`M ${EQUIPMENT_POSITIONS.DECISION_POINT.x} ${EQUIPMENT_POSITIONS.DECISION_POINT.y + 45}
                L ${EQUIPMENT_POSITIONS.DECISION_POINT.x} ${EQUIPMENT_POSITIONS.TAILINGS.y - 45}`}
            stroke={C.danger}
            strokeWidth="6"
            fill="none"
            strokeLinecap="round"
            strokeDasharray="8 4"
            opacity="0.5"
          />
        </g>

        {/* Equipment nodes */}
        <EquipmentNode id="INTAKE"         label={t('oreIntake')}      icon="conveyor" position={EQUIPMENT_POSITIONS.INTAKE}         status={getEquipmentStatus('INTAKE')}         params={getEquipmentParams('INTAKE')}         batch={getBatchAtPosition('INTAKE')} />
        <EquipmentNode id="XRF_SENSOR"     label={t('xrfAnalyzer')}    icon="sensor"   position={EQUIPMENT_POSITIONS.XRF_SENSOR}     status={getEquipmentStatus('XRF_SENSOR')}     params={getEquipmentParams('XRF_SENSOR')}     batch={getBatchAtPosition('XRF_SENSOR')} />
        <EquipmentNode id="DECISION_POINT" label={t('aiDecisionNode')} icon="brain"    position={EQUIPMENT_POSITIONS.DECISION_POINT} status={getEquipmentStatus('DECISION_POINT')} params={getEquipmentParams('DECISION_POINT')} batch={getBatchAtPosition('DECISION_POINT')} />
        <EquipmentNode id="BENEFICIATION"  label={t('beneficiation')}  icon="crusher"  position={EQUIPMENT_POSITIONS.BENEFICIATION}  status={getEquipmentStatus('BENEFICIATION')}  params={getEquipmentParams('BENEFICIATION')}  batch={getBatchAtPosition('BENEFICIATION')} />
        <EquipmentNode id="KILN_ROASTER"   label={t('kiln950')}        icon="kiln"     position={EQUIPMENT_POSITIONS.KILN_ROASTER}   status={getEquipmentStatus('KILN_ROASTER')}   params={getEquipmentParams('KILN_ROASTER')}   batch={getBatchAtPosition('KILN_ROASTER')} />
        <EquipmentNode id="WATER_LEACH"    label={t('waterLeach')}     icon="leach"    position={EQUIPMENT_POSITIONS.WATER_LEACH}    status={getEquipmentStatus('WATER_LEACH')}    params={getEquipmentParams('WATER_LEACH')}    batch={getBatchAtPosition('WATER_LEACH')} />
        <EquipmentNode id="EVAPORATION"    label={t('evaporation')}    icon="evap"     position={EQUIPMENT_POSITIONS.EVAPORATION}    status={getEquipmentStatus('EVAPORATION')}    params={getEquipmentParams('EVAPORATION')}    batch={getBatchAtPosition('EVAPORATION')} />
        <EquipmentNode id="LI_RECOVERY"    label={t('liRecovery')}     icon="lirecov"  position={EQUIPMENT_POSITIONS.LI_RECOVERY}    status={getEquipmentStatus('LI_RECOVERY')}    params={getEquipmentParams('LI_RECOVERY')}    batch={getBatchAtPosition('LI_RECOVERY')} />
        <EquipmentNode id="TAILINGS"       label={t('tailings')}       icon="tailings" position={EQUIPMENT_POSITIONS.TAILINGS}       status={getEquipmentStatus('TAILINGS')}       params={getEquipmentParams('TAILINGS')}       batch={getBatchAtPosition('TAILINGS')} />

        {/* Legend */}
        <g transform="translate(30, 380)">
          <rect x="0" y="0" width="220" height="30" rx="6" fill={C.surface} fillOpacity="0.9" stroke={C.border} strokeWidth="0.5" />
          <circle cx="20"  cy="15" r="6" fill={C.gold} />
          <text x="35"  y="19" fill={C.muted} fontSize="11">{t('legendActive')}</text>
          <circle cx="95"  cy="15" r="6" fill={C.idle} />
          <text x="110" y="19" fill={C.muted} fontSize="11">{t('legendIdle')}</text>
          <circle cx="160" cy="15" r="6" fill={C.danger} />
          <text x="175" y="19" fill={C.muted} fontSize="11">{t('legendReject')}</text>
        </g>
      </svg>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────────────────
// Equipment Node
// ─────────────────────────────────────────────────────────────────────────────

interface EquipmentNodeProps {
  id:       string;
  label:    string;
  icon:     string;
  position: { x: number; y: number };
  status:   string;
  params:   Record<string, number | string>;
  batch?:   OreBatch;
}

function EquipmentNode({ id, label, icon, position, status, params, batch }: EquipmentNodeProps) {
  const isActive   = status === 'ACTIVE';
  const isTailings = id === 'TAILINGS';

  const C = {
    gold:     'var(--ore-gold-hex)',
    dim:      'var(--ore-dim-hex)',
    muted:    'var(--ore-muted-hex)',
    text:     'var(--ore-text-hex)',
    elevated: 'var(--ore-elevated-hex)',
    border:   'var(--ore-border-hex)',
    danger:   '#E05555',
    success:  '#34C87A',
  };

  const nodeColor  = isTailings ? C.danger : (statusColors[status] ?? C.dim);
  const iconStroke = isActive ? C.gold : C.muted;

  const mainEntry = Object.entries(params).find(([, v]) => typeof v === 'number');
  const mainValue = mainEntry ? (mainEntry[1] as number).toFixed(1) : null;

  return (
    <g transform={`translate(${position.x}, ${position.y})`}>
      {/* Glow ring when active */}
      {isActive && (
        <circle r="50" fill="none" stroke={C.gold} strokeWidth="2" opacity="0.25" className="animate-ping" />
      )}

      {/* Node body */}
      <rect
        x="-40" y="-40" width="80" height="80"
        rx="12"
        fill={C.elevated}
        stroke={nodeColor}
        strokeWidth={isActive ? 2.5 : 1.5}
        filter="url(#shadow)"
        className={isActive ? 'animate-pulse-glow' : ''}
      />

      {/* Icons */}
      <g fill="none" stroke={iconStroke} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        {icon === 'conveyor' && (
          <>
            <rect x="-20" y="-8" width="40" height="16" rx="8" />
            <circle cx="-12" cy="0" r="5" />
            <circle cx="12"  cy="0" r="5" />
            <line x1="-12" y1="-8" x2="12" y2="-8" />
            <line x1="-12" y1="8"  x2="12" y2="8"  />
          </>
        )}
        {icon === 'sensor' && (
          <>
            <circle cx="0" cy="-5" r="12" />
            <path d="M0,7 L0,18" />
            <path d="M-7,3 L0,-7 L7,3" fill={iconStroke} />
          </>
        )}
        {icon === 'brain' && (
          <>
            <circle cx="0" cy="0" r="18" />
            <path d="M-8,-8 Q0,-15 8,-8 M-8,8 Q0,15 8,8 M-12,0 Q-15,-8 -8,-8 M12,0 Q15,8 8,8" strokeWidth="1.5" />
          </>
        )}
        {icon === 'crusher' && (
          <>
            <path d="M-18,-20 L-4,20 L4,20 L18,-20" />
            <line x1="-18" y1="-20" x2="18" y2="-20" />
            <path d="M-8,20 L-8,25 M8,20 L8,25" strokeWidth="1.5" />
          </>
        )}
        {/* Kiln icon: cylinder + flames */}
        {icon === 'kiln' && (
          <>
            <ellipse cx="0" cy="-12" rx="16" ry="6" />
            <line x1="-16" y1="-12" x2="-16" y2="12" />
            <line x1="16"  y1="-12" x2="16"  y2="12" />
            <ellipse cx="0" cy="12" rx="16" ry="6" />
            <path d="M-6,0 Q-3,-8 0,-4 Q3,-10 6,0" strokeWidth="1.5" />
          </>
        )}
        {icon === 'leach' && (
          <>
            <rect x="-18" y="-15" width="36" height="30" rx="3" />
            <path d="M-8,-8 Q-8,0 -8,8" strokeWidth="1.5" strokeDasharray="2 2" />
            <path d="M0,-8 Q0,0 0,8"    strokeWidth="1.5" strokeDasharray="2 2" />
            <path d="M8,-8 Q8,0 8,8"    strokeWidth="1.5" strokeDasharray="2 2" />
            <path d="M0,15 L0,22" />
          </>
        )}
        {/* Evaporation icon: tank with steam */}
        {icon === 'evap' && (
          <>
            <rect x="-18" y="-10" width="36" height="25" rx="3" />
            <path d="M-10,-10 Q-10,-20 -8,-18 Q-6,-26 -4,-22 Q-2,-28 0,-24" strokeWidth="1.5" />
            <path d="M4,-10 Q4,-18 6,-16 Q8,-22 10,-18" strokeWidth="1.5" />
          </>
        )}
        {icon === 'lirecov' && (
          <>
            <path d="M-8,-20 L-8,5 L-18,20 L18,20 L8,5 L8,-20" />
            <line x1="-8" y1="-20" x2="8" y2="-20" />
            <text x="0" y="15" textAnchor="middle" fontSize="10" fontWeight="bold"
              fill={iconStroke} stroke="none">Li</text>
          </>
        )}
        {icon === 'tailings' && (
          <>
            <path d="M-20,15 L-18,-18 L18,-18 L20,15 Q10,22 0,20 Q-10,22 -20,15 Z" stroke={C.danger} fill="none" />
            <path d="M-14,5 Q-7,0 0,5 Q7,10 14,5" stroke={C.danger} strokeWidth="1.5" />
          </>
        )}
      </g>

      {/* Batch indicator */}
      {batch && (
        <g>
          <circle
            cx="25" cy="-25" r="10"
            fill={batch.decision?.action === 'REJECT' ? C.danger : C.success}
            className="animate-batch-pulse"
          />
          <text x="25" y="-22" textAnchor="middle" fill="white" fontSize="9" fontWeight="bold">
            {batch.truck_number}
          </text>
        </g>
      )}

      {/* Label */}
      <text y="55" textAnchor="middle" fill={C.text} fontSize="11" fontWeight="500">
        {label}
      </text>

      {/* Parameter value */}
      {mainValue !== null && (
        <text y="70" textAnchor="middle" fill={C.dim} fontSize="10" fontFamily="monospace">
          {mainValue}
        </text>
      )}
    </g>
  );
}
