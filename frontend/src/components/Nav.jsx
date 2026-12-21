import { Link } from 'react-router-dom';
import { LEAGUES } from '../lib/leagues.js';
import './Nav.css';

function Nav() {
  return (
    <header>
      <nav className="main-nav">
        <div className="logo">
          <img src="/simplelogo.png" alt="Sports Analytics Platform" />
        </div>
        <div className="nav-links">
          {Object.keys(LEAGUES).map((league) => (
            <Link key={league} to={`/${league}`}>
              {league.toUpperCase()}
            </Link>
          ))}
        </div>
      </nav>
    </header>
  );
}

export default Nav;
