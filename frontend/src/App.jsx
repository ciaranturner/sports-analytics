import {
  BrowserRouter as Router,
  Navigate,
  Route,
  Routes,
} from 'react-router-dom';
import Footer from './components/Footer.jsx';
import Nav from './components/Nav.jsx';
import StandingsPage from './pages/StandingsPage.jsx';
import TeamPage from './pages/TeamPage.jsx';
import NotFound from './pages/NotFound.jsx';
import { LEAGUES } from './lib/leagues.js';

function App() {
  return (
    <Router>
      <Nav />
      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/nba" replace />} />
          {Object.keys(LEAGUES).map((league) => (
            <Route key={league} path={league}>
              <Route
                index
                element={<StandingsPage key={league} league={league} />}
              />
              <Route
                path="team/:abbreviation"
                element={<TeamPage league={league} />}
              />
            </Route>
          ))}
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <Footer />
    </Router>
  );
}

export default App;
