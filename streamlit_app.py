import streamlit as st
import altair as alt
import pandas as pd

st.title('Superstar Led or a Sum of its Parts? How NBA Teams Split Their Responsibilities in the 2015-16 Season')
st.caption('Jayha Kim')

# loading in data
logs = pd.read_csv('data/nba_player_gamelogs_2015_16.csv')
logs = logs[logs['GAME_ID'].astype(str).str.startswith('2')] #only keeping regular season games
teams = pd.read_csv('data/nba_teams_2015_16.csv')
advanced = pd.read_csv('data/nba_players_advanced_2015_16.csv')

# adding each player's game logs by team to account for traded players
players = logs.groupby(['TEAM_ID', 'TEAM_ABBREVIATION', 'PLAYER_NAME'])[['PTS', 'AST', 'REB']].sum().reset_index()

# counting how many games each player played for their team(s)
games = logs.groupby(['TEAM_ID', 'PLAYER_NAME'])['GAME_ID'].count().reset_index()
games = games.rename(columns={'GAME_ID': 'GP'})
players = players.merge(games, on=['TEAM_ID', 'PLAYER_NAME'])

# each player's per game averages and share of team totals 
for stat in ['PTS', 'AST', 'REB']:
  players[stat + '_PG'] = players[stat] / players['GP']
  team_total = players.groupby('TEAM_ABBREVIATION')[stat].transform('sum')
  players[stat + '_SHARE'] = players[stat] / team_total

# adding team names and win totals
players = players.merge(teams[['TEAM_ID', 'TEAM_NAME', 'W', 'L']], on='TEAM_ID')

st.write("""Ball dominant superstars or well rounded teams? People love to argue about what actually wins games, and this article 
         uses data from the 2015-16 NBA Season to look at how each time split up its scoring responsibilities, and how those
         splits actually contributed to winning. """)
st.write("""I chose to go with the 2015-16 season because I believe it was when the league really started to see a disparity in
         how teams were built. The Golden State Warriors broke the regular season wins record by one game, totalling an 
         unparalelled 73 wins, but the San Antonio Spurs also trailed closely behind at an impressive 67 wins with a relatively
         less ball dominant player strategy. I believe this season also marks the shift to three-pointer dominant era that has shaped
         how NBA teams strategize to this day, though it is important to note that this was not a sudden shift. This is also one of 
         my favorite NBA seasons and one of the first where I was heavily invested into the conversations and analyses on the 
         statistics, so I thought it would be fitting to explore it further. The main dataset contains 26,078 rows, one for each player in each regular season game. It covers all 30 teams and
         1,230 games.""")

st.divider()

# viz 1
st.subheader('Pick a Team: Who Scored the Points?')
st.write("""Select a team from the dropdown menu. The chart will show how many points per game each of the team's top 10 scorers 
         averaged. Teams with one or two bars much longer than the rest show that they leaned heavily on those stars, while teams
         that have many bars with more similar lengths spread their scoring responsibilities out. You can change which statistic
         is shown to see how assists and rebounds are distributed as well. Hover over a bar to see that player's share of their
         team's season total. Your selected team will also be highlited in the charts further down the analysis.""")

team_names = sorted(players['TEAM_NAME'].unique())
selected_team = st.selectbox('Select a team:', options=team_names,
                             index=team_names.index('Golden State Warriors'))

stat_options = {
  'Points': 'PTS',
  'Assists': 'AST',
  'Rebounds': 'REB',
}
selected_stat = st.selectbox('Select a statistic:', options=list(stat_options.keys()))
stat_column = stat_options[selected_stat]

team_players = players[players['TEAM_NAME'] == selected_team]
team_players = team_players.sort_values(stat_column, ascending=False).head(10)
team_wins = teams.loc[teams['TEAM_NAME'] == selected_team, 'W'].iloc[0]
team_losses = teams.loc[teams['TEAM_NAME'] == selected_team, 'L'].iloc[0]

team_chart = alt.Chart(team_players).mark_bar(color='#1f77b4').encode(
  y=alt.Y('PLAYER_NAME:N', sort='-x', title='Player'),
  x=alt.X(f'{stat_column}_PG:Q', title=f'{selected_stat} per Game'),
  tooltip=[
    alt.Tooltip('PLAYER_NAME:N', title='Player'),
    alt.Tooltip('GP:Q', title='Games Played'),
    alt.Tooltip(f'{stat_column}_PG:Q', title=f'{selected_stat} per Game', format='.1f'),
    alt.Tooltip(f'{stat_column}_SHARE:Q', title='Share of Team Total', format='.1%')
  ]
).properties(
  title=f'{selected_team} ({team_wins}-{team_losses}): {selected_stat} per Game (Top 10)',
  height=400
)

st.altair_chart(team_chart, use_container_width=True)

st.write("""Go through a few of your favorite teams to see how they compare. Stephen Curry of the Golden State Warriors averaged a 
         league leading 30.1 points per game, 8 more than the second leading scorer of his team, and scored 25.2% of the team's points
         The Houston Rocket's offense' leaned on their superstar even more, with James Harden averaging 29.0 points per game and scoring
         27.2% of their points, the highest share of any player in the league. Compare these with the Spurs, whose top scorer scored
         17.9% of the team's points. It is worth nothing that players out for an extended duration may have high points per game
         stats but lower point totals for their team.""")

st.divider()

# viz 2
st.subheader('All 30 Teams Side by Side')
st.write("""Now let's compare which teams had the most dominant scorerss. This chart shows the highest point per game average on 
         each time, counting players who played at least half of the season. Teams near the top had the top scoring stars, while 
         those near the bottom had no one player who dominated in scoring. Hover over a bar to see that player's share of the 
         team's points. The team selected above will be highlighted.""")

# highest scorers per game, at least half season played
top_ppg = players[players['GP'] >= 41]
top_ppg = top_ppg.sort_values('PTS_PG', ascending=False).drop_duplicates('TEAM_ABBREVIATION')
top_ppg = top_ppg.copy()
top_ppg['Selected'] = 'Other teams'
top_ppg.loc[top_ppg['TEAM_NAME'] == selected_team, 'Selected'] = selected_team

# top scorers by point totals
top_scorers = players.sort_values('PTS_SHARE', ascending=False).drop_duplicates('TEAM_ABBREVIATION')
top_scorers['Selected'] = 'Other teams'
top_scorers.loc[top_scorers['TEAM_NAME'] == selected_team, 'Selected'] = selected_team

all_teams_chart = alt.Chart(top_ppg).mark_bar().encode(
  y=alt.Y('TEAM_NAME:N', sort='-x', title='Team', axis=alt.Axis(labelLimit=0, labelOverlap=False, labelFontSize=13)),
  x=alt.X('PTS_PG:Q', title="Top Scorer's Points per Game"),
  color=alt.Color(
    'Selected:N',
    scale=alt.Scale(
      domain=[selected_team, 'Other teams'],
      range=['#ff7f0e', '#1f77b4']),
    title='Team'),
  tooltip=[
    alt.Tooltip('TEAM_NAME:N', title='Team'),
    alt.Tooltip('PLAYER_NAME:N', title='Top Scorer'),
    alt.Tooltip('GP:Q', title='Games Played'),
    alt.Tooltip('PTS_PG:Q', title='Points per Game', format='.1f'),
    alt.Tooltip('PTS_SHARE:Q', title='Share of Team Points', format='.1%'),
    alt.Tooltip('W:Q', title='Wins')
  ]
).properties(
  title="Top Scorer's Points per Game, All 30 Teams",
  height=1000
)

st.altair_chart(all_teams_chart, use_container_width=True)

st.write("""Lined up together, the stars of the league stand out, with Curry, Harden, and Durant at the top. It is apparent that 
         not all teams have players who are capable of scoring at high volumes, or at the very least, do not organize their 
         offenses to allow players to dominate scoring. This raises the question: Do teams who heavily rely on their top scorers 
         or more balanced teams win more games?""")

st.divider()

# viz 3
st.subheader('Does Balance Lead to Winning?')
st.write("""This scatter plot puts the share of each team's points scored by its top scorer by point total on the x-axis and the 
        team's total wins on the y-axis. If balanced scoring led to winning, we would expect that the dots on the left side would 
        sit higher than the dots on the right. Hover over a dot to see which team it is.""")

balance_chart = alt.Chart(top_scorers).mark_circle(size=120).encode(
  x=alt.X('PTS_SHARE:Q', title="Top Scorer's Share of Team Points", axis=alt.Axis(format='.0%'),
          scale=alt.Scale(domain=[0.10, 0.30])),
  y=alt.Y('W:Q', title='Wins (out of 82 games)'),
  color=alt.Color(
    'Selected:N',
    scale=alt.Scale(
      domain=[selected_team, 'Other teams'],
      range=['#ff7f0e', '#1f77b4']),
    title='Team'),
  tooltip=[
    alt.Tooltip('TEAM_NAME:N', title='Team'),
    alt.Tooltip('PLAYER_NAME:N', title='Top Scorer'),
    alt.Tooltip('PTS_SHARE:Q', title='Share of Team Points', format='.1%'),
    alt.Tooltip('W:Q', title='Wins'),
    alt.Tooltip('L:Q', title='Losses')
  ]
).properties(
  title="Top Scorer's Share of Points vs Team Wins"
).interactive()

st.altair_chart(balance_chart, use_container_width=True)

st.write("""The plot might not be what you expect. Teams whose top scorer took a bigger share of the
         points actually tended to win more games. The five most balanced teams were the 76ers (10 wins),
         Suns (23), Memphis Grizzlies (42), Nuggets (33), and Magic (35), and four of them finished with losing records. A big
         part of the reason is that a team's scoring often looks balanced simply because it has no star at all. Still, the Spurs
         show that it is not a rule, winning 67 games with a top scorer share below 18%, while the Rockets had the most star-heavy
         scoring in the league and finished with a record of 41-41.""")

st.divider()

# viz 4
st.subheader('Who Does What?')
st.write("""Scoring is not the only way players can carry teams. Some players dominate on offense by passing, while others control the
        paint with rebouding. This charts serves to show the shares of each of your selected team's top players in points, assists, 
        and rebounding.""")

who_does_what = players[players['TEAM_NAME'] == selected_team]
who_does_what = who_does_what.sort_values('PTS', ascending=False).head(8)
who_does_what = who_does_what.melt(
  id_vars=['PLAYER_NAME'],
  value_vars=['PTS_SHARE', 'AST_SHARE', 'REB_SHARE'],
  var_name='Stat',
  value_name='Share'
)
who_does_what['Stat'] = who_does_what['Stat'].replace({
  'PTS_SHARE': 'Points',
  'AST_SHARE': 'Assists',
  'REB_SHARE': 'Rebounds',
})

who_chart = alt.Chart(who_does_what).mark_bar().encode(
  y=alt.Y('PLAYER_NAME:N', title='Player', sort=None),
  x=alt.X('Share:Q', title='Share of Team Total', axis=alt.Axis(format='.0%')),
  color=alt.Color(
    'Stat:N',
    scale=alt.Scale(
      domain=['Points', 'Assists', 'Rebounds'],
      range=['#1f77b4', '#ff7f0e', '#2ca02c']),
    title='Statistic'),
  yOffset=alt.YOffset('Stat:N', sort=['Points', 'Assists', 'Rebounds']),
  tooltip=[
    alt.Tooltip('PLAYER_NAME:N', title='Player'),
    alt.Tooltip('Stat:N', title='Statistic'),
    alt.Tooltip('Share:Q', title='Share of Team', format='.1%')
  ]
).properties(
  title=f'{selected_team}: Share of Team Points, Assists, and Rebounds (Top 8 Scorers)',
  height=500
)

st.altair_chart(who_chart, use_container_width=True)

st.write("""Including assists and rebounds into our analysis shows that while some teams may look more balanced in scoring, they still
        had players contributing strongly in one part of the game. Russell Westbrook handed out 44.3% of the Oklahoma City Thunder's
        assists, the highest share in the league, even though Kevin Durant was their top scorer. Andre Drummond totaled 31.5% of the
        Detroit Piston's rebounds, and DeAndre Jordan grabbed 30.7 of the LA CLipper's.""")

st.divider()

# viz 5
st.subheader('Usage vs Efficiency: Taking Shots vs Making Them')
st.write("""Being a team's main scorer only helps if all the shots that they are taking are going in. This last chart uses two advanced 
        statistics, usage rate, which is the percentage of a team's plays that end with that player shooting, getting to the free throw line, or
         turning the ball over while they are on the court, and true shooting percentage, which measures how efficiently a player scores, counting
         2-pointers, 3-pointers, and free throws. It shows the two players with the highest usage rate on each team (60 players in total), 
         counting only players who played at least 41 games and averaged at least 20 minutes per game. The dashed lines mark the average for this group, 
         and players from the team you selected are shown as larger orange points. Hover over a point to see who it is, 
         scroll to zoom in on a crowded area, and click and drag to move around.""")

usage = advanced[(advanced['GP'] >= 41) & (advanced['MIN'] >= 20)]
usage = usage.sort_values('USG_PCT', ascending=False).groupby('TEAM_ABBREVIATION').head(2)
usage = usage.copy()
selected_abbr = players.loc[players['TEAM_NAME'] == selected_team, 'TEAM_ABBREVIATION'].iloc[0]
usage['Selected'] = 'Other teams'
usage.loc[usage['TEAM_ABBREVIATION'] == selected_abbr, 'Selected'] = selected_team

usage_base = alt.Chart(usage).encode(
  x=alt.X('USG_PCT:Q', title='Usage Rate', axis=alt.Axis(format='.0%'),
          scale=alt.Scale(domain=[0.17, 0.37])),
  y=alt.Y('TS_PCT:Q', title='True Shooting Percentage', axis=alt.Axis(format='.0%'),
          scale=alt.Scale(domain=[0.42, 0.69])),
  color=alt.Color(
    'Selected:N',
    scale=alt.Scale(
      domain=[selected_team, 'Other teams'],
      range=['#ff7f0e', '#1f77b4']),
    title='Team',
    legend=alt.Legend(orient='top')), # put on top for better readability
  tooltip=[
    alt.Tooltip('PLAYER_NAME:N', title='Player'),
    alt.Tooltip('TEAM_ABBREVIATION:N', title='Team'),
    alt.Tooltip('USG_PCT:Q', title='Usage Rate', format='.1%'),
    alt.Tooltip('TS_PCT:Q', title='True Shooting %', format='.1%'),
    alt.Tooltip('GP:Q', title='Games Played')
  ]
)

# for overlapping points
other_points = usage_base.mark_circle(size=90, opacity=0.5, stroke='white', strokeWidth=1).transform_filter(
  alt.datum.Selected == 'Other teams'
)

# selcted team readability
selected_points = usage_base.mark_circle(size=220, opacity=1, stroke='black', strokeWidth=1).transform_filter(
  alt.datum.Selected == selected_team
)

usage_points = other_points + selected_points

usage_chart = usage_points.properties(
  title='Usage Rate vs True Shooting Percentage (Top 2 in Usage per Team)',
  height=550
).interactive()

st.altair_chart(usage_chart, use_container_width=True)

st.write("""Players in the top right corner were used a lot and still scored efficiently, which is the hardest combination to
         find. Stephen Curry sits alone in that area, with a 31.4% usage rate and a 66.9% true shooting percentage, the best of any player
         in the group. Kobe Bryant, in his final season, had almost the same usage rate (31.4%) but a true shooting percentage
         of only 46.9%. DeMarcus Cousins had the highest usage rate of anyone at 35.1%, with a true shooting percentage of 53.8%,
         slightly below the group average of 54.3%. Across these 60 players, the players who were used more only scored slightly more
         efficiently, and the relationship is weak.""")
st.write("""Putting our analyses together, it seems that 2015-16 season does not give a simple winner in the superstar vs. balance debate.
         Teams with a dominant scorer won more often than very balanced teams, but mostly because the balanced teams were often
         the ones without a competent star. The biggest factor that separated the best teams was not just how the points were split, 
         but how well those points were scored. Golden State had a star who was used heavily and was also the most efficient scorer 
         in the league, while San Antonio got efficient scoring from many players, but both ended up with some of the best regular 
         season records in history. I think it would be worth comparing to the most recent regular season and seeing how offenses have 
         evolved in the past ten years in the future.""")

st.divider()
st.subheader('Citations')
st.write('''[NBA.com Stats: Player Game Logs, 2015-16](https://www.nba.com/stats/players/boxscores?Season=2015-16): Game-by-game box scores for every
         player. Used to calculate each player's season totals and share of team points, assists, and rebounds. Regular season games only.''')
st.write('''[NBA.com Stats: Team Traditional Stats, 2015-16](https://www.nba.com/stats/teams/traditional?Season=2015-16): Team wins, losses, and point
         totals. Used for team records and to check the game log totals.''')
st.write('''[NBA.com Stats: Player Advanced Stats, 2015-16](https://www.nba.com/stats/players/advanced?Season=2015-16): Usage rate and true shooting
         percentage for each player.''')
st.write('''[NBA.com Stats Glossary](https://www.nba.com/stats/help/glossary): Definitions of usage rate, true shooting percentage, and other statistics.''')
st.write('''[nba_api](https://github.com/swar/nba_api): An unofficial, open-source Python package (MIT license, not affiliated with the NBA) used to
         download the data above from NBA.com. Data was pulled with the PlayerGameLogs, LeagueDashTeamStats, and LeagueDashPlayerStats endpoints.''')
st.write('''All data belongs to the NBA [NBA.com Terms of Use](https://www.nba.com/termsofuse).''')
st.link_button(
  'Source code for visualizations',
  'https://github.com/jayha445/FinalProject3/blob/main/streamlit_app.py'
)
