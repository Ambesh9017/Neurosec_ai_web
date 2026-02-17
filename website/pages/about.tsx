import Head from 'next/head';
import Header from '@/components/Header';
import Footer from '@/components/Footer';

export default function About() {
  return (
    <>
      <Head>
        <title>About - NeuroSec AI</title>
      </Head>

      <Header />

      <main className="min-h-screen py-12">
        <div className="container max-w-4xl">
          <h1 className="text-4xl font-bold mb-8">About NeuroSec AI</h1>

          <div className="space-y-8">
            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">What is NeuroSec AI?</h2>
              <p className="text-slate-400 leading-relaxed">
                NeuroSec AI is a cutting-edge cybersecurity platform that revolutionizes incident response by combining traditional cyber threat analysis with neuro-cognitive anomaly detection. It represents a breakthrough in insider threat detection by analyzing EEG signals from privileged users alongside traditional security logs.
              </p>
            </section>

            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">The Challenge</h2>
              <p className="text-slate-400 leading-relaxed mb-4">
                Traditional security tools focus solely on analyzing logs and network traffic. However, insider threats often manifest through behavioral anomalies that precede malicious technical actions. By the time malicious activity appears in logs, the damage may already be done.
              </p>
              <p className="text-slate-400 leading-relaxed">
                NeuroSec AI adds a cognitive dimension to threat detection, identifying stress patterns and neuro-cognitive anomalies that may indicate malicious intent before technical manifestation.
              </p>
            </section>

            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Our Solution</h2>
              <div className="space-y-4 text-slate-400">
                <div className="flex gap-4">
                  <div className="text-2xl flex-shrink-0">🔬</div>
                  <div>
                    <h3 className="font-semibold text-white mb-1">Advanced Analytics</h3>
                    <p>Multi-algorithm anomaly detection combining anomaly scores with behavioral pattern analysis.</p>
                  </div>
                </div>
                <div className="flex gap-4">
                  <div className="text-2xl flex-shrink-0">🧬</div>
                  <div>
                    <h3 className="font-semibold text-white mb-1">Neuro Integration</h3>
                    <p>First-ever integration of EEG-based cognitive anomaly detection in enterprise security.</p>
                  </div>
                </div>
                <div className="flex gap-4">
                  <div className="text-2xl flex-shrink-0">🔐</div>
                  <div>
                    <h3 className="font-semibold text-white mb-1">Privacy First</h3>
                    <p>100% offline operation. No cloud communication. Data never leaves your infrastructure.</p>
                  </div>
                </div>
                <div className="flex gap-4">
                  <div className="text-2xl flex-shrink-0">⚙️</div>
                  <div>
                    <h3 className="font-semibold text-white mb-1">Modular Architecture</h3>
                    <p>Easy to integrate with existing security infrastructure. Flexible deployment options.</p>
                  </div>
                </div>
              </div>
            </section>

            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Technology Stack</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-semibold text-blue-400 mb-3">Backend</h3>
                  <ul className="space-y-2 text-slate-400">
                    <li>• Python 3.10+</li>
                    <li>• FastAPI</li>
                    <li>• Machine Learning: scikit-learn, PyOD</li>
                    <li>• Time-Series: tsfresh</li>
                    <li>• Data Processing: Pandas, NumPy</li>
                    <li>• Search: Elasticsearch</li>
                  </ul>
                </div>
                <div>
                  <h3 className="font-semibold text-blue-400 mb-3">Frontend</h3>
                  <ul className="space-y-2 text-slate-400">
                    <li>• Next.js 14</li>
                    <li>• React 18</li>
                    <li>• TypeScript</li>
                    <li>• Tailwind CSS</li>
                    <li>• Recharts</li>
                    <li>• Axios</li>
                  </ul>
                </div>
              </div>
            </section>

            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Key Innovations</h2>
              <ol className="space-y-4 text-slate-400">
                <li className="flex gap-4">
                  <span className="flex-shrink-0 font-bold text-primary">1.</span>
                  <span>
                    <strong>Multi-Modal Threat Detection</strong>: Combines cyber and neuro-cognitive signals for superior threat identification.
                  </span>
                </li>
                <li className="flex gap-4">
                  <span className="flex-shrink-0 font-bold text-primary">2.</span>
                  <span>
                    <strong>Intelligent Fusion Scoring</strong>: Proprietary algorithm combines multiple threat indicators into a single fidelity score.
                  </span>
                </li>
                <li className="flex gap-4">
                  <span className="flex-shrink-0 font-bold text-primary">3.</span>
                  <span>
                    <strong>Attack Chain Visualization</strong>: Automatically identifies and visualizes lateral movement and exfiltration.
                  </span>
                </li>
                <li className="flex gap-4">
                  <span className="flex-shrink-0 font-bold text-primary">4.</span>
                  <span>
                    <strong>Autonomous Playbook Generation</strong>: Uses local LLMs to generate customized incident response steps.
                  </span>
                </li>
                <li className="flex gap-4">
                  <span className="flex-shrink-0 font-bold text-primary">5.</span>
                  <span>
                    <strong>Zero External Dependencies</strong>: Complete offline operation for maximum security and compliance.
                  </span>
                </li>
              </ol>
            </section>

            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Use Cases</h2>
              <div className="space-y-4">
                {[
                  {
                    title: 'Insider Threat Detection',
                    desc: 'Identify employees or contractors planning malicious activities through neuro-cognitive analysis.'
                  },
                  {
                    title: 'Incident Response',
                    desc: 'Correlate events across multiple sources to reconstruct attack chains and identify attack paths.'
                  },
                  {
                    title: 'Compliance & Audit',
                    desc: 'Generate audit trails and automated response playbooks for regulatory compliance.'
                  },
                  {
                    title: 'Security Operations',
                    desc: 'Reduce alert fatigue with intelligent fidelity ranking and multi-source correlation.'
                  },
                ].map((item, i) => (
                  <div key={i} className="flex gap-4">
                    <div className="text-xl">→</div>
                    <div>
                      <h3 className="font-semibold text-white mb-1">{item.title}</h3>
                      <p className="text-slate-400 text-sm">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </section>

            <section className="card">
              <h2 className="text-2xl font-semibold mb-4">Privacy & Security</h2>
              <div className="space-y-3 text-slate-400">
                <p>✓ All data processing occurs locally on your infrastructure</p>
                <p>✓ No external API calls or cloud communication</p>
                <p>✓ Compliant with security regulations (HIPAA, GDPR, SOC 2)</p>
                <p>✓ Supports air-gapped and isolated deployments</p>
                <p>✓ Comprehensive audit logging</p>
              </div>
            </section>
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}
