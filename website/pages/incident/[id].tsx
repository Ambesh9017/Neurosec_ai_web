import Head from 'next/head';
import { useRouter } from 'next/router';
import { useEffect, useState } from 'react';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { api, IncidentData } from '@/lib/api';
import Link from 'next/link';

export default function IncidentDetail() {
  const router = useRouter();
  const { id } = router.query as { id: string };
  const [incident, setIncident] = useState<IncidentData | null>(null);
  const [playbook, setPlaybook] = useState('');
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<'overview' | 'playbook' | 'graph'>('overview');

  useEffect(() => {
    if (!id) return;

    const loadData = async () => {
      try {
        setLoading(true);
        const [incidentData, playbookData] = await Promise.all([
          api.getIncidentById(id),
          api.getPlaybook(id),
        ]);
        setIncident(incidentData);
        setPlaybook(playbookData);
      } catch (error) {
        console.error('Failed to load incident:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [id]);

  if (loading) {
    return (
      <>
        <Header />
        <div className="min-h-screen flex items-center justify-center">
          <p className="text-slate-400">Loading incident...</p>
        </div>
        <Footer />
      </>
    );
  }

  if (!incident) {
    return (
      <>
        <Header />
        <div className="min-h-screen flex flex-col items-center justify-center gap-4">
          <p className="text-slate-400">Incident not found</p>
          <Link href="/dashboard">
            <button className="btn-primary">Back to Dashboard</button>
          </Link>
        </div>
        <Footer />
      </>
    );
  }

  const severityClass = {
    critical: 'badge-critical',
    high: 'badge-high',
    medium: 'badge-medium',
    low: 'badge-low',
  }[incident.severity];

  return (
    <>
      <Head>
        <title>{incident.title} - NeuroSec AI</title>
      </Head>

      <Header />

      <main className="min-h-screen py-8">
        <div className="container max-w-4xl">
          {/* Header */}
          <div className="mb-8">
            <Link href="/dashboard">
              <button className="text-primary hover:underline mb-4">← Back to Dashboard</button>
            </Link>
            <div className="flex items-start justify-between mb-4">
              <div>
                <h1 className="text-4xl font-bold mb-2">{incident.title}</h1>
                <p className="text-slate-400">{incident.description}</p>
              </div>
              <span className={`badge ${severityClass}`}>{incident.severity.toUpperCase()}</span>
            </div>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="card">
              <p className="text-slate-500 text-sm mb-1">Status</p>
              <p className="text-lg font-semibold">{incident.status}</p>
            </div>
            <div className="card">
              <p className="text-slate-500 text-sm mb-1">Fidelity Score</p>
              <p className="text-2xl font-bold text-blue-400">{(incident.fidelity_score * 100).toFixed(1)}%</p>
            </div>
            <div className="card">
              <p className="text-slate-500 text-sm mb-1">Cyber Score</p>
              <p className="text-2xl font-bold text-cyan-400">{(incident.cyber_score * 100).toFixed(1)}%</p>
            </div>
            <div className="card">
              <p className="text-slate-500 text-sm mb-1">Neuro Score</p>
              <p className="text-2xl font-bold text-purple-400">{(incident.neuro_score * 100).toFixed(1)}%</p>
            </div>
          </div>

          {/* Tabs */}
          <div className="flex gap-2 mb-6 border-b border-dark-border">
            {(['overview', 'playbook', 'graph'] as const).map(t => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-3 font-medium border-b-2 transition ${
                  tab === t
                    ? 'border-primary text-primary'
                    : 'border-transparent text-slate-400 hover:text-slate-300'
                }`}
              >
                {t === 'overview' && 'Overview'}
                {t === 'playbook' && 'Response Playbook'}
                {t === 'graph' && 'Attack Graph'}
              </button>
            ))}
          </div>

          {/* Tab Content */}
          <div>
            {tab === 'overview' && (
              <div className="space-y-6">
                <div className="card">
                  <h3 className="text-xl font-semibold mb-4">Affected Resources</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <p className="text-slate-400 font-semibold mb-3">Hosts ({incident.affected_hosts?.length || 0})</p>
                      <div className="space-y-2">
                        {incident.affected_hosts?.slice(0, 5).map((host, i) => (
                          <div key={i} className="bg-dark-bg rounded px-3 py-2 font-mono text-sm">
                            {host}
                          </div>
                        ))}
                        {(incident.affected_hosts?.length || 0) > 5 && (
                          <p className="text-slate-500 text-sm">+{incident.affected_hosts!.length - 5} more</p>
                        )}
                      </div>
                    </div>
                    <div>
                      <p className="text-slate-400 font-semibold mb-3">Users ({incident.affected_users?.length || 0})</p>
                      <div className="space-y-2">
                        {incident.affected_users?.slice(0, 5).map((user, i) => (
                          <div key={i} className="bg-dark-bg rounded px-3 py-2 font-mono text-sm">
                            {user}
                          </div>
                        ))}
                        {(incident.affected_users?.length || 0) > 5 && (
                          <p className="text-slate-500 text-sm">+{incident.affected_users!.length - 5} more</p>
                        )}
                      </div>
                    </div>
                  </div>
                </div>

                <div className="card">
                  <h3 className="text-xl font-semibold mb-4">Timeline</h3>
                  <p className="text-slate-400">Detected: {new Date(incident.timestamp).toLocaleString()}</p>
                </div>

                <div className="card">
                  <h3 className="text-xl font-semibold mb-4">Score Breakdown</h3>
                  <div className="space-y-4">
                    <div>
                      <div className="flex justify-between mb-2">
                        <span>Fidelity</span>
                        <span className="font-semibold">{(incident.fidelity_score * 100).toFixed(1)}%</span>
                      </div>
                      <div className="w-full bg-dark-bg rounded-full h-2">
                        <div
                          className="bg-blue-500 h-2 rounded-full"
                          style={{ width: `${incident.fidelity_score * 100}%` }}
                        ></div>
                      </div>
                    </div>
                    <div>
                      <div className="flex justify-between mb-2">
                        <span>Cyber Score</span>
                        <span className="font-semibold">{(incident.cyber_score * 100).toFixed(1)}%</span>
                      </div>
                      <div className="w-full bg-dark-bg rounded-full h-2">
                        <div
                          className="bg-cyan-500 h-2 rounded-full"
                          style={{ width: `${incident.cyber_score * 100}%` }}
                        ></div>
                      </div>
                    </div>
                    <div>
                      <div className="flex justify-between mb-2">
                        <span>Neuro Score</span>
                        <span className="font-semibold">{(incident.neuro_score * 100).toFixed(1)}%</span>
                      </div>
                      <div className="w-full bg-dark-bg rounded-full h-2">
                        <div
                          className="bg-purple-500 h-2 rounded-full"
                          style={{ width: `${incident.neuro_score * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {tab === 'playbook' && (
              <div className="card">
                <h3 className="text-xl font-semibold mb-4">Automated Response Playbook</h3>
                {playbook ? (
                  <div className="bg-dark-bg rounded p-4">
                    <pre className="whitespace-pre-wrap text-sm font-mono text-slate-300">
                      {playbook}
                    </pre>
                  </div>
                ) : (
                  <p className="text-slate-400">No playbook generated yet</p>
                )}
              </div>
            )}

            {tab === 'graph' && (
              <div className="card">
                <h3 className="text-xl font-semibold mb-4">Attack Graph</h3>
                <div className="bg-dark-bg rounded p-8 text-center">
                  <p className="text-slate-400">Attack graph visualization coming soon</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
