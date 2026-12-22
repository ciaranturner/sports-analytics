import { Link, useSearchParams } from 'react-router-dom';
import { formatCatelo, formatLongDate } from '../lib/format.js';
import { logoUrl } from '../lib/leagues.js';
import './GameLog.css';

const resultOf = (game) => {
  if (game.team_score > game.opponent_score) {
    return 'W';
  }
  if (game.team_score < game.opponent_score) {
    return 'L';
  }
  return 'T';
};

function GameLog({ league, history }) {
  const [searchParams] = useSearchParams();

  return (
    <div className="game-log">
      <h2>Games</h2>
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Opponent</th>
              <th>Result</th>
              <th>CatElo</th>
            </tr>
          </thead>
          <tbody>
            {[...history].reverse().map((game, index) => (
              <tr key={index}>
                <td className="game-date">{formatLongDate(game.date)}</td>
                <td className="game-opponent">
                  <Link
                    to={{
                      pathname: `/${league}/team/${game.opponent}`,
                      search: searchParams.toString(),
                    }}>
                    <span className="game-location">
                      {game.home ? 'vs' : '@'}
                    </span>
                    <img
                      src={logoUrl(league, game.opponent)}
                      alt={`${game.opponent} logo`}
                    />
                    {game.opponent}
                  </Link>
                </td>
                <td>
                  <span className={`game-result result-${resultOf(game)}`}>
                    {resultOf(game)}
                  </span>
                  {game.team_score}–{game.opponent_score}
                </td>
                <td className="game-catelo">{formatCatelo(game.catelo)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default GameLog;
