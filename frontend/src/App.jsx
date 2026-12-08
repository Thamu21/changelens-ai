import { Component } from 'react';
import { createBrowserRouter, RouterProvider, Link } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Library from './pages/Library';
import DocumentDetail from './pages/DocumentDetail';
import Search from './pages/Search';
import Comparisons, { ComparisonDetail } from './pages/Comparisons';
import Analyses, { AnalysisDetail } from './pages/Analyses';
import Report from './pages/Report';
import Settings from './pages/Settings';

class ErrorBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() { return this.state.failed ? <div className="state-panel"><h1>The workspace could not render.</h1><p>Reload to reconnect. Your saved backend data is unchanged.</p><button className="btn btn-primary" onClick={() => location.reload()}>Reload workspace</button></div> : this.props.children; }
}
const router = createBrowserRouter([{ element: <Layout />, children: [
  { path: '/', element: <Dashboard /> }, { path: '/documents', element: <Library /> }, { path: '/documents/:id', element: <DocumentDetail /> },
  { path: '/search', element: <Search /> }, { path: '/comparisons', element: <Comparisons /> }, { path: '/comparisons/:id', element: <ComparisonDetail /> },
  { path: '/analyses', element: <Analyses /> }, { path: '/analyses/:id', element: <AnalysisDetail /> },
  { path: '/reports', element: <Analyses key="reports" reports /> }, { path: '/reports/:id', element: <Report /> }, { path: '/settings', element: <Settings /> },
  { path: '*', element: <div className="state-panel"><h1>Page not found</h1><Link to="/">Return to overview</Link></div> },
] }]);
export default function App() { return <ErrorBoundary><RouterProvider router={router} /></ErrorBoundary>; }
