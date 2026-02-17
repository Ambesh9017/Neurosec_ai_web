import clsx from 'clsx';
import { IncidentData } from '@/lib/api';
import Link from 'next/link';

interface IncidentCardProps {
  incident: IncidentData;
}

export default function IncidentCard({ incident }: IncidentCardProps) {
  const severityClass = {
    critical: 'badge-critical',
    high: 'badge-high',
    medium: 'badge-medium',
    low: 'badge-low',
  }[incident.severity];

  const scoreColor = incident.fidelity_score > 0.7 ? 'text-red-400' : incident.fidelity_score > 0.4 ? 'text-yellow-400' : 'text-green-400';

  return (
    <Link href={`/incident/${incident.id}`}>
      <div className="card hover:border-primary transition-all cursor-pointer hover:shadow-glow">
        <div className="flex items-start justify-between mb-3">
          <h3 className="font-semibold text-lg flex-1">{incident.title}</h3>
          <span className={clsx('badge', severityClass)}>{incident.severity.toUpperCase()}</span>
        </div>

        <p className="text-slate-400 text-sm mb-4">{incident.description}</p>

        <div className="grid grid-cols-3 gap-4 mb-4 text-center">
          <div className="bg-dark-bg/50 rounded p-2">
            <p className="text-xs text-slate-500 mb-1">Fidelity</p>
            <p className={clsx('font-bold', scoreColor)}>{(incident.fidelity_score * 100).toFixed(0)}%</p>
          </div>
          <div className="bg-dark-bg/50 rounded p-2">
            <p className="text-xs text-slate-500 mb-1">Cyber</p>
            <p className="font-bold text-blue-400">{(incident.cyber_score * 100).toFixed(0)}%</p>
          </div>
          <div className="bg-dark-bg/50 rounded p-2">
            <p className="text-xs text-slate-500 mb-1">Neuro</p>
            <p className="font-bold text-purple-400">{(incident.neuro_score * 100).toFixed(0)}%</p>
          </div>
        </div>

        <div className="flex items-center justify-between text-xs text-slate-500">
          <span>{incident.affected_hosts?.length || 0} hosts</span>
          <span>{new Date(incident.timestamp).toLocaleDateString()}</span>
        </div>
      </div>
    </Link>
  );
}
