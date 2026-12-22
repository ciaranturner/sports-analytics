import { NavLink } from 'react-router-dom';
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
            <NavLink key={league} to={`/${league}`}>
              {league.toUpperCase()}
            </NavLink>
          ))}
        </div>
      </nav>
    </header>
  );
}

export default Nav;
