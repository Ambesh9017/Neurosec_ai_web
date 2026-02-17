import Head from 'next/head';
import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';

export default function Home() {
  return (
    <>
      <Head>
        <title>NeuroSec AI - Hybrid Cyber Incident Response</title>
        <meta name="description" content="Advanced cybersecurity incident response with neuro-adaptive insider threat detection" />
      </Head>

      <Header />

      <main className="min-h-screen">
        {/* Hero Section */}
        <section className="py-20 lg:py-32">
          <div className="container">
            <div className="max-w-4xl mx-auto text-center">
              <h1 className="text-5xl lg:text-6xl font-bold mb-6 leading-tight">
                Hybrid <span className="gradient-text">Cyber Incident Response</span>
                <br />
                with Neuro-Adaptive Detection
              </h1>
              <p className="text-xl text-slate-400 mb-8 leading-relaxed">
                NeuroSec AI combines advanced cyber threat analysis with EEG-based cognitive anomaly detection
                for unprecedented insider threat protection. 100% offline. Zero external dependencies.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Link href="/dashboard">
                  <button className="btn-primary text-lg px-8 py-3">
                    Launch Dashboard
                  </button>
                </Link>
                <a href="#features" className="btn-secondary text-lg px-8 py-3">
                  Learn More
                </a>
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section id="features" className="py-20 border-t border-dark-border">
          <div className="container">
            <h2 className="text-4xl font-bold text-center mb-16">Powerful Features</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {/* Feature 1 */}
              <div className="card">
                <div className="text-4xl mb-4">🔍</div>
                <h3 className="text-xl font-semibold mb-3">Multi-Source Threat Detection</h3>
                <p className="text-slate-400">
                  Aggregates and analyzes logs from SIEM, EDR, authentication systems, firewalls, and more.
                </p>
              </div>

              {/* Feature 2 */}
              <div className="card">
                <div className="text-4xl mb-4">🧠</div>
                <h3 className="text-xl font-semibold mb-3">Neuro-Cognitive Analysis</h3>
                <p className="text-slate-400">
                  Detects insider threats using EEG signals and cognitive anomaly patterns for privileged users.
                </p>
              </div>

              {/* Feature 3 */}
              <div className="card">
                <div className="text-4xl mb-4">⚡</div>
                <h3 className="text-xl font-semibold mb-3">Intelligent Fusion</h3>
                <p className="text-slate-400">
                  Combines cyber and neuro-cognitive scores for adaptive, multi-layered threat assessment.
                </p>
              </div>

              {/* Feature 4 */}
              <div className="card">
                <div className="text-4xl mb-4">🎯</div>
                <h3 className="text-xl font-semibold mb-3">Anomaly Detection</h3>
                <p className="text-slate-400">
                  Advanced ML algorithms: Isolation Forest, LOF, AutoEncoder, and PyOD ensemble scoring.
                </p>
              </div>

              {/* Feature 5 */}
              <div className="card">
                <div className="text-4xl mb-4">📊</div>
                <h3 className="text-xl font-semibold mb-3">Attack Graph Analysis</h3>
                <p className="text-slate-400">
                  Visualizes lateral movement, data exfiltration, and complex attack chains automatically.
                </p>
              </div>

              {/* Feature 6 */}
              <div className="card">
                <div className="text-4xl mb-4">🤖</div>
                <h3 className="text-xl font-semibold mb-3">Automated Playbooks</h3>
                <p className="text-slate-400">
                  Generates incident response playbooks using local LLMs. No cloud, fully offline.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* Architecture Section */}
        <section id="about" className="py-20 border-t border-dark-border">
          <div className="container">
            <h2 className="text-4xl font-bold mb-12 text-center">System Architecture</h2>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
              <div>
                <h3 className="text-2xl font-semibold mb-6">Complete Pipeline</h3>
                <div className="space-y-4">
                  {[
                    { title: 'Ingestion', desc: 'Multi-source log parsing and aggregation' },
                    { title: 'Preprocessing', desc: 'Feature extraction and time-series analysis' },
                    { title: 'Anomaly Detection', desc: 'ML-based threat identification' },
                    { title: 'Correlation', desc: 'Event linking and attack chain analysis' },
                    { title: 'Ranking', desc: 'Fidelity scoring with multiple factors' },
                    { title: 'Neuro-Adaptive', desc: 'EEG-based cognitive anomaly detection' },
                  ].map((item, i) => (
                    <div key={i} className="flex gap-4">
                      <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center flex-shrink-0 text-primary font-bold">
                        {i + 1}
                      </div>
                      <div>
                        <h4 className="font-semibold">{item.title}</h4>
                        <p className="text-slate-400 text-sm">{item.desc}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="card bg-gradient-to-br from-blue-900/20 to-purple-900/20">
                <h3 className="text-2xl font-semibold mb-6">Key Capabilities</h3>
                <ul className="space-y-3">
                  {[
                    'Real-time incident detection and correlation',
                    '100% offline operation - no cloud dependencies',
                    'Multi-layered threat scoring (cyber + neuro)',
                    'Automated incident response playbooks',
                    'Attack graph visualization and analysis',
                    'Privilege escalation detection',
                    'Data exfiltration pattern recognition',
                    'Lateral movement tracking',
                  ].map((item, i) => (
                    <li key={i} className="flex items-center gap-3">
                      <span className="text-green-400">✓</span>
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 border-t border-dark-border">
          <div className="container">
            <div className="bg-gradient-to-r from-blue-900/40 to-purple-900/40 border border-primary/30 rounded-xl p-12 text-center">
              <h2 className="text-3xl font-bold mb-4">Ready to Enhance Your Security?</h2>
              <p className="text-slate-300 mb-8 max-w-2xl mx-auto">
                Access the interactive dashboard to analyze incidents, view threat intelligence,
                and generate automated response playbooks.
              </p>
              <Link href="/dashboard">
                <button className="btn-primary text-lg px-8 py-3">
                  Go to Dashboard
                </button>
              </Link>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </>
  );
}
