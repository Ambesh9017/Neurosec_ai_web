import Head from 'next/head';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import Link from 'next/link';

export default function Documentation() {
  return (
    <>
      <Head>
        <title>Documentation - NeuroSec AI</title>
      </Head>

      <Header />

      <main className="min-h-screen py-12">
        <div className="container max-w-4xl">
          <h1 className="text-4xl font-bold mb-8">Documentation</h1>

          <div className="space-y-8">
            {/* API Reference */}
            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">API Reference</h2>
              <p className="text-slate-400 mb-4">
                The NeuroSec AI backend provides a RESTful API for incident management and threat analysis.
              </p>
              <div className="bg-dark-bg rounded p-4 mb-4 font-mono text-sm">
                <p className="text-slate-300">Base URL: {process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}</p>
              </div>
              <h3 className="font-semibold mt-4 mb-2">Key Endpoints</h3>
              <ul className="space-y-2 text-slate-400">
                <li>• <span className="text-blue-400">GET</span> /incidents - List all incidents</li>
                <li>• <span className="text-green-400">POST</span> /ingest - Upload logs for analysis</li>
                <li>• <span className="text-blue-400">GET</span> /incidents/{'{id}'} - Get incident details</li>
                <li>• <span className="text-blue-400">GET</span> /incidents/{'{id}'}/playbook - Get response playbook</li>
                <li>• <span className="text-blue-400">GET</span> /stats - Get dashboard statistics</li>
              </ul>
            </section>

            {/* Getting Started */}
            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Getting Started</h2>
              <ol className="space-y-4 text-slate-400">
                <li className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-sm">1</span>
                  <span>Upload your security logs (SIEM, EDR, Auth, Firewall, EEG)</span>
                </li>
                <li className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-sm">2</span>
                  <span>NeuroSec AI analyzes logs for anomalies and correlations</span>
                </li>
                <li className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-sm">3</span>
                  <span>View detected incidents in the dashboard</span>
                </li>
                <li className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-sm">4</span>
                  <span>Review threat scores and attack graphs</span>
                </li>
                <li className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-sm">5</span>
                  <span>Generate and execute response playbooks</span>
                </li>
              </ol>
            </section>

            {/* Features Explained */}
            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Key Features Explained</h2>
              
              <div className="space-y-6">
                <div>
                  <h3 className="font-semibold text-blue-400 mb-2">Multi-Source Aggregation</h3>
                  <p className="text-slate-400">
                    Ingests logs from multiple security sources including SIEM, EDR, authentication systems, firewalls, and network devices.
                  </p>
                </div>

                <div>
                  <h3 className="font-semibold text-blue-400 mb-2">Anomaly Detection</h3>
                  <p className="text-slate-400">
                    Uses multiple machine learning algorithms (Isolation Forest, LOF, AutoEncoder) to identify suspicious behaviors.
                  </p>
                </div>

                <div>
                  <h3 className="font-semibold text-blue-400 mb-2">Event Correlation</h3>
                  <p className="text-slate-400">
                    Correlates individual events to identify attack chains, lateral movement, and data exfiltration patterns.
                  </p>
                </div>

                <div>
                  <h3 className="font-semibold text-blue-400 mb-2">EEG-Based Detection</h3>
                  <p className="text-slate-400">
                    Analyzes EEG signals from privileged users to detect neuro-cognitive anomalies indicating insider threats.
                  </p>
                </div>

                <div>
                  <h3 className="font-semibold text-blue-400 mb-2">Fidelity Ranking</h3>
                  <p className="text-slate-400">
                    Combines multiple factors (anomaly score, privilege level, host criticality) into a comprehensive fidelity score.
                  </p>
                </div>

                <div>
                  <h3 className="font-semibold text-blue-400 mb-2">Automated Response</h3>
                  <p className="text-slate-400">
                    Generates incident-specific response playbooks using local LLMs for immediate actionable guidance.
                  </p>
                </div>
              </div>
            </section>

            {/* FAQ */}
            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Frequently Asked Questions</h2>
              
              <div className="space-y-4">
                <div>
                  <h3 className="font-semibold text-yellow-400 mb-2">Is NeuroSec AI truly offline?</h3>
                  <p className="text-slate-400">Yes, all processing is done locally. No data is sent to external services.</p>
                </div>

                <div>
                  <h3 className="font-semibold text-yellow-400 mb-2">What data formats are supported?</h3>
                  <p className="text-slate-400">JSON and CSV formats for logs, EEG data in standard formats.</p>
                </div>

                <div>
                  <h3 className="font-semibold text-yellow-400 mb-2">How long does analysis take?</h3>
                  <p className="text-slate-400">Depends on log volume, typically seconds to minutes.</p>
                </div>

                <div>
                  <h3 className="font-semibold text-yellow-400 mb-2">Can I customize anomaly detection?</h3>
                  <p className="text-slate-400">Yes, settings can be configured for your environment.</p>
                </div>
              </div>
            </section>

            {/* CTA */}
            <div className="bg-gradient-to-r from-blue-900/40 to-purple-900/40 border border-primary/30 rounded-xl p-8 text-center">
              <h2 className="text-2xl font-bold mb-4">Ready to Deploy?</h2>
              <p className="text-slate-300 mb-6">
                Check the main README for deployment instructions, or start the dashboard now.
              </p>
              <div className="flex gap-4 justify-center flex-wrap">
                <Link href="/dashboard">
                  <button className="btn-primary">Go to Dashboard</button>
                </Link>
                <a href="https://github.com" target="_blank" rel="noopener noreferrer" className="btn-secondary">
                  View on GitHub
                </a>
              </div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
