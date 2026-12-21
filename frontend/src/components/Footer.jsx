import './Footer.css';

function Footer() {
  return (
    <footer className="site-footer">
      <span>
        CatElo (a variation of the standard Elo) ratings for the NBA, NFL and
        MLB
      </span>
      <span>
        Data from{' '}
        <a href="https://www.balldontlie.io" target="_blank" rel="noreferrer">
          balldontlie
        </a>
      </span>
      <a
        href="https://github.com/ciaranturner/sports-analytics"
        target="_blank"
        rel="noreferrer">
        GitHub
      </a>
    </footer>
  );
}

export default Footer;
