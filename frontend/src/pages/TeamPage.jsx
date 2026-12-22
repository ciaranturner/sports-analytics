import { useState, useEffect } from 'react';
import { useParams, useSearchParams, Link } from 'react-router-dom';
import { getSeasons, getTeam } from '../lib/api.js';
import { LEAGUES } from '../lib/leagues.js';
import TeamHeader from '../components/TeamHeader.jsx';
import CatEloChart from '../components/CatEloChart.jsx';
import GameLog from '../components/GameLog.jsx';
import './TeamPage.css';

function TeamDetail({ league, abbreviation }) {
  const [searchParams] = useSearchParams();
  const season = searchParams.get('season');
  const [teamData, setTeamData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  useEffect(() => {
    getSeasons(league)
      .then((seasons) =>
        getTeam(league, season ?? seasons[seasons.length - 1], abbreviation),
      )
      .then((data) => setTeamData(data))
      .catch((error) => {
        console.error('Error fetching team data:', error);
        setError(true);
      })
      .finally(() => setLoading(false));
  }, [abbreviation, league, season]);

  if (loading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Could not load team</div>;
  }

  const { team, history } = teamData;

  return (
    <div className="team-page">
      <Link
        to={{ pathname: `/${league}`, search: searchParams.toString() }}
        className="back-button">
        ← Back to {LEAGUES[league].title}
      </Link>
      <TeamHeader league={league} team={team} />
      {history.length > 0 ? (
        <>
          <CatEloChart history={history} />
          <GameLog league={league} history={history} />
        </>
      ) : (
        <div className="no-data">No game history available</div>
      )}
    </div>
  );
}

function TeamPage({ league }) {
  const { abbreviation } = useParams();

  return (
    <TeamDetail
      key={abbreviation}
      league={league}
      abbreviation={abbreviation}
    />
  );
}

export default TeamPage;
