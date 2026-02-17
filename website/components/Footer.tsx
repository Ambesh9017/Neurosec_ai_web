export default function Footer() {
  return (
    <footer className="border-t border-dark-border bg-dark-card/50 py-12 mt-20">
      <div className="container">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          <div>
            <h3 className="font-bold text-lg mb-4">NeuroSec AI</h3>
            <p className="text-slate-400 text-sm">Hybrid cyber incident response and neuro-adaptive insider threat detection.</p>
          </div>
          <div>
            <h4 className="font-semibold mb-3">Product</h4>
            <ul className="space-y-2 text-sm text-slate-400">
              <li><a href="/#features" className="hover:text-slate-300">Features</a></li>
              <li><a href="/#about" className="hover:text-slate-300">About</a></li>
              <li><a href="/dashboard" className="hover:text-slate-300">Dashboard</a></li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-3">Resources</h4>
            <ul className="space-y-2 text-sm text-slate-400">
              <li><a href="#" className="hover:text-slate-300">Documentation</a></li>
              <li><a href="#" className="hover:text-slate-300">API Reference</a></li>
              <li><a href="#" className="hover:text-slate-300">Blog</a></li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-3">Legal</h4>
            <ul className="space-y-2 text-sm text-slate-400">
              <li><a href="#" className="hover:text-slate-300">Privacy</a></li>
              <li><a href="#" className="hover:text-slate-300">Terms</a></li>
              <li><a href="#" className="hover:text-slate-300">Security</a></li>
            </ul>
          </div>
        </div>
        <div className="border-t border-dark-border pt-8 flex items-center justify-between text-sm text-slate-400">
          <p>&copy; 2026 NeuroSec AI. All rights reserved.</p>
          <p>Built with Next.js + React</p>
        </div>
      </div>
    </footer>
  );
}
