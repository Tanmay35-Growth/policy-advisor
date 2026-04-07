/**
 * Main Entry Point for React Application
 * 
 * This file bootstraps the React app and mounts it to the DOM.
 * It's the first JavaScript file that runs when the page loads.
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'

// Mount the React app to the #root div in index.html
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
