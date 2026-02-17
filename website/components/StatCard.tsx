import clsx from 'clsx';

interface StatCardProps {
  label: string;
  value: string | number;
  trend?: 'up' | 'down' | 'neutral';
  icon?: string;
  color?: 'primary' | 'danger' | 'warning' | 'success';
}

export default function StatCard({ label, value, trend, icon, color = 'primary' }: StatCardProps) {
  const colorClass = {
    primary: 'text-blue-400',
    danger: 'text-red-400',
    warning: 'text-yellow-400',
    success: 'text-green-400',
  }[color];

  const trendClass = {
    up: 'text-red-400',
    down: 'text-green-400',
    neutral: 'text-slate-400',
  }[trend || 'neutral'];

  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-slate-400 text-sm mb-2">{label}</p>
          <p className={clsx('text-3xl font-bold', colorClass)}>{value}</p>
        </div>
        {icon && (
          <div className="text-3xl opacity-50">{icon}</div>
        )}
      </div>
      {trend && (
        <div className={clsx('mt-2 text-sm', trendClass)}>
          {trend === 'up' && '↑ Increasing'}
          {trend === 'down' && '↓ Decreasing'}
          {trend === 'neutral' && '→ Stable'}
        </div>
      )}
    </div>
  );
}
