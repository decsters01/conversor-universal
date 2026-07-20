/**
 * Footer Component - Application footer
 */

import React from 'react';

/**
 * Footer component
 */
const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-slate-800/50 border-t border-slate-700 mt-auto">
      <div className="container mx-auto px-4 py-6">
        <div className="flex flex-col md:flex-row items-center justify-between space-y-4 md:space-y-0">
          {/* Copyright */}
          <div className="text-sm text-slate-400">
            <p>
              &copy; {currentYear} Conversor Universal. Todos os direitos reservados.
            </p>
          </div>

          {/* Links */}
          <div className="flex items-center space-x-6">
            <a
              href="#"
              className="text-sm text-slate-400 hover:text-slate-200 transition-colors"
            >
              Termos de Uso
            </a>
            <a
              href="#"
              className="text-sm text-slate-400 hover:text-slate-200 transition-colors"
            >
              Privacidade
            </a>
            <a
              href="#"
              className="text-sm text-slate-400 hover:text-slate-200 transition-colors"
            >
              Ajuda
            </a>
          </div>

          {/* Version */}
          <div className="text-xs text-slate-500">
            <p>v1.0.0</p>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
