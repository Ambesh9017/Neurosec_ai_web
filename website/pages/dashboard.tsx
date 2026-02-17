import Head from 'next/head';
import { useEffect, useState } from 'react';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import StatCard from '@/components/StatCard';
import IncidentCard from '@/components/IncidentCard';
import UploadModal from '@/components/UploadModal';
import { api, IncidentData } from '@/lib/api';
import Link from 'next/link';

export default function Dashboard() {
  const [incidents, setIncidents] = useState<IncidentData[]>([]);
  const [stats, setStats] = useState<{ total_incidents: number; critical_count: number; avg_fidelity: number; response_time: number }>({ 
    total_incidents: 0, 
    critical_count: 0, 
    avg_fidelity: 0, 
    response_time: 0 
  });
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'all' | 'critical' | 'high' | 'medium' | 'low'>('all');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [incidentsData, statsData] = await Promise.all([
          api.getIncidents(),
          api.getStats(),
        ]);
        setIncidents(incidentsData);
        setStats(prev => ({
          ...prev,
          ...(typeof statsData === 'object' ? statsData : {})
        }));
      } catch (error) {
        console.error('Failed to load dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
    const interval = setInterval(loadData, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const filteredIncidents = filter === 'all' 
    ? incidents 
    : incidents.filter(i => i.severity === filter);

  const criticalCount = incidents.filter(i => i.severity === 'critical').length;
  const highCount = incidents.filter(i => i.severity === 'high').length;

  const handleUploadSuccess = () => {
    // Reload data after successful upload
    setLoading(true);
    setTimeout(() => {
      const loadData = async () => {
        try {
          const [incidentsData, statsData] = await Promise.all([
            api.getIncidents(),
            api.getStats(),
          ]);
          setIncidents(incidentsData);
          setStats(prev => ({
            ...prev,
            ...(typeof statsData === 'object' ? statsData : {})
          }));
        } catch (error) {
          console.error('Failed to reload data:', error);
        } finally {
          setLoading(false);
        }
      };
      loadData();
    }, 500);
  };

  return (
    <>
      <Head>
        <title>Dashboard - NeuroSec AI</title>
        <meta name="description" content="NeuroSec AI Incident Response Dashboard" />
      </Head>

      <Header showNav={true} />

      <main className="min-h-screen py-8">
        <div className="container">
          {/* Page Header */}
          <div className="flex items-center justify-between mb-8 flex-wrap gap-4">
            <div>
              <h1 className="text-4xl font-bold mb-2">Security Dashboard</h1>
              <p className="text-slate-400">Real-time incident detection and threat analysis</p>
            </div>
            <div className="flex gap-3">
              <a
                href="/sample-logs.json"
                download="sample-logs.json"
                className="btn-secondary"
              >
                📥 Sample Logs
              </a>
              <button
                onClick={() => setIsUploadModalOpen(true)}
                className="btn-primary"
              >
                📤 Upload Logs
              </button>
            </div>
          </div>

          {/* Stats Grid */}
          {!loading && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              <StatCard
                label="Total Incidents"
                value={stats.total_incidents || 0}
                icon="🚨"
                trend={criticalCount > 0 ? 'up' : 'down'}
              />
              <StatCard
                label="Critical Severity"
                value={criticalCount}
                color="danger"
                icon="🔴"
                trend={criticalCount > 0 ? 'up' : 'down'}
              />
              <StatCard
                label="Avg Fidelity Score"
                value={`${((stats.avg_fidelity || 0) * 100).toFixed(1)}%`}
                color="primary"
                icon="📊"
              />
              <StatCard
                label="Response Time"
                value={`${stats.response_time || 0}ms`}
                color="success"
                icon="⚡"
              />
            </div>
          )}

          {/* Threat Level Overview */}
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-8">
            {[
              { label: 'Critical', count: criticalCount, color: 'bg-red-900/30 border-red-700' },
              { label: 'High', count: highCount, color: 'bg-orange-900/30 border-orange-700' },
              { label: 'Medium', count: incidents.filter(i => i.severity === 'medium').length, color: 'bg-yellow-900/30 border-yellow-700' },
              { label: 'Low', count: incidents.filter(i => i.severity === 'low').length, color: 'bg-green-900/30 border-green-700' },
              { label: 'Total', count: incidents.length, color: 'bg-blue-900/30 border-blue-700' },
            ].map((item, i) => (
              <div key={i} className={`border rounded-lg p-4 text-center cursor-pointer hover:opacity-80 transition ${item.color}`}>
                <p className="text-sm font-semibold mb-2">{item.label}</p>
                <p className="text-3xl font-bold">{item.count}</p>
              </div>
            ))}
          </div>

          {/* Filter Tabs */}
          <div className="flex gap-2 mb-8 overflow-x-auto pb-2">
            {(['all', 'critical', 'high', 'medium', 'low'] as const).map(severity => (
              <button
                key={severity}
                onClick={() => setFilter(severity)}
                className={`px-4 py-2 rounded-lg whitespace-nowrap font-medium transition-all ${
                  filter === severity
                    ? 'bg-primary text-white'
                    : 'bg-dark-card border border-dark-border text-slate-400 hover:border-primary'
                }`}
              >
                {severity.charAt(0).toUpperCase() + severity.slice(1)}
              </button>
            ))}
          </div>

          {/* Incidents Grid */}
          <div>
            <h2 className="text-2xl font-bold mb-6">
              {filter === 'all' ? 'All Incidents' : `${filter.charAt(0).toUpperCase() + filter.slice(1)} Severity`}
            </h2>

            {loading ? (
              <div className="text-center py-12">
                <p className="text-slate-400">Loading incidents...</p>
              </div>
            ) : filteredIncidents.length > 0 ? (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {filteredIncidents.map(incident => (
                  <IncidentCard key={incident.id} incident={incident} />
                ))}
              </div>
            ) : (
              <div className="text-center py-12 card">
                <p className="text-slate-400 text-lg">No incidents found</p>
                <p className="text-slate-500 text-sm mt-2">
                  {filter === 'all' ? 'Upload logs to start analyzing threats' : `No ${filter} severity incidents detected`}
                </p>
              </div>
            )}
          </div>

          {/* Quick Actions */}
          {incidents.length > 0 && (
            <div className="mt-12 pt-8 border-t border-dark-border">
              <h2 className="text-2xl font-bold mb-6">Quick Actions</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <button className="card hover:border-primary transition cursor-pointer">
                  <div className="text-3xl mb-3">📈</div>
                  <p className="font-semibold">View Attack Graphs</p>
                  <p className="text-sm text-slate-400 mt-2">Analyze lateral movement patterns</p>
                </button>
                <button className="card hover:border-primary transition cursor-pointer">
                  <div className="text-3xl mb-3">📋</div>
                  <p className="font-semibold">Generate Playbooks</p>
                  <p className="text-sm text-slate-400 mt-2">AI-powered incident response</p>
                </button>
                <button className="card hover:border-primary transition cursor-pointer">
                  <div className="text-3xl mb-3">🧠</div>
                  <p className="font-semibold">Neuro Analysis</p>
                  <p className="text-sm text-slate-400 mt-2">EEG-based threat detection</p>
                </button>
              </div>
            </div>
          )}
        </div>
      </main>

      <UploadModal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        onSuccess={handleUploadSuccess}
      />

      <Footer />
    </>
  );
}
