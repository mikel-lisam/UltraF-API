import { Route, Routes } from 'react-router-dom';
import { DashboardPage } from '../pages/DashboardPage';
import { ExplorerPage } from '../pages/ExplorerPage';
import { ClientPage } from '../pages/ClientPage';
import { CollectionsPage } from '../pages/CollectionsPage';
import { EnvironmentsPage } from '../pages/EnvironmentsPage';
import { TestsPage } from '../pages/TestsPage';
import { VisualBuilderPage } from '../pages/VisualBuilderPage';
import { PerformancePage } from '../pages/PerformancePage';
import { RealtimePage } from '../pages/RealtimePage';
import { ObservatoryPage } from '../pages/ObservatoryPage';
import { RunsPage } from '../pages/RunsPage';
import { ReportsPage } from '../pages/ReportsPage';
import { WebSocketPage } from '../pages/WebSocketPage';
import { SchemasPage } from '../pages/SchemasPage';
import { RoutesPage } from '../pages/RoutesPage';
import { HistoryPage } from '../pages/HistoryPage';
import { ActivityPage } from '../pages/ActivityPage';
import { LogsPage } from '../pages/LogsPage';
import { SettingsPage } from '../pages/SettingsPage';
import { NotFoundPage } from '../pages/NotFoundPage';

export function AppRouter() {
  return <Routes>
    <Route path="/" element={<DashboardPage />} />
    <Route path="/explorer" element={<ExplorerPage />} />
    <Route path="/client" element={<ClientPage />} />
    <Route path="/collections" element={<CollectionsPage />} />
    <Route path="/environments" element={<EnvironmentsPage />} />
    <Route path="/tests" element={<TestsPage />} />
    <Route path="/visual-builder" element={<VisualBuilderPage />} />
    <Route path="/performance" element={<PerformancePage />} />
    <Route path="/realtime" element={<RealtimePage />} />
    <Route path="/observatory" element={<ObservatoryPage />} />
    <Route path="/runs" element={<RunsPage />} />
    <Route path="/reports" element={<ReportsPage />} />
    <Route path="/websocket" element={<WebSocketPage />} />
    <Route path="/schemas" element={<SchemasPage />} />
    <Route path="/routes" element={<RoutesPage />} />
    <Route path="/history" element={<HistoryPage />} />
    <Route path="/activity" element={<ActivityPage />} />
    <Route path="/logs" element={<LogsPage />} />
    <Route path="/settings" element={<SettingsPage />} />
    <Route path="*" element={<NotFoundPage />} />
  </Routes>;
}
