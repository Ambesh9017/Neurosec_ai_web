import Link from 'next/link';
import { useRouter } from 'next/router';

interface HeaderProps {
  showNav?: boolean;
}

export default function Header({ showNav = true }: HeaderProps) {
  const router = useRouter();

  const isActive = (path: string) => router.pathname === path;

  return (
    <header className="border-b border-dark-border bg-dark-card/50 backdrop-blur-sm sticky top-0 z-50">
      <div className="container py-4 flex items-center justify-between">
        <Link href="/">
          <div className="flex items-center space-x-2 cursor-pointer">
            <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-lg"></div>
            <span className="font-bold text-lg gradient-text">NeuroSec AI</span>
          </div>
        </Link>

        {showNav && (
          <nav className="hidden md:flex items-center space-x-8">
            <Link href="/">
              <span className={`font-medium transition-colors ${isActive('/') ? 'text-primary' : 'text-slate-400 hover:text-slate-300'}`}>
                Home
              </span>
            </Link>
            <Link href="/dashboard">
              <span className={`font-medium transition-colors ${isActive('/dashboard') ? 'text-primary' : 'text-slate-400 hover:text-slate-300'}`}>
                Dashboard
              </span>
            </Link>
            <Link href="/docs">
              <span className={`font-medium transition-colors ${isActive('/docs') ? 'text-primary' : 'text-slate-400 hover:text-slate-300'}`}>
                Docs
              </span>
            </Link>
            <Link href="/about">
              <span className={`font-medium transition-colors ${isActive('/about') ? 'text-primary' : 'text-slate-400 hover:text-slate-300'}`}>
                About
              </span>
            </Link>
          </nav>
        )}

        <div className="flex items-center space-x-4">
          <a href="https://github.com" target="_blank" rel="noopener noreferrer" className="text-slate-400 hover:text-slate-300">
            <span className="text-sm">GitHub</span>
          </a>
        </div>
      </div>
    </header>
  );
}
