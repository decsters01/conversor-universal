/**
 * Main Application Component - Conversor Universal
 */

import React, { Suspense, lazy } from 'react';
import { HashRouter as Router, Routes, Route } from 'react-router-dom';

// Layout components
import Header from './components/layout/Header';
import Footer from './components/layout/Footer';

// Loading component
const Loading = () => (
  <div className="flex items-center justify-center min-h-[60vh]">
    <div className="text-center">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
      <p className="text-slate-400">Loading...</p>
    </div>
  </div>
);

// Lazy load pages
const Home = lazy(() => import('./pages/Home'));
const Results = lazy(() => import('./pages/Results'));
const ConversionHistory = lazy(() => import('./pages/ConversionHistory'));

/**
 * Main App component
 *
 * HashRouter is required for Electron production (loadFile → file://).
 * BrowserRouter only works with http:// (npm start / hosted SPA).
 */
const App: React.FC = () => {
  return (
    <Router>
      <div className="min-h-screen flex flex-col bg-slate-900">
        {/* Header */}
        <Header />

        {/* Main Content */}
        <main className="flex-1 container mx-auto px-4 py-8">
          <Suspense fallback={<Loading />}>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/results/:conversionId" element={<Results />} />
              <Route path="/history" element={<ConversionHistory />} />
            </Routes>
          </Suspense>
        </main>

        {/* Footer */}
        <Footer />
      </div>
    </Router>
  );
};

export default App;
