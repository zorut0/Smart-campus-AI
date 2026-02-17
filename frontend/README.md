# Smart Campus AI - Frontend

React-based frontend for the Smart Campus AI monitoring system.

## Features

- **Dashboard**: Overview of all monitoring systems
- **People Detection**: Real-time people counting and monitoring
- **Emotion Analysis**: Live emotion detection and distribution
- **Entry/Exit Tracking**: Monitor entries, exits, and occupancy
- **Crowd Prediction**: LSTM-based crowd forecasting
- **RL Optimizer**: Reinforcement learning for resource optimization

## Tech Stack

- React 18
- Vite
- React Router DOM
- Tailwind CSS
- Axios

## Getting Started

### Installation

```bash
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Build

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/      # Reusable components
│   ├── pages/           # Page components
│   ├── App.jsx          # Main app component
│   ├── main.jsx         # Entry point
│   └── index.css        # Global styles
├── index.html
├── package.json
└── vite.config.js       # Vite configuration
```

## API Integration

The frontend is configured to proxy API requests to the backend server running on `http://localhost:8000`. WebSocket connections are also supported for real-time updates.
