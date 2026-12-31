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

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode><BrowserRouter><Providers><App /></Providers></BrowserRouter></React.StrictMode>,
);
