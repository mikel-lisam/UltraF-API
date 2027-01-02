import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App';
import { Providers } from './app/providers';
import './styles/globals.css';
import './styles/tokens.css';
import './styles/themes.css';
import './styles/layout.css';
import './styles/editor.css';
import './styles/responsive.css';

// When the production build is embedded under /studio/, BASE_URL is
// '/studio/' and the router must strip that prefix; in Vite dev it is '/'
// and no basename is needed.
const basename = import.meta.env.BASE_URL.replace(/\/$/, '') || undefined;

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode><BrowserRouter basename={basename}><Providers><App /></Providers></BrowserRouter></React.StrictMode>,
);
